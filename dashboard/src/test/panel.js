(function(){
  "use strict";
  const $=id=>document.getElementById(id);
  const {N,PINS,CH,wall,liquid}=Engine;
  const orange="#e74a12",gray="#505159",blue="#62778d",navy="#183e5c";   // the plot colours of temperature.js
  const off=new Set();
  let run=null,index=0,plot=null,series=[],picked=null,slice=11,table="loop",job=0,playing=0;

  // Tabs
  const tabs=[...$("run-tabs").children];
  function show(tab){
    for(const b of tabs){
      const on=b===tab;
      b.setAttribute("aria-selected",String(on));b.tabIndex=on?0:-1;
      $(b.getAttribute("aria-controls")).hidden=!on;
    }
    refresh();
  }
  tabs.forEach((tab,i)=>{
    tab.onclick=()=>show(tab);
    tab.onkeydown=e=>{
      const to={ArrowLeft:i-1,ArrowRight:i+1,Home:0,End:tabs.length-1}[e.key];
      if(to===undefined)return;
      e.preventDefault();
      const next=tabs[(to+tabs.length)%tabs.length];next.focus();show(next);
    };
  });
  const open=id=>!$(id).hidden;
  function refresh(){
    if(run && open("setup-page"))draw();
    if(run && open("data"))tables();
    if(open("studies"))study();
    if(open("accuracy"))accuracy();
  }

  // Inputs
  const inputs=()=>({off:[...off].sort((a,b)=>a-b),fail:$("fail").valueAsNumber,gas:$("gas").value==="on",end:$("end").valueAsNumber,
    hold:$("power").value==="hold",realistic:$("response").value==="realistic",limit:+$("limit").value});
  function drawPins(){
    const n=PINS-off.size;
    $("count").textContent=n;
    window.drawBundle({activeCount:n,powersKW:Array.from({length:PINS},(_,i)=>off.has(i+1)?0:30/n)});
  }
  function changed(){
    $("response").disabled=$("power").value==="fixed";
    const same=run && JSON.stringify(inputs())===JSON.stringify(run.options);
    document.querySelector(".pending").hidden=!run || same;
    $("invalid").hidden=true;
  }
  window.togglePin=id=>{id=+id;if(!off.delete(id))off.add(id);drawPins();changed()};
  $("setup").oninput=changed;
  $("setup").onsubmit=e=>{e.preventDefault();execute()};
  $("reset-inputs").onclick=()=>{$("setup").reset();off.clear();[8,9,10,11,12].forEach(id=>off.add(id));drawPins();execute()};

  async function execute(){
    const options=inputs(),mine=++job,label=$("run").querySelector("span");
    const bad=!Number.isInteger(options.fail) || Math.abs(options.fail)>900 ? "Failure time must be a whole number from −900 to 900 s." :
      !Number.isInteger(options.end) || options.end<10 || options.end>4000 ? "Run until 10 to 4,000 s." :
      options.off.length && options.end<=options.fail ? "Run past the failure time." : "";
    $("invalid").textContent=bad;$("invalid").hidden=!bad;
    if(bad)return;
    stop();
    $("run").disabled=true;
    try{
      const result=await Engine.run(options,t=>label.textContent=Math.round(100*t)+"%",()=>mine!==job);
      if(!result || mine!==job)return;
      run=result;
      let lo=Infinity,hi=-Infinity,top=run.frames[0];
      for(const f of run.frames){for(const T of f.T){if(T<lo)lo=T;if(T>hi)hi=T}if(f.peak>top.peak)top=f}
      for(const f of run.frames)lo=Math.min(lo,f.cold);
      run.range=[lo,hi];run.top=top;
      $("peak").textContent=top.peak.toFixed(0);
      $("peak").title=`Pin ${top.pin}, slice ${top.slice}, ${top.t} s`;
      $("time").max=run.frames.length-1;
      changed();refresh();seek(run.frames.indexOf(top));
    }catch(error){$("invalid").textContent=error.message;$("invalid").hidden=false}
    finally{if(mine===job){$("run").disabled=false;label.textContent="Run"}}
  }

  // Time
  function seek(i){
    index=Math.max(0,Math.min(run.frames.length-1,i));
    const f=run.frames[index];
    $("time").value=index;
    $("time").style.setProperty("--progress",100*index/(run.frames.length-1)+"%");
    $("clock").textContent=f.t+" s";
    $("time").setAttribute("aria-valuetext",f.t+" seconds");
    const readings={"TP101":f.feed,"TP102":f.outlet,"Riser":f.hot,"TP105":f.top,"TP106":f.h2,"TP107":f.cold};
    const gone=f.t>=run.options.fail ? run.options.off : [];
    window.setFrame({frame:f,range:run.range,off:gone,loop:{...f,range:run.range,readings}});
    if(open("setup-page"))mark();
    if(open("data"))table==="loop" ? highlight() : tables();
  }
  $("time").oninput=e=>{stop();seek(e.target.valueAsNumber)};
  function stop(){
    cancelAnimationFrame(playing);playing=0;
    $("play-time").setAttribute("aria-pressed","false");$("play-time").title="Play";
    $("play-time").setAttribute("aria-label","Play");$("play-time").querySelector("use").setAttribute("href","#play");
  }
  $("play-time").onclick=()=>{
    if(playing){stop();return}
    if(!run)return;
    if(index===run.frames.length-1)seek(0);
    $("play-time").setAttribute("aria-pressed","true");$("play-time").title="Pause";
    $("play-time").setAttribute("aria-label","Pause");$("play-time").querySelector("use").setAttribute("href","#pause");
    let last=performance.now();
    const tick=now=>{
      if(now-last>=50){last=now;if(index===run.frames.length-1){stop();return}seek(index+1)}
      playing=requestAnimationFrame(tick);
    };
    playing=requestAnimationFrame(tick);
  };

  // Plot
  const kinds={
    walls:()=>["Temperature (°C)",[["Hottest wall",orange,"",f=>f.peak],["Outlet",navy,"10 3 2 3",f=>f.outlet],["Inlet",blue,"2 4",f=>f.inlet]]],
    loop:()=>["Temperature (°C)",[["Outlet",orange,"",f=>f.outlet],["Riser",gray,"7 4",f=>f.hot],["Exchanger exit",navy,"10 3 2 3",f=>f.h2],["Return",blue,"2 4",f=>f.cold]]],
    picked:()=>{
      const p=picked||{channel:2},k=slice;
      const beside=p.pin ? Slices.channels.filter(c=>c.pins.includes(p.pin)).map(c=>c.id) : [];
      return ["Temperature (°C)",p.pin
        ? [[`Pin ${p.pin}, slice ${k+1}`,orange,"",f=>wall(f,p.pin,k)],["Hottest channel beside it",gray,"7 4",f=>Math.max(...beside.map(c=>liquid(f,c,k)))]]
        : [[`S${p.channel}, slice ${k+1}`,orange,"",f=>liquid(f,p.channel,k)],["Outlet",navy,"10 3 2 3",f=>f.outlet]]];
    },
    flow:()=>["Flow (kg/s)",[["Metal flow",orange,"",f=>f.flow]]],
    power:()=>["Power (kW)",[["Electrical",orange,"",f=>f.power],["To water",navy,"10 3 2 3",f=>f.water]]],
  };
  const digits=()=>$("plot-kind").value==="flow"?2:1;
  function chart(svg,size){
    const [y,rows]=kinds[$("plot-kind").value]();
    series=rows.map(([label,color,dash,get])=>({label,color,dash,get,points:run.frames.map(f=>[f.t,get(f)])}));
    const first=run.frames[0].t,last=run.frames[run.frames.length-1].t;
    return Plot.draw(svg,{series,x:"Time after gas stop (s)",y,xRange:$("plot-range").value==="early" ? [Math.max(first,-20),Math.min(300,last)] : [first,last]},size);
  }
  function draw(){
    $("plot-title").textContent={flow:"Flow",power:"Power"}[$("plot-kind").value] || "Temperature";
    plot=chart($("chart-svg"));mark();
  }
  function mark(){
    if(!plot)return;
    const f=run.frames[index],values=series.map(s=>s.get(f));
    plot.mark(f.t,values);
    $("legend").innerHTML=Plot.legend(series,values.map(v=>v.toFixed(digits())));
  }
  $("plot-kind").onchange=$("plot-range").onchange=draw;
  const pointer=e=>{stop();const t=plot.value(e.clientX);let best=0;run.frames.forEach((f,i)=>{if(Math.abs(f.t-t)<Math.abs(run.frames[best].t-t))best=i});seek(best)};
  $("chart-svg").onpointerdown=e=>{if(!plot)return;$("chart-svg").setPointerCapture(e.pointerId);pointer(e)};
  $("chart-svg").onpointermove=e=>{if($("chart-svg").hasPointerCapture(e.pointerId))pointer(e)};
  new ResizeObserver(refresh).observe($("run-folder"));
  window.addEventListener("stage-pick",({detail})=>{
    picked=detail.picked;slice=detail.slice;
    if(picked)$("plot-kind").value="picked";
    if(run && open("setup-page"))draw();
  });

  // Tables
  // One number of decimals per column, so digits line up.
  const html=(head,rows,attr=()=>"")=>{
    const places=head.map((h,c)=>rows.every(r=>typeof r[c]!=="number" || Number.isInteger(r[c])) ? 0 : h.includes("kg/s") ? 2 : 1);
    const cell=(v,c)=>typeof v==="number" ? v.toFixed(places[c]) : v ?? "–";
    return `<table><thead><tr>${head.map(h=>`<th>${h}</th>`).join("")}</tr></thead><tbody>${rows.map((r,i)=>`<tr ${attr(i)}>${r.map((v,c)=>`<td>${cell(v,c)}</td>`).join("")}</tr>`).join("")}</tbody></table>`;
  };
  const heights=Array.from({length:N},(_,k)=>`${(k+1)*50} mm`);
  const sets={
    loop:()=>[["Time (s)","Flow (kg/s)","Inlet (°C)","Outlet (°C)","Riser (°C)","Exchanger exit (°C)","Power (kW)","Voltage (V)","Current (A)","To water (kW)","Hottest wall (°C)","Pin","Slice"],
      run.frames.map(f=>[f.t,f.flow,f.inlet,f.outlet,f.hot,f.h2,f.power,f.V,f.amps,f.water,f.peak,f.pin,f.slice])],
    pins:()=>[["Pin (°C)",...heights],Array.from({length:PINS},(_,i)=>["Pin "+(i+1),...heights.map((_,k)=>wall(run.frames[index],i+1,k))])],
    channels:()=>[["Channel (°C)",...heights],Array.from({length:CH},(_,i)=>["S"+(i+1),...heights.map((_,k)=>liquid(run.frames[index],i+1,k))])],
    settings:()=>{
      const o=run.options,M=NACIE.model;
      return [["Setting","Value","Basis"],[
        ["Pins off",o.off.join(", ")||"None","Input"],["Pins fail",o.off.length?o.fail+" s":"–","Input"],["Gas lift",o.gas?"Stays on":"Stops at 0 s","Input"],
        ["Power",o.hold?"Hold 30 kW":"Fixed 30.52 V","Input"],["Response",o.realistic?"Up to +10% per min":"Instant","Maker's recommendation"],["Wall limit",o.limit?o.limit+" °C":"None","Input"],
        ["Pin heat capacity",M.capacity+" J/K","Calculated from the pin layers"],["Conduction between channels",M.conduction+" W/(m K)","Fitted to ADP10 and ADP06"],
        ["Wire push","6.5% of upward speed","Fitted to ADP10 and ADP06"],["Gas-lift fade",M.gasDecay+" s","Fitted to ADP10 and ADP06"],
        ["Loop metal","1,510 kg","INL model dimensions"],["Hot-leg loss",M.loss+" W/K","Assumed"],["Pins","Identical","Assumed"],["Largest energy error",run.residual.toExponential(1)+" W","Checked every step"]]];
    }};
  function tables(){
    for(const b of $("tables").children)b.setAttribute("aria-pressed",String(b.dataset.table===table));
    const [head,rows]=sets[table](),box=$("readings"),{scrollTop,scrollLeft}=box;
    $("table-note").textContent=table==="pins" || table==="channels" ? `At ${run.frames[index].t} s, top of each slice` : "";
    box.classList.toggle("text",table==="settings");
    box.innerHTML=html(head,rows,i=>table==="loop"?`data-index="${i}"`:"");
    box.scrollTop=scrollTop;box.scrollLeft=scrollLeft;
    if(table==="loop")highlight();
  }
  function highlight(){
    const box=$("readings");
    box.querySelector(".current")?.classList.remove("current");
    const row=box.querySelector(`[data-index="${index}"]`);
    if(!row)return;
    row.classList.add("current");
    const y=row.offsetTop-box.scrollTop;
    if(y<40 || y+row.offsetHeight>box.clientHeight)box.scrollTop=row.offsetTop-box.clientHeight/2;
  }
  $("tables").onclick=e=>{if(e.target.dataset.table && run){table=e.target.dataset.table;$("readings").scrollTop=0;tables()}};
  $("readings").onclick=e=>{const row=e.target.closest("[data-index]");if(row){stop();seek(+row.dataset.index)}};
  function save(name,type,body){
    const a=document.createElement("a");
    a.href=URL.createObjectURL(new Blob([body],{type}));a.download=name;a.click();
    setTimeout(()=>URL.revokeObjectURL(a.href),1000);
  }
  const csv=rows=>rows.map(r=>r.map(v=>/[",\n]/.test(v)?`"${String(v).replaceAll('"','""')}"`:v).join(",")).join("\r\n");
  $("csv").onclick=()=>{if(!run)return;const [head,rows]=sets[table]();save(`nacie-${table}.csv`,"text/csv","\ufeff"+csv([head,...rows]))};
  $("svg-save").onclick=()=>{
    if(!run)return;
    const svg=document.createElementNS("http://www.w3.org/2000/svg","svg");
    chart(svg,[960,560]);svg.setAttribute("xmlns","http://www.w3.org/2000/svg");
    save("nacie-plot.svg","image/svg+xml",svg.outerHTML);draw();
  };
  $("drawing-save").onclick=()=>{
    const svg=(document.body.classList.contains("single")?$("pin-rod"):$("bundle-svg")).cloneNode(true);
    svg.setAttribute("xmlns","http://www.w3.org/2000/svg");save("nacie-drawing.svg","image/svg+xml",svg.outerHTML);
  };

  // Saved studies
  const S=NACIE.studies,peakOf=r=>r.peak_C===""?null:r.peak_C;
  const by=(rows,test,x,y=peakOf)=>rows.filter(test).map(r=>[x(r),y(r)]).filter(p=>p[1]!=null).sort((a,b)=>a[0]-b[0]);
  const studies={
    sweep:["Failure sweep",()=>[{label:"Hold 30 kW",color:orange,dash:"",dots:true,points:by(S.sweep,r=>r.mode==="compensated",r=>r.failed)},{label:"Fixed voltage",color:gray,dash:"7 4",dots:true,points:by(S.sweep,r=>r.mode==="fixed",r=>r.failed)}],
      ["Failed pins","Power","Peak (°C)","At (s)","Pin","Lowest flow (kg/s)","Final power (kW)"],()=>S.sweep.map(r=>[r.failed,r.mode==="fixed"?"Fixed voltage":"Hold 30 kW",peakOf(r)??"Out of range",r.peak_s,r.pin,r.min_flow_kg_s,r.final_kW]),"Failed pins"],
    hotspot:["500 °C wall limit",()=>[{label:"Peak wall, limited",color:orange,dash:"",dots:true,points:by(S.hotspot,r=>r.limit_C===500 && r.pattern==="outer" && r.steps_s===20 && r.conduction===1,r=>r.failed)},{label:"No limit",color:gray,dash:"7 4",dots:true,points:by(S.sweep,r=>r.mode==="compensated",r=>r.failed)}],
      ["Failed pins","Limit (°C)","Order","Peak (°C)","Mean power (kW)","Final power (kW)"],()=>S.hotspot.map(r=>[r.failed,r.limit_C||"None",r.pattern==="outer"?"Outer first":"Centre first",peakOf(r)??"Out of range",r.mean_kW,r.final_kW]),"Failed pins"],
    delay:["Command delay",()=>[5,12,18].map((f,i)=>({label:f+" failed",color:[blue,gray,orange][i],dash:["2 4","7 4",""][i],dots:true,points:by(S.delay,r=>r.failed===f,r=>r.delay_s)})),
      ["Failed pins","Delay (s)","Peak (°C)","Above 500 °C (s)","Mean power (kW)"],()=>S.delay.map(r=>[r.failed,r.delay_s,r.peak_C,r.above500_s,r.mean_kW]),"Delay (s)"],
    mpc:["Predictive control, 2 s delay",()=>{const own=r=>r.true_conduction===1 && r.assumed_conduction===1;return [
      {label:"Predictive",color:orange,dash:"",points:by(S.mpc,r=>own(r) && r.mode==="mpc",r=>r.failed)},{label:"Feedback",color:gray,dash:"7 4",points:by(S.mpc,r=>own(r) && r.mode==="thermal",r=>r.failed)},
      {label:"Wrong model",color:navy,line:false,dots:true,points:by(S.mpc,r=>r.assumed_conduction!==1 && r.mode==="mpc",r=>r.failed)},{label:"Wrong model, corrected",color:navy,line:false,dots:true,hollow:true,points:by(S.mpc,r=>r.mode==="mpc_corrected",r=>r.failed)}]},
      ["Failed pins","Control","Assumed conduction","Peak (°C)","Above 500 °C (s)","Mean power (kW)"],()=>S.mpc.map(r=>[r.failed,{mpc:"Predictive",thermal:"Feedback",mpc_corrected:"Predictive, corrected"}[r.mode],r.assumed_conduction+" ×",peakOf(r)??"Out of range",r.above500_s,r.mean_kW]),"Failed pins"],
  };
  for(const [key,[name]] of Object.entries(studies))if(S[key].length)$("study").add(new Option(name,key));
  function study(){
    const key=$("study").value;
    if(!key)return;
    const [,make,head,rows,x]=studies[key],list=make().filter(s=>s.points.length);
    Plot.draw($("study-svg"),{series:list,x,y:"Peak wall (°C)",whole:key!=="delay"});
    $("study-legend").innerHTML=Plot.legend(list);
    $("study-table").innerHTML=html(head,rows().sort((a,b)=>a[0]-b[0]));
  }
  $("study").onchange=study;
  $("study-csv").onclick=()=>{const [name,,head,rows]=studies[$("study").value];save(name.toLowerCase().replace(/[^a-z0-9]+/g,"-")+".csv","text/csv","\ufeff"+csv([head,...rows()]))};

  // Model against measurement
  function accuracy(){
    const test=$("test").value,state=$("state").value,rows=NACIE.check.filter(r=>r.test===test && r.state===state);
    const name=r=>`TC ${r.tc}, ${r.kind==="wall"?"pin "+r.pin:r.faces}: ${r.channels_C} against ${r.measured_C} °C`;
    const set=kind=>rows.filter(r=>r.kind===kind).map(r=>[r.measured_C,r.channels_C,name(r)]);
    const list=[{label:"Wall",color:orange,line:false,dots:true,points:set("wall")},{label:"Coolant",color:gray,line:false,dots:true,hollow:true,points:set("coolant")}];
    Plot.draw($("accuracy-svg"),{series:list,x:"Measured (°C)",y:"Model (°C)",equal:true});
    $("accuracy-legend").innerHTML=Plot.legend(list);
    const stats=[];
    let now=0;
    for(const t of ["ADP10","ADP06","ADP07"])for(const [s,label] of [["on","gas on"],["peak","peak"],["off","gas off"]]){
      const d=NACIE.check.filter(r=>r.test===t && r.state===s).map(r=>r.channels_C-r.measured_C);
      if(t===test && s===state)now=stats.length;
      stats.push([`${t}, ${label}${t==="ADP07"?", blind":""}`,d.length,Math.sqrt(d.reduce((a,b)=>a+b*b,0)/d.length),d.reduce((a,b)=>a+Math.abs(b),0)/d.length,Math.max(...d.map(Math.abs))]);
    }
    $("accuracy-table").innerHTML=html(["Test","Sensors","RMS (°C)","Mean error (°C)","Largest (°C)"],stats,i=>i===now?'class="current"':"");
  }
  $("test").onchange=$("state").onchange=accuracy;

  $("method").onclick=()=>$("method-dialog").showModal();
  $("wide").onclick=()=>{
    const on=!$("viewport").classList.contains("maximized");
    window.stopZoom();
    $("viewport").classList.toggle("maximized",on);$("workspace").inert=on;
    $("wide").setAttribute("aria-pressed",String(on));$("wide").title=on?"Exit full screen":"Expand bundle view";
    $("wide").setAttribute("aria-label",$("wide").title);$("wide").querySelector("use").setAttribute("href",on?"#close":"#expand");
  };
  document.addEventListener("keydown",e=>{
    if(e.key==="Escape" && !$("method-dialog").open && $("viewport").classList.contains("maximized"))$("wide").click();
  });
  drawPins();
  // Open on the case the studies use most: five outer pins lost.
  [8,9,10,11,12].forEach(id=>off.add(id));
  drawPins();execute();
})();
