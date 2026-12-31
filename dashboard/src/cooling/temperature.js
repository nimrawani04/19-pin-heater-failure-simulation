// One plot definition for the interactive SVG and standalone vector figure.
(function(){
  "use strict";
  const ink="#19191c";
  function ranges(ids) {
    const labels=[];
    for (let i=0;i<ids.length;i++) {
      const start=ids[i];
      while (ids[i+1]===ids[i]+1) i++;
      labels.push(start===ids[i] ? String(start) : start+"–"+ids[i]);
    }
    return labels.join(", ");
  }
  function traces(run,ids,kind) {
    const result=[];
    if (kind!=="coolant") {
      for (const on of [true,false]) {
        const group=ids.filter(id=>!!run.settings.powersKW[id-1]===on);
        if (!group.length) continue;
        const label=group.length===1 ? "Pin "+group[0] : "Pins "+ranges(group);
        result.push({label:label+(on?" · on":" · off"),color:on?"#e74a12":"#505159",dash:on?"":"7 4",
          value:r=>run.pin(r,group[0]).wall});
      }
    }
    if (kind!=="wall" && run.settings.flow) {
      result.push({label:"Inlet",color:"#62778d",dash:"2 4",value:()=>run.settings.inlet},
        {label:"Outlet",color:"#183e5c",dash:"10 3 2 3",value:r=>r.outlet});
    }
    return result;
  }
  const line = (x1,y1,x2,y2,stroke,width=1,dash="") =>
    `<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="${stroke}" stroke-width="${width}" stroke-dasharray="${dash || "none"}"/>`;
  const text = (x,y,value,anchor="middle",extra="") =>
    `<text x="${x}" y="${y}" text-anchor="${anchor}" ${extra}>${value}</text>`;
  const number = v => String(Number(v.toPrecision(5)));
  function render(svg,run,series,print=false) {
    const W=print?960:svg.clientWidth, H=print?560:svg.clientHeight;
    const font=print?18:W<420?12:14;
    const left=print?100:W<420?62:78, right=W-(print?42:26);
    const top=print?112:12, bottom=H-(print?110:48);
    const s=run.settings;
    const X=t=>left+(right-left)*(t/s.duration);
    let lo=Infinity, hi=-Infinity;
    for (const tr of series) for (const r of run.samples) {
      const val=tr.value(r);
      lo=Math.min(lo,val);
      hi=Math.max(hi,val);
    }
    const span=Math.max(hi-lo,2);
    const targetTicks=print?6:Math.max(3,Math.min(6,Math.floor((bottom-top)/34)));
    const raw=span/targetTicks;
    const decade=10**Math.floor(Math.log10(raw));
    const step=decade*[1,2,2.5,5,10].find(v=>v*decade>=raw);
    const min=Math.floor((lo-span*.08)/step)*step;
    const max=Math.ceil((hi+span*.08)/step)*step;
    const Y=v=>bottom-(v-min)/(max-min)*(bottom-top);
    const pos=v=>Number(v.toFixed(3));
    const parts=[`<rect width="100%" height="100%" fill="white"/><g fill="${ink}" font-size="${font}" font-family="${print?"Georgia, Times New Roman, serif":"Arial, sans-serif"}">`];
    for (let j=0; j<=Math.round((max-min)/step); j++) {
      const v=min+j*step, y=pos(Y(v));
      parts.push(line(left,y,right,y,"#dedfe2"),text(left-8,y+font*.34,number(v),"end"));
    }
    const ticks=W<400?4:5;
    for (let i=0;i<=ticks;i++) {
      const t=s.duration*(i/ticks), x=pos(X(t));
      parts.push(line(x,bottom,x,bottom+4,ink),text(x,bottom+font+6,number(t)));
    }
    parts.push(line(left,top,left,bottom,ink),line(left,bottom,right,bottom,ink),
      text((left+right)/2,bottom+font*2+13,"Time (s)"),
      text(-(top+bottom)/2,font+1,"Temperature (°C)","middle",'transform="rotate(-90)"'));
    for (const tr of series) {
      const points=[];
      // Dense histories retain the first second at full resolution. For longer
      // times these first-order transients are smooth on a logarithmic grid.
      let lastX=-1, lastTime=0;
      for (const r of run.samples) {
        if (r.t>1 && r.t!==s.duration && X(r.t)-lastX<.25 && r.t<lastTime*1.015) continue;
        lastX=X(r.t);
        lastTime=r.t;
        points.push(pos(lastX)+","+pos(Y(tr.value(r))));
      }
      parts.push(`<polyline points="${points.join(" ")}" fill="none" stroke="${tr.color}" stroke-width="${print?2.8:2.2}" stroke-dasharray="${tr.dash || "none"}" stroke-linejoin="round"/>`);
    }
    if (print) {
      parts.push(text(W/2,31,"NACIE-UP · Active-section temperatures","middle",'font-size="24"'));
      let y=61,x=left;
      for (const tr of series) {
        const width=tr.label.length*9+83;
        if (x+width>W && x>left) {x=left; y+=27;}
        parts.push(line(x,y-6,x+35,y-6,tr.color,3,tr.dash),text(x+44,y,tr.label,"start"));
        x+=width;
      }
      parts.push(text(W/2,H-36,`${s.name} · ${s.flow} kg/s · ${s.electrical/1000} kW electrical · ${s.duration} s`),
        text(W/2,H-12,`Pins off: ${ranges(s.off) || "none"} · Calculated averages${s.outside?" · Outside reference range":""}${s.overLimit?" · Above indicative pin limit":""}`));
    } else parts.push('<g id="cursor"></g>');
    parts.push("</g>");
    svg.setAttribute("viewBox",`0 0 ${W} ${H}`);
    svg.innerHTML=parts.join("");
    if (print) return;
    return {
      time:clientX=>s.duration*Math.min(1,Math.max(0,(clientX-svg.getBoundingClientRect().left-left)/(right-left))),
      mark(r) {
        const x=X(r.t);
        svg.querySelector("#cursor").innerHTML=line(x,top,x,bottom,"#6e6f76",1,"3 3")+
          series.map(tr=>`<circle cx="${x}" cy="${Y(tr.value(r))}" r="4.2" fill="${tr.color}" stroke="white" stroke-width="1.2"/>`).join("");
      }
    };
  }
  function legend(series,r) {
    return series.map(tr=>`<span><svg width="24" height="12" aria-hidden="true">${line(0,6,24,6,tr.color,2.5,tr.dash)}</svg>${tr.label} <b>${tr.value(r).toFixed(2)} °C</b></span>`).join("");
  }
  window.Temperature={ranges,traces,render,legend};
})();
