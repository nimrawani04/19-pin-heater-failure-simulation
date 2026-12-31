// Offline downloads for the current run. CSV columns use the model's units.
(function () {
  "use strict";

  function csv(kind, result, cursor) {
    const context = {
      reference: "ADP00",
      model: "quasi-steady",
      mode: result.mode,
      cursor_s: cursor.t,
      off_ids: result.off.join("|") || "none",
      active_count: result.activeCount,
      auto_calibration: result.auto,
      target_feasible: result.feasible,
      required_per_active_kW: result.requiredKW,
      pin_limit_kW: result.limitKW,
      bundle_electrical_kW: result.totalKW
    };
    const rows = kind === "pins"
      ? result.powersKW.map((power, i) => ({
          pin_id: i + 1,
          powered: power > 0,
          electrical_kW: power,
          bundle_target_rise_K: cursor.target,
          bundle_rise_K: cursor.rise,
          ...context
        }))
      : result.series.map(s => ({
          time_s: s.t,
          gas_NL_min: s.gas,
          coolant_kg_s: s.flow,
          cp_J_kg_K: s.cp,
          target_rise_K: s.target,
          uncompensated_rise_K: s.uncompensated,
          calibrated_rise_K: s.calibrated,
          selected_rise_K: s.rise,
          baseline_effective_kW: s.baselineEffectiveKW,
          uncompensated_effective_kW: s.rawEffectiveKW,
          selected_effective_kW: s.effectiveKW,
          per_active_electrical_kW: result.pinKW,
          ...context
        }));
    // All fields are fixed labels, numbers, booleans or pipe-separated IDs.
    const lines = [Object.keys(rows[0]).join(",")];
    for (const row of rows) lines.push(Object.values(row).join(","));
    return new Blob([lines.join("\r\n") + "\r\n"], { type: "text/csv;charset=utf-8" });
  }

  function figure(kind, result, cursor) {
    const svg = document.getElementById(kind + "-svg").cloneNode(true);
    svg.querySelectorAll("[data-ui], :scope > title, :scope > desc").forEach(node => node.remove());
    const box = svg.viewBox.baseVal;
    if (kind === "bundle" && svg.dataset.annotated === "true" && box.width===600 && svg.dataset.exploded!=="true") {
      const legend = document.createElementNS(svg.namespaceURI, "text");
      legend.setAttribute("x", box.width / 2);
      legend.setAttribute("y", box.height + 14);
      legend.setAttribute("text-anchor", "middle");
      legend.setAttribute("font-family", "Arial, sans-serif");
      legend.setAttribute("font-size", "14");
      legend.textContent = svg.dataset.level==="2" && svg.dataset.sensors!=="true"
        ? "① Heater pin · ② Wire spacer · ③ Hexagonal wrapper"
        : document.getElementById("scale-caption").textContent;
      legend.setAttribute("font-size","12");
      svg.append(legend);
      box.height += 32;
    }
    if (box.width && box.height) {
      const scale=kind==="bundle"?600/box.width:1;
      svg.setAttribute("width", box.width*scale);
      svg.setAttribute("height", box.height*scale);
    }
    const title = document.createElementNS(svg.namespaceURI, "title");
    title.textContent = kind === "bundle" ? "NACIE-UP " + document.getElementById("fig-title").lastChild.textContent.trim() : "NACIE-UP simulation";
    const desc = document.createElementNS(svg.namespaceURI, "desc");
    desc.textContent = [
      "Quasi-steady estimate at " + cursor.t.toFixed(2) + " s, " + result.mode + ".",
      "Disabled pins: " + (result.off.join(", ") || "none") + ".",
      "Auto calibration " + (result.auto ? "on" : "off") + ".",
      result.pinKW.toFixed(4) + " kW per powered pin.",
      "ADP00 reference rise " + cursor.target.toFixed(2) + " K.",
      "Calculated rise " + cursor.rise.toFixed(2) + " K."
    ].join(" ");
    if(kind==="chart" && document.getElementById("plot-kind").value==="temperature"){
      desc.textContent="Ideal pin temperature at "+cursor.t.toFixed(2)+" s. Start at 25 °C, capacity 80 J/°C, no cooling. Disabled pins "+(result.off.join(", ")||"none")+".";
    }
    if(svg.dataset.compact==="true")desc.textContent+=" Representative FPS with a compressed axis.";
    if(svg.dataset.exploded==="true")desc.textContent+=" Exploded schematic. Parts separated for inspection.";
    const paper = document.createElementNS(svg.namespaceURI, "rect");
    paper.setAttribute("x", box.x);
    paper.setAttribute("y", box.y);
    paper.setAttribute("width", "100%");
    paper.setAttribute("height", "100%");
    paper.setAttribute("fill", "white");
    svg.prepend(title, desc, paper);
    return new Blob([new XMLSerializer().serializeToString(svg)], { type: "image/svg+xml;charset=utf-8" });
  }

  window.exportData = function (kind, result, index) {
    const cursor = result.series[index];
    const isCSV = kind === "series" || kind === "pins";
    const data = isCSV ? csv(kind, result, cursor) : figure(kind, result, cursor);
    const link = document.createElement("a");
    link.href = URL.createObjectURL(data);
    const name = kind === "bundle" ? ["loop","fps","bundle"][document.getElementById("zoom").value] : kind;
    link.download = "nacie-up-" + name + (isCSV ? ".csv" : ".svg");
    document.body.append(link);
    link.click();
    link.remove();
    setTimeout(() => URL.revokeObjectURL(link.href), 30000);
  };
})();
