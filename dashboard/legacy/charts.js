// Draw self-contained vector plots so the dashboard and downloaded figures agree.
(function () {
  "use strict";
  const ink = "#18181a";
  const orange = "#f55b28";
  const gray = "#707075";
  const dashed = "6 4";
  const dotted = "2 3";

  function label(x, y, text, anchor = "middle", size = 12) {
    return `<text x="${x}" y="${y}" text-anchor="${anchor}" font-size="${size}">${text}</text>`;
  }

  function line(x1, y1, x2, y2, color, weight = 1, dash = "none") {
    return `<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="${color}" stroke-width="${weight}" stroke-dasharray="${dash}"/>`;
  }

  function key(x, text, color, dash) {
    return line(x, 11, x + 20, 11, color, 2.4, dash) + label(x + 26, 15, text, "start");
  }

  function thermal(result, index, width, height) {
    const { series } = result;
    const sample = series[index];
    const narrow = width < 420;
    const left = 34;
    const right = width - 34;
    const top = 34;
    const bottom = height - 40;
    const minRise = series[0].rise >= 55 ? 50 : 0;
    const x = t => left + t * (right - left);
    const y = fraction => bottom - fraction * (bottom - top);
    const riseY = value => y((value - minRise) / (150 - minRise));
    const flowY = value => y((value - 1.2) / 1.5);
    const showTarget = Math.abs(sample.target - sample.rise) > 0.001;
    let plot = key(4, narrow ? "ΔT (°C)" : "Coolant rise, ΔT (°C)", orange);
    plot += key(width - (narrow ? 91 : 125), narrow ? "Flow (kg/s)" : "Mass flow (kg/s)", ink, dashed);
    if (showTarget) plot += key(width / 2 - 35, "Target", gray, dotted);

    for (let i = 0; i <= 5; i++) {
      const fraction = i / 5;
      const row = y(fraction);
      plot += line(left, row, right, row, i === 0 ? ink : "#dedee0");
      plot += label(left - 9, row + 4, minRise + (150 - minRise) * fraction, "end");
      plot += label(right + 9, row + 4, (1.2 + 1.5 * fraction).toFixed(1), "start");
      plot += line(x(fraction), bottom, x(fraction), bottom + 4, ink);
      plot += label(x(fraction), bottom + 17, fraction.toFixed(1));
    }
    plot += label(width / 2, height - 3, "Time (s)");
    plot += line(left, top, left, bottom, ink) + line(right, top, right, bottom, ink);
    plot += line(x(sample.t), top, x(sample.t), bottom, "#9d9da0", 1, "3 3");

    function trace(field, scale, color, weight, dash = "none") {
      const points = series.map(s => x(s.t).toFixed(2) + "," + scale(s[field]).toFixed(2));
      return `<polyline points="${points.join(" ")}" fill="none" stroke="${color}" stroke-width="${weight}" stroke-dasharray="${dash}"/>`;
    }

    if (showTarget) plot += trace("target", riseY, gray, 1.7, dotted);
    plot += trace("flow", flowY, ink, 1.9, dashed);
    plot += trace("rise", riseY, orange, 2.6);
    plot += `<circle cx="${x(sample.t)}" cy="${flowY(sample.flow)}" r="4.8" fill="${ink}" stroke="white" stroke-width="1.3"/>`;
    plot += `<circle cx="${x(sample.t)}" cy="${riseY(sample.rise)}" r="5.1" fill="${orange}" stroke="white" stroke-width="1.3"/>`;
    return plot;
  }

  function pinTemperature(result,index,width,height){
    const {initial,temperature}=SinglePin;
    const watts=result.pinKW*1000;
    const range=Math.max(5,Math.ceil((temperature(watts)-initial)/5)*5);
    const x=t=>42+t*(width-64);
    const y=t=>height-32-(t-initial)*(height-65)/range;
    const time=index/100;
    let plot="";
    for(let i=0;i<=4;i++){
      const temp=initial+range*i/4;
      plot+=line(x(0),y(temp),x(1),y(temp),"#dedee0");
      plot+=label(34,y(temp)+4,temp,"end")+label(x(i/4),height-14,i/4);
    }
    plot+=label(width-6,height-14,"s")+line(x(time),y(initial),x(time),y(initial+range),gray,1,dotted);
    function trace(w,color){
      return line(x(0),y(initial),x(1),y(temperature(w)),color,2.3)
        +`<circle cx="${x(time)}" cy="${y(temperature(w,time))}" r="4" fill="${color}"/>`;
    }
    if(result.activeCount)plot+=key(5,"On · "+temperature(watts,time).toFixed(2)+" °C",orange)+trace(watts,orange);
    if(result.off.length)plot+=key(width-125,"Off · 25.00 °C",gray)+trace(0,gray);
    return plot;
  }

  function power(result, width, height) {
    const left = 32;
    const right = width - 5;
    const bottom = height - 40;
    const step = (right - left) / result.powersKW.length;
    const baseline = RodModel.nominalKW / RodModel.pinCount;
    const tick = [0.5, 1, 1.5, 2, 3, 4].find(v => v * 4 >= 1.05 * result.pinKW);
    const y = value => bottom - (bottom - 34) * value / (4 * tick);
    let plot = key(4, width < 350 ? "Pin (kW)" : "Pin power (kW)", orange);
    plot += key(width - 145, "ADP00 · " + baseline.toFixed(3) + " kW", ink, dashed);
    for (let i = 0; i <= 4; i++) {
      const row = y(i * tick);
      plot += line(left, row, right, row, i === 0 ? ink : "#dedee0");
      plot += label(left - 8, row + 4, i * tick, "end");
    }
    result.powersKW.forEach((kw, i) => {
      const x = left + step * (i + 0.5);
      plot += `<rect x="${x - step * 0.32}" y="${y(kw)}" width="${step * 0.64}" height="${bottom - y(kw)}" fill="${orange}"><title>Pin ${i + 1} · ${kw.toFixed(3)} kW</title></rect>`;
      plot += label(x, bottom + 17, i + 1, "middle", step < 18 ? 11 : 12);
    });
    plot += line(left, 34, left, bottom, ink);
    plot += line(left, y(baseline), right, y(baseline), ink, 1.6, dashed);
    return plot + label(width / 2, height - 3, "Pin number");
  }

  window.drawChart = function (result, index, kind) {
    const svg = document.getElementById("chart-svg");
    const width = Math.max(300, svg.parentElement.clientWidth);
    const height = Math.max(175, svg.parentElement.clientHeight);
    const byPin = kind === "power";
    svg.setAttribute("viewBox", `0 0 ${width} ${height}`);
    svg.setAttribute("aria-label", byPin
      ? "Electrical power by pin compared with the ADP00 setting"
      : "Calculated temperature rise and coolant flow over one second of gas shutoff");
    if(kind==="temperature")svg.setAttribute("aria-label","Ideal pin temperatures in degrees Celsius over one second without cooling");
    const plot = kind==="temperature"?pinTemperature(result,index,width,height):byPin ? power(result, width, height) : thermal(result, index, width, height);
    svg.innerHTML = `<g font-family="Arial, sans-serif" fill="${ink}">${plot}</g>`;
  };
})();
