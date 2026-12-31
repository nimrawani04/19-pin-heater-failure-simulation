const assert = require("node:assert/strict");
const {constants:C, coolant, simulate, exchange, allocate} = require("../../src/cooling/thermal.js");
const close = (x,y,tol=1e-8) => assert.ok(Math.abs(x-y)<tol, x+" vs "+y);
const ids = Array.from({length:19},(_,i)=>i+1);
const last = run => run.samples.at(-1);
assert.equal(allocate([1]).powersKW[1].toFixed(3),"1.667");
assert.equal(allocate([1,2]).powersKW[2].toFixed(3),"1.765");
assert.equal(allocate(ids).electrical,0);
assert.equal(allocate(ids.slice(1)).perPin,30000);
assert.ok(allocate(ids.slice(2)).overLimit && !allocate(ids.slice(3)).overLimit);
assert.throws(()=>allocate([20]));
for (const flow of [-1,Infinity,NaN,"",null]) assert.throws(()=>simulate({flow}));
for (const duration of [-1,0,Infinity,NaN,"1"]) assert.throws(()=>simulate({duration}));
for (const [flow,label,h] of [[0.1,"below natural",13200],[1.935,"between natural and gas-assisted",14100],[3,"above gas-assisted",15000]]) {
  assert.ok(coolant(flow).name.endsWith(label));
  close(coolant(flow).h,h);
  assert.equal(coolant(flow).outside,flow!==1.935);
}
let worst=0, convergence=0;
for (const flow of [0,0.15,1.31,1.935,2.56,4]) {
  for (let failed=0;failed<=19;failed++) {
    const off=ids.slice(0,failed);
    const run=simulate({flow,off,duration:10.037});
    const fine=simulate({flow,off,duration:10.037,step:.005});
    const s=run.settings;
    assert.equal(run.samples.length,102);
    assert.equal(last(run).t,10.037);
    for (const [i,sample] of run.samples.entries()) {
      worst=Math.max(worst,Math.abs(sample.residual));
      if (i===0) for (const key of ["electricalJ","coolantJ","storedJ","outsideJ"]) close(sample[key],0);
      close(sample.electricalJ,sample.outsideJ+sample.activeJ);
      let sum=0;
      for (const id of ids) {
        const p=run.pin(sample,id);
        sum+=p.q;
        close(p.electricalJ*.9,p.coolantJ+p.storedJ,1e-6);
        convergence=Math.max(convergence,Math.abs(p.wall-fine.pin(fine.samples[i],id).wall));
        if (!flow) {
          close(p.wall,25+p.active*sample.t/67);
          assert.equal(p.q,0);
          for (const k of ["outlet","rise","mean"]) assert.equal(sample[k],null);
        } else close(p.q,s.h*C.area*(p.wall-sample.mean));
      }
      close(sample.pickup,sum);
      if (flow) close(sum,flow*147*(sample.outlet-231.3));
      if (flow && !s.outside && failed<19) close(sample.pickup,27000);
    }
    if (flow && failed===19) {
      assert.ok(last(run).storedJ<0 && last(run).pickup<run.samples[0].pickup);
      close(last(run).off.wall,231.3+(s.initial-231.3)*Math.exp(-flow*147*(-Math.expm1(-19*s.h*C.area/(flow*147)))*10.037/(19*67)),1e-7);
    }
  }
}
assert.ok(worst<1e-6 && convergence<1e-6);
console.log("Max residual (J)",worst,"Max wall change halving dt (K)",convergence);
assert.ok(exchange(220,230,15000)<0);
assert.ok(simulate({off:[1],flow:.15}).samples.some(r=>r.off.q<0));
assert.equal(simulate({duration:.03}).samples.length,2);
assert.deepEqual(simulate({off:[1,2]}).samples,simulate({off:[18,19]}).samples);
for (const [flow,off,measuredKW,measuredRise] of [
  [2.56,[],27.1,72],[1.31,[],27,140.6],[2.66,ids.slice(7),26.8,68.4],[1.33,ids.slice(7),25.4,130.1]]) {
  const run=simulate({flow,off,duration:120}), r=last(run);
  if (!off.length) {
    const M=flow*147;
    close(r.on.wall,231.3+27000/(M*(1-Math.exp(-19*C.area*run.settings.h/M))));
    close(r.rise,measuredRise,.5);
  }
  close(r.pickup,27000,1e-5);
  console.log(flow,"kg/s:",r.pickup/1000,"kW,",r.rise,"K vs",measuredKW,"kW,",measuredRise,"K");
}
