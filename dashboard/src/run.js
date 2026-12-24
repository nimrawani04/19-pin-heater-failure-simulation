(function () {
  "use strict";
  const $=id=>document.getElementById(id);
  const ids=Array.from({length:Thermal.constants.count},(_,i)=>i+1);
  const off=new Set();
  const selected=new Set(ids);
  const {ranges,traces,render,legend}=Temperature;
  let run, index, series, plot, table="bundle", start=0;

  // The SVG receives pointer focus for orbit shortcuts. Only keyboard
  // navigation should outline the drawing, whose outer edges are clipped.
  const drawing=$("bundle-svg").parentElement;
  document.addEventListener("keydown",()=>drawing.classList.add("keyboard"),true);
  drawing.addEventListener("pointerdown",()=>drawing.classList.remove("keyboard"),true);

  const tabs=Array.from($("run-tabs").children);
  function showTab(tab) {
    for (const button of tabs) {
      const active=button===tab;
      button.setAttribute("aria-selected",String(active));
      button.tabIndex=active ? 0 : -1;
      $(button.getAttribute("aria-controls")).hidden=!active;
    }
    $("filter").open=false;
    if (tab===$("setup-tab")) draw();
    else if (table!=="settings") highlight();
  }
  for (const tab of tabs) {
    tab.onclick=()=>showTab(tab);
    tab.onkeydown=e=>{
      const next={ArrowLeft:1-tabs.indexOf(tab), ArrowRight:1-tabs.indexOf(tab), Home:0, End:1}[e.key];
      if (next===undefined) return;
      e.preventDefault();
      tabs[next].focus();
      showTab(tabs[next]);
    };
  }

  function note(key,message) {
    $(key).textContent=message;
    $(key).hidden=!message;
  }
  function changed() {
    const flow=$("flow").valueAsNumber;
    const duration=$("duration").valueAsNumber;
    const valid=Number.isFinite(flow) && flow>=0;
    const fluid=valid ? Thermal.coolant(flow) : null;
    $("coolant").value=valid && [0,1.31,2.56].includes(flow) ? String(flow) : "custom";
    note("flow-note",!valid ? "" : flow===0 ? "Ideal dry heating from 25 °C. No coolant exchange." :
      fluid.name.startsWith("Custom") ? fluid.name+(fluid.outside ?
        " · Outside measured range. Using the nearest reference for h and the initial wall." : "") : "");
    note("invalid","");
    if (!run) return;
    const s=run.settings;
    const matches=s.duration===duration && s.flow===flow && s.off.length===off.size && s.off.every(id=>off.has(id));
    for (const label of document.querySelectorAll(".pending")) label.hidden=matches;
  }
  function pins() {
    const a=Thermal.allocate(off);
    $("count").textContent=a.activeCount;
    $("per").textContent=a.activeCount ? (a.perPin/1000).toFixed(3) : "—";
    const C=Thermal.constants;
    note("warning",a.overLimit ? `Above the indicative ${(C.area*C.flux/1000).toFixed(2)} kW per pin. The simulation applies the full request. Hardware ratings are unverified.` :
      a.activeCount===0 ? "All pins off. Delivered electrical power is 0 kW." : "");
    window.stopZoom();
    window.drawBundle(a);
    changed();
  }
  window.togglePin=id=>{
    id=Number(id);
    if (!ids.includes(id)) return;
    if (!off.delete(id)) off.add(id);
    pins();
  };
  $("coolant").onchange=()=>{
    $("flow").value=$("coolant").value;
    changed();
  };
  $("duration").oninput=$("flow").oninput=changed;

  function execute() {
    try {
      run=Thermal.simulate({off,flow:$("flow").valueAsNumber,duration:$("duration").valueAsNumber});
    } catch (error) {
      note("invalid",error.message);
      return;
    }
    const s=run.settings;
    index=run.samples.length-1;
    $("time").max=index;
    const caption=`${s.duration} s · ${s.name} · ${s.flow} kg/s · ${s.off.length ? "Pins off: "+ranges(s.off) : "All pins on"}`+
      (s.outside?" · Outside measured range":"")+(s.overLimit?" · Above indicative limit":"");
    for (const label of document.querySelectorAll(".snapshot")) label.textContent=caption;
    if (!s.flow) $("plot-kind").value="wall";
    for (const option of $("plot-kind").options) option.disabled=!s.flow && option.value!=="wall";
    changed();
    updateTable();
    draw();
  }
  $("setup").onsubmit=e=>{e.preventDefault();execute();};
  $("reset-inputs").onclick=()=>{
    $("setup").reset();
    $("plot-kind").value="wall";
    $("history-pin").value="3";
    off.clear();
    ids.forEach(id=>selected.add(id));
    table="bundle";
    pins();
    execute();
  };

  // View filters have no effect on the outage set or the exported CSV data.
  for (const id of ids) {
    $("history-pin").add(new Option("Pin "+id,id));
    const label=document.createElement("label");
    const box=document.createElement("input");
    box.type="checkbox";
    box.value=id;
    box.setAttribute("aria-label","Plot pin "+id);
    box.onchange=()=>{
      if (box.checked) selected.add(id);
      else if (selected.size>1) selected.delete(id);
      draw();
    };
    label.append(box,String(id));
    $("trace-ids").append(label);
  }
  $("history-pin").value="3";
  function focusPins(group) {
    selected.clear();
    group.forEach(id=>selected.add(id));
    $("filter").open=false;
    draw();
  }
  $("all").onclick=()=>focusPins(ids);
  $("only3").onclick=()=>focusPins([3]);
  window.addEventListener("pin-enter",()=>{
    $("plot-kind").value="wall";
    $("history-pin").value="3";
    if (table==="rods") updateTable();
    focusPins([3]);
  });
  $("plot-kind").onchange=draw;
  function draw() {
    const kind=$("plot-kind").value;
    const pins=ids.filter(id=>selected.has(id));
    $("filter").hidden=kind==="coolant";
    $("filter-label").textContent=pins.length===19?"All pins":pins.length===1?"Pin "+pins[0]:pins.length+" pins";
    for (const box of $("trace-ids").children) {
      const input=box.firstChild;
      input.checked=selected.has(+input.value);
      input.disabled=input.checked && pins.length===1;
    }
    series=traces(run,pins,kind);
    if ($("setup-page").hidden) return;
    plot=render($("chart-svg"),run,series);
    inspect(index,false);
  }
  new ResizeObserver(()=>{ if (run && $("chart-svg").clientWidth) draw(); }).observe($("plot-area"));
  function inspect(i,scroll=true) {
    index=i;
    const r=run.samples[index];
    $("time").value=index;
    $("time").style.setProperty("--progress",100*index/(run.samples.length-1)+"%");
    $("clock").textContent=(r.t===Number(r.t.toFixed(2))?r.t.toFixed(2):r.t)+" s";
    $("time").setAttribute("aria-valuetext",$("clock").textContent);
    $("legend").innerHTML=legend(series,r);
    $("legend").classList.toggle("near-start",r.t<run.settings.duration/2);
    if (!$("setup-page").hidden) plot.mark(r);
    if (table!=="settings" && scroll) {
      if (index<start || index>=start+pageSize) updateTable();
      else highlight();
    }
  }
  $("time").oninput=e=>inspect(e.target.valueAsNumber);
  function seek(event) {
    const t=plot.time(event.clientX);
    const last=run.samples.length-1;
    const nearest=Math.min(last-1,Math.round(t*10));
    inspect(Math.abs(run.settings.duration-t)<Math.abs(run.samples[nearest].t-t) ? last : nearest);
  }
  $("chart-svg").onpointerdown=e=>{
    $("chart-svg").setPointerCapture(e.pointerId);
    seek(e);
  };
  $("chart-svg").onpointermove=e=>{if ($("chart-svg").hasPointerCapture(e.pointerId)) seek(e);};

  const pageSize=200;
  function highlight() {
    const box=$("readings");
    box.querySelector(".current")?.classList.remove("current");
    const row=box.querySelector(`[data-index="${index}"]`);
    if (!row) return;
    row.classList.add("current");
    const header=box.querySelector("thead").offsetHeight;
    const y=row.offsetTop-box.scrollTop;
    if (y<header || y+row.offsetHeight>box.clientHeight)
      box.scrollTop=row.offsetTop-(box.clientHeight+header-row.offsetHeight)/2;
  }
  // Keep a visible selection in view as the pane shrinks, but don't pull
  // someone reading a different part of the table back to the time cursor.
  let previousHeight=0;
  new ResizeObserver(([entry])=>{
    const box=entry.target;
    const height=box.clientHeight;
    const row=box.querySelector(".current");
    if (row && height && height<previousHeight) {
      const bottom=row.offsetTop+row.offsetHeight-box.scrollTop;
      if (bottom<=previousHeight+1 && bottom>height) box.scrollTop+=bottom-height;
    }
    previousHeight=height;
  }).observe($("readings"));
  function display(value,col) {
    if (value==null) return "—";
    if (table==="settings" || typeof value!=="number" || !col || Number.isInteger(value)) return value;
    if (Math.abs(value)<.001) return value.toExponential(2);
    return Number(value.toFixed(4));
  }
  function updateTable() {
    const settings=table==="settings";
    const box=$("readings");
    const pin=+$("history-pin").value;
    for (const b of $("tables").children) b.setAttribute("aria-pressed",b.dataset.table===table);
    $("history-pin").hidden=table!=="rods";
    $("csv").querySelector("span").textContent=({bundle:"Bundle",rods:"All pins",settings:"Settings"})[table]+" CSV";
    const head=RunData.columns[table].map(c=>"<th>"+c[1]+"</th>").join("");
    start=Math.floor(index/pageSize)*pageSize;
    const end=Math.min(start+pageSize,run.samples.length);
    const rows=Array.from(RunData.rows(table,run,start,end,pin),(row,j)=>{
      const key=settings?"":`data-index="${start+j}"`;
      return `<tr ${key}>${row.map((v,k)=>`<td>${display(v,k)}</td>`).join("")}</tr>`;
    });
    box.dataset.kind=table;
    box.innerHTML=`<table><thead><tr>${head}</tr></thead><tbody>${rows.join("")}</tbody></table>`;
    box.scrollTop=0;
    if (!settings) highlight();
    $("pages").hidden=settings || run.samples.length<=pageSize;
    $("earlier").disabled=!start;
    $("later").disabled=end===run.samples.length;
    $("page-info").textContent=`Samples ${start+1}–${end} of ${run.samples.length}`;
  }
  $("earlier").onclick=()=>inspect(start-1);
  $("later").onclick=()=>inspect(start+pageSize);
  $("tables").onclick=e=>{
    if (!e.target.dataset.table) return;
    table=e.target.dataset.table;
    $("readings").scrollLeft=0;
    updateTable();
  };
  $("readings").onclick=e=>{
    const row=e.target.closest("[data-index]");
    if (row) inspect(+row.dataset.index);
  };
  $("history-pin").onchange=updateTable;

  function figure() {
    const svg=document.createElementNS("http://www.w3.org/2000/svg","svg");
    svg.setAttribute("width",960);
    svg.setAttribute("height",560);
    render(svg,run,series,true);
    return svg;
  }
  $("csv").onclick=()=>RunData.csv(table,run);
  $("drawing-save").onclick=RunData.drawing;
  $("svg-save").onclick=()=>RunData.svg("temperature",figure());
  window.addEventListener("beforeprint",()=>$("print-figure").replaceChildren(figure()));
  $("print").onclick=()=>window.print();
  $("method").onclick=()=>$("method-dialog").showModal();
  // Animate the actual frame edges. Text stays at its native size and the SVG
  // refits as the viewport grows. The slot preserves the original page position.
  let expanded=null;
  const motion=matchMedia("(prefers-reduced-motion: reduce)");
  function bounds(element) {
    const {top,left,width,height}=element.getBoundingClientRect();
    return {top:top+"px",left:left+"px",width:width+"px",height:height+"px"};
  }
  function resizePane(pane,open) {
    const {frame,button,background,name}=pane;
    const slot=frame.parentElement;
    const from=bounds(frame);
    if (pane.animation) {
      pane.animation.onfinish=null;
      pane.animation.cancel();
    }
    window.stopZoom();
    if (open) {
      expanded=pane;
      slot.style.minHeight=slot.getBoundingClientRect().height+"px";
      frame.classList.add("maximized");
      for (const area of background) area.inert=true;
    }
    pane.open=open;
    button.setAttribute("aria-pressed",String(open));
    button.title=open ? "Exit full screen" : "Expand "+name;
    button.setAttribute("aria-label",button.title);
    button.querySelector("use").setAttribute("href",open ? "#close" : "#expand");
    const finish=()=>{
      pane.animation?.cancel();
      pane.animation=null;
      if (!open) {
        frame.classList.remove("maximized");
        slot.style.minHeight="";
        for (const area of background) area.inert=false;
        expanded=null;
        button.focus({preventScroll:true});
      }
    };
    if (motion.matches || !frame.animate) return finish();
    const to=bounds(open ? frame : slot);
    pane.animation=frame.animate([from,to],{
      duration:open ? 440 : 360, easing:"cubic-bezier(.22,.9,.24,1)", fill:"both"
    });
    pane.animation.onfinish=finish;
  }
  function expandable(frame,button,name,...background) {
    const pane={frame,button,name,background,open:false};
    button.onclick=()=>resizePane(pane,!pane.open);
  }
  expandable($("viewport"),$("wide"),"bundle view",$("workspace"));
  expandable($("run-folder"),$("data-wide"),"run data",$("figure"),$("run-tabs").parentElement);
  window.addEventListener("resize",()=>expanded?.animation?.finish());
  document.addEventListener("click",e=>{if (!e.target.closest("#filter")) $("filter").open=false;});
  document.addEventListener("keydown",e=>{
    if (e.key!=="Escape" || $("method-dialog").open) return;
    if ($("filter").open) {
      $("filter").open=false;
      $("filter").querySelector("summary").focus();
    } else if (expanded?.open) {
      resizePane(expanded,false);
    } else if (!expanded && !$("annotations").hidden) {
      $("close-guide").click();
    }
  });
  pins();
  execute();
})();
