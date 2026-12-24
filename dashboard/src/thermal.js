// Active-section model. SI units with temperatures expressed in degrees Celsius.
(function () {
  "use strict";
  const count = 19, nominal = 30000, fraction = 0.9;
  const diameter = 0.00655, length = 0.600, area = Math.PI * diameter * length;
  const capacity = 67, cp = 147, inlet = 231.3, dryStart = 25;
  const natural = 1.31, assisted = 2.56, hLow = 13200, hHigh = 15000;
  const flux = 1e6, sampleInterval = 0.1;
  const constants = Object.freeze({ count, nominal, fraction, diameter, length, area,
    capacity, cp, inlet, dryStart, natural, assisted, hLow, hHigh, flux, sampleInterval });

  function allocate(ids = []) {
    const failed = new Set(ids);
    for (const id of failed) {
      if (!Number.isInteger(id) || id < 1 || id > count) throw new RangeError("Invalid pin ID.");
    }
    const activeCount = count - failed.size;
    const electrical = activeCount ? nominal : 0;
    const perPin = activeCount ? nominal / activeCount : 0;
    const powersKW = Array.from({length:count}, (_,i) => failed.has(i+1) ? 0 : perPin/1000);
    return Object.freeze({
      activeCount, electrical, perPin, powersKW:Object.freeze(powersKW),
      off:Object.freeze([...failed].sort((a,b) => a-b)), overLimit:perPin > area*flux
    });
  }

  function coolant(flow) {
    if (!Number.isFinite(flow) || flow < 0) throw new RangeError("Enter a finite flow of 0 kg/s or more.");
    if (flow === 0) return {flow, name:"No coolant", h:0, outside:false, initialFlow:0};
    const initialFlow = Math.min(assisted, Math.max(natural, flow));
    const h = hLow + (hHigh-hLow)*(initialFlow-natural)/(assisted-natural);
    const name = flow === assisted ? "Gas on" : flow === natural ? "Gas off" :
      "Custom · " + (flow < natural ? "below natural" :
        flow > assisted ? "above gas-assisted" : "between natural and gas-assisted");
    return {flow, name, h, outside:flow !== initialFlow, initialFlow};
  }

  // Total heat transfer per kelvin of mean wall excess. expm1 avoids
  // cancellation at large flow. The infinite-flow limit is G.
  function conductance(flow, G) {
    const M = flow*cp;
    return M === Infinity ? G : -M*Math.expm1(-G/M);
  }
  function exchange(wall, mean, h) {
    return h*area*(wall-mean);
  }

  function simulate({off=[], flow=assisted, duration=10, step=0.01} = {}) {
    const allocation = allocate(off);
    const fluid = coolant(flow);
    if (!Number.isFinite(duration) || duration <= 0) throw new RangeError("Enter a positive, finite duration.");
    if (!Number.isFinite(step) || step <= 0 || step > sampleInterval) throw new RangeError("Invalid integration step.");
    // Bound local allocations and work before entering a synchronous browser run.
    if (duration > 10000 || duration/step > 1e7) throw new RangeError("Run too large. Use up to 10,000 s at the default step.");
    const {activeCount:n, perPin, electrical} = allocation;
    const m = count-n, active = fraction*electrical;
    const G = count*fluid.h*area;
    const K = flow ? conductance(flow, G) : 0;
    const initial = flow ? inlet + fraction*nominal/conductance(fluid.initialFlow,G) : dryStart;
    const settings = Object.freeze({...allocation, ...fluid, duration, step, initial, active,
      outsidePower:electrical-active, inlet:flow ? inlet : null});
    // Each group has identical initial conditions, h and heating power.
    // Advance offsets from initial to preserve precision for small changes.
    const heat = fraction*perPin;
    function rates(x, y) {
      const wall = initial + (n*x + m*y)/count;
      const pickup = K*(wall-inlet);
      const mean = wall-pickup/G;
      const on = n ? exchange(initial+x,mean,fluid.h) : 0;
      const off = m ? exchange(initial+y,mean,fluid.h) : 0;
      return {dx:(heat-on)/capacity, dy:-off/capacity, on, off, pickup, mean};
    }
    let x=0, y=0, onJ=0, offJ=0;
    function advance(dt) {
      const a = rates(x,y);
      const b = rates(x+a.dx*dt/2,y+a.dy*dt/2);
      const c = rates(x+b.dx*dt/2,y+b.dy*dt/2);
      const d = rates(x+c.dx*dt,y+c.dy*dt);
      const integral = key => dt/6*(a[key]+2*b[key]+2*c[key]+d[key]);
      x += integral("dx");
      y += integral("dy");
      onJ += integral("on");
      offJ += integral("off");
    }
    function rod(power, delta, q, coolantJ, t) {
      return Object.freeze({power, active:power*fraction, q, wall:initial+delta,
        electricalJ:power*t, coolantJ, storedJ:capacity*delta});
    }
    const samples = [];
    function record(t) {
      const q = flow ? rates(x,y) : {on:0, off:0, pickup:0, mean:null};
      const on = rod(perPin,x,q.on,onJ,t);
      const off = rod(0,y,q.off,offJ,t);
      const rise = flow ? q.pickup/(flow*cp) : null;
      const storedJ = n*on.storedJ + m*off.storedJ;
      const coolantJ = n*onJ + m*offJ;
      samples.push(Object.freeze({t, on, off, pickup:q.pickup, mean:q.mean, rise,
        outlet:flow ? inlet+rise : null, electricalJ:electrical*t, activeJ:active*t,
        outsideJ:settings.outsidePower*t, coolantJ, storedJ, residual:active*t-coolantJ-storedJ}));
    }
    record(0);
    for (let i=1; ; i++) {
      const t = Math.min(i/10,duration);
      if (flow) {
        const interval = t-(i-1)/10;
        const steps = Math.max(1,Math.ceil(interval/step-1e-10));
        for (let j=0;j<steps;j++) advance(interval/steps);
      } else x = heat*t/capacity;
      record(t);
      if (t === duration) break;
    }
    const pin = (sample,id) => allocation.powersKW[id-1] ? sample.on : sample.off;
    return Object.freeze({settings, samples:Object.freeze(samples), pin});
  }
  const api = Object.freeze({constants, allocate, coolant, exchange, simulate});
  if (typeof module !== "undefined") module.exports = api;
  if (typeof window !== "undefined") window.Thermal = api;
})();
