// Both the display tables and the three offline CSVs read the same rows.
(function () {
  "use strict";
  const C = Thermal.constants;
  const columns = {
    bundle: [
      ["time_s","Time (s)"],["electrical_W","Input (W)"],["active_W","Active (W)"],
      ["outside_W","Outside (W)"],["coolant_W","To coolant (W)"],["rise_K","Rise (K)"],
      ["inlet_C","Inlet (°C)"],["outlet_C","Outlet (°C)"],["mean_coolant_C","Mean coolant (°C)"],
      ["electrical_J","Input (J)"],["active_J","Active (J)"],["outside_J","Outside (J)"],
      ["coolant_J","To coolant (J)"],["stored_change_J","Δ stored (J)"],["residual_J","Residual (J)"],
      ["case","Case"],["flow_kg_s","Flow (kg/s)"],["nominal_W","Setting (W)"],["off_ids","Off pins"]
    ],
    rods: [
      ["time_s","Time (s)"],["pin_id","Pin"],["powered","Powered"],["wall_C","Wall (°C)"],
      ["electrical_W","Input (W)"],["active_W","Active (W)"],["to_coolant_W","To coolant (W)"],
      ["electrical_J","Input (J)"],["coolant_J","To coolant (J)"],["stored_change_J","Δ stored (J)"],
      ["case","Case"],["flow_kg_s","Flow (kg/s)"]
    ],
    settings: [["parameter","Parameter"],["value","Value"],["unit","Unit"],["classification","Class"],["source","Source or assumption"]]
  };
  function provenance(s) {
    const paper = "Marinari et al. (2019), doi:10.1016/j.nucengdes.2018.12.024";
    return [
      ["Case",s.name,"","assumed","Selected run, constant flow"],
      ["Mass flow",s.flow,"kg/s",s.flow===C.natural || s.flow===C.assisted ? "measured":"assumed",
        s.outside ? "Outside ADP00 range, h and start use nearest reference" :
          s.flow===0 ? "Dry, no liquid present" : "Run input, ADP00 Table 2 references"],
      ["Duration",s.duration,"s","assumed","Outages applied at t = 0"],
      ["Off pins",s.off.join("|") || "none","ID","assumed","Fixed outage set"],
      ["Powered pins",s.activeCount,"pins","derived","Total minus off pins"],
      ["Electrical input",s.electrical,"W","derived","Zero when all off, otherwise nominal"],
      ["Per powered pin",s.perPin,"W","derived","Equal sharing among survivors"],
      ["Above indicative limit",s.overLimit,"","derived","Comparison only, no power clipping"],
      ["Initial flow",s.initialFlow,"kg/s","assumed","All-on equilibrium within reference range, dry starts separately"],
      ["Initial wall",s.initial,"°C",s.flow ? "derived" : "assumed",s.flow ? "Inlet + 27000 / (M (1 - exp(-G/M)))" : "Ideal dry initial state"],
      ["Run h",s.h,"W/(m² K)","derived","Shared by all pins, linear between references, zero if dry"],
      ["Pin count",C.count,"pins","measured",paper+", Fig. 3"],
      ["Diameter",C.diameter,"m","measured","Marinari section 2, outside diameter"],
      ["Active length",C.length,"m","measured","Marinari section 2"],
      ["Wall area",C.area,"m²/pin","derived","Pi times diameter times active length"],
      ["Nominal power",C.nominal,"W","measured","Marinari Tables 2 and 3, held fixed by assumption"],
      ["Indicative flux",C.flux,"W/m²","assumed","Marinari section 2 approximate value, unverified as a limit"],
      ["Indicative power",C.area*C.flux,"W/pin","derived","Indicative flux times wall area"],
      ["Active fraction",C.fraction,"1","assumed","Rounded ADP00 Table 2 ratio, reused for dry and outage cases"],
      ["Outside fraction",0.1,"1","derived","Remainder outside active section or unaccounted"],
      ["Rod capacity",C.capacity,"J/K","assumed","Estimated volume fractions 55% alloy, 35% BN, 10% copper"],
      ["Coolant cp",C.cp,"J/(kg K)","derived","Rounded from ADP00 Table 2 heat, flow and rise"],
      ["Wet inlet",C.inlet,"°C","derived","ADP00 assisted Fig. 16 reconstruction, held fixed for all wet runs"],
      ["Dry start",C.dryStart,"°C","assumed","Ideal dry heating"],
      ["Dry heat loss",0,"W","assumed","No radiation, air or support losses"],
      ["Natural flow",C.natural,"kg/s","measured","ADP00 Table 2, final"],
      ["Assisted flow",C.assisted,"kg/s","measured","ADP00 Table 2, initial"],
      ["LBE conductivity",11.5,"W/(m K)","assumed","Rounded property near test temperatures, first model brief"],
      ["Hydraulic diameter",0.00384,"m","derived","Benchmark geometry, doi:10.1007/s13369-024-09480-x section 2"],
      ["Natural Nu",4.4,"1","derived","ADP00 Table 5, section B"],
      ["Assisted Nu",5,"1","derived","ADP00 Table 4, section B"],
      ["Natural h",C.hLow,"W/(m² K)","derived","Rounded Nu k / hydraulic diameter, Table 5"],
      ["Assisted h",C.hHigh,"W/(m² K)","derived","Rounded Nu k / hydraulic diameter, Table 4"],
      ["Output spacing",C.sampleInterval,"s","assumed","Plus exact final time"],
      ["Maximum wet step",s.step,"s","assumed","RK4 wet, direct linear heating dry"]
    ];
  }

  function* rows(kind, run, from=0, end=run.samples.length, pin=null) {
    const s=run.settings;
    if (kind==="settings") {
      yield* provenance(s);
      return;
    }
    for (let i=from;i<end;i++) {
      const r=run.samples[i];
      if (kind==="bundle") {
        yield [r.t,s.electrical,s.active,s.outsidePower,r.pickup,r.rise,s.inlet,r.outlet,r.mean,
          r.electricalJ,r.activeJ,r.outsideJ,r.coolantJ,r.storedJ,r.residual,s.name,s.flow,C.nominal,s.off.join("|") || "none"];
      } else {
        for (let id=pin || 1; id<=(pin || C.count); id++) {
          const p=run.pin(r,id);
          yield [r.t,id,Number(p.power>0),p.wall,p.power,p.active,p.q,p.electricalJ,p.coolantJ,p.storedJ,s.name,s.flow];
        }
      }
    }
  }

  function save(name,blob) {
    const link=document.createElement("a");
    link.href=URL.createObjectURL(blob);
    link.download="nacie-up-"+name;
    document.body.append(link);
    link.click();
    link.remove();
    setTimeout(()=>URL.revokeObjectURL(link.href),30000);
  }
  function csv(kind,run) {
    const encode = v => typeof v==="string" && /[",\r\n]/.test(v) ? '"'+v.replaceAll('"','""')+'"' : v;
    const chunks=["\ufeff",columns[kind].map(c=>c[0]).join(",")+"\r\n"];
    let buffer="";
    for (const row of rows(kind,run)) {
      buffer+=row.map(encode).join(",")+"\r\n";
      if (buffer.length>65536) {
        chunks.push(new Blob([buffer]));
        buffer="";
      }
    }
    chunks.push(buffer);
    save(kind+".csv",new Blob(chunks,{type:"text/csv;charset=utf-8"}));
  }
  function svg(name,element) {
    save(name+".svg",new Blob([new XMLSerializer().serializeToString(element)],{type:"image/svg+xml;charset=utf-8"}));
  }
  function drawing() {
    const level=Number(document.getElementById("zoom").value);
    const copy=document.getElementById(level===3?"pin-rod":"bundle-svg").cloneNode(true);
    copy.querySelectorAll(".short-name").forEach(el=>el.remove());
    copy.querySelectorAll("[tabindex]").forEach(el=>el.removeAttribute("tabindex"));
    const box=copy.viewBox.baseVal;
    const ns=copy.namespaceURI;
    if (copy.dataset.annotated==="true" && box.width===600 && copy.dataset.exploded!=="true") {
      const legend=document.createElementNS(ns,"text");
      legend.textContent=level===2 && copy.dataset.sensors!=="true" ?
        "① Heater pin · ② Wire spacer · ③ Hexagonal wrapper" : document.getElementById("scale-caption").textContent;
      legend.setAttribute("x",300);
      legend.setAttribute("y",box.height+14);
      legend.setAttribute("text-anchor","middle");
      legend.setAttribute("font-family","Arial, sans-serif");
      legend.setAttribute("font-size",12);
      copy.append(legend);
      box.height+=32;
    }
    const paper=document.createElementNS(ns,"rect");
    for (const k of ["x","y","width","height"]) paper.setAttribute(k,box[k]);
    paper.setAttribute("fill","white");
    copy.prepend(paper);
    copy.setAttribute("width",600);
    copy.setAttribute("height",600*box.height/box.width);
    svg(["loop","fps","bundle","pin-3"][level],copy);
  }
  window.RunData={columns, rows, csv, svg, drawing};
})();
