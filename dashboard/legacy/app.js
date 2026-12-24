(function () {
  "use strict";

  const byId = id => document.getElementById(id);
  const layout = FPSGeometry.rows;
  const buttons = new Map();
  const disabled = new Set();
  let result;
  let index = 0;
  let frame = null;

  // Match the pin IDs and orientation of Fig. 3 in the paper.
  for (const row of layout) {
    const line = document.createElement("div");
    line.className = "pin-row";
    for (const id of row) {
      const button = document.createElement("button");
      button.dataset.pin = id;
      button.textContent = id;
      button.addEventListener("click", () => window.togglePin(id));
      buttons.set(id, button);
      line.append(button);
    }
    byId("array").append(line);
  }

  function plot() {
    PinStudy.updateBundle(result.powersKW,index);
    if(byId("bundle-grid").hidden)window.drawChart(result,index,byId("plot-kind").value);
  }

  function showTime() {
    const point = result.series[index];
    byId("flow").textContent = point.flow.toFixed(2);
    byId("rise").textContent = point.rise.toFixed(1);
    byId("target").textContent = point.target.toFixed(1) + " °C";
    byId("error").textContent = (point.rise - point.target).toFixed(1).replace("-", "−") + " °C";
    byId("gas").checked = index === 0 && frame === null;
    let regime = "Forced circulation";
    if (index === 100) regime = "Natural circulation";
    else if (index > 0 || frame !== null) regime = point.gas.toFixed(1) + " Nl/min";
    byId("regime").textContent = regime;
    byId("time").value = index;
    byId("time").style.setProperty("--progress", index + "%");
    byId("clock").textContent = point.t.toFixed(2) + " s";
    byId("time").setAttribute("aria-valuetext", byId("clock").textContent);
    const run = byId("run");
    run.querySelector("use").setAttribute("href", frame === null ? "#play" : "#pause");
    let action = "Run 1 s";
    if (frame !== null) action = "Pause";
    else if (index === 100) action = "Replay";
    else if (index > 0) action = "Resume";
    run.querySelector("span").textContent = action;
    plot();
  }

  function updatePins() {
    result = window.RodModel.simulate({ off: disabled, mode: "shutoff", auto: byId("auto").checked });
    const count = result.activeCount;
    for (const [id, button] of buttons) {
      const on = !disabled.has(id);
      button.setAttribute("aria-pressed", String(on));
      button.title = "Pin " + id + " · " + (on ? result.pinKW.toFixed(3) + " kW" : "Off");
      button.setAttribute("aria-label", button.title);
    }
    let preset = "custom";
    if (count === 19) preset = "all";
    else if (!count) preset = "none";
    else if (count === 7 && result.off[0] === 8) preset = "seven";
    byId("preset").value = preset;
    byId("count").textContent = count;
    byId("per").textContent = result.pinKW.toFixed(3);
    byId("total").textContent = result.totalKW.toFixed(2);
    const change = 100 * (result.pinKW / (30 / 19) - 1);
    let adjustment = "Equal power sharing";
    if (!count) adjustment = "All pins off";
    else if (!result.auto) adjustment = "Fixed pin power";
    else if (count < 19) adjustment = "+" + change.toFixed(2) + "% per pin";
    byId("adjustment").textContent = adjustment;
    const warning = byId("warning");
    warning.hidden = result.feasible;
    warning.textContent = count
      ? "Target exceeds the " + result.limitKW.toFixed(2) + " kW per-pin ceiling. Enable at least 3 pins."
      : "All pins are off. Enable at least 3 pins to reach the target.";
    window.drawBundle(result);
    showTime();
  }

  window.togglePin = function (id) {
    id = Number(id);
    if (!buttons.has(id)) return;
    if (!disabled.delete(id)) disabled.add(id);
    updatePins();
  };

  byId("preset").addEventListener("change", event => {
    const preset = event.target.value;
    disabled.clear();
    for (const id of buttons.keys()) {
      if (preset === "none" || (preset === "seven" && id > 7)) disabled.add(id);
    }
    updatePins();
  });
  byId("auto").addEventListener("change", updatePins);

  function stop() {
    if (frame !== null) cancelAnimationFrame(frame);
    frame = null;
  }

  function play() {
    stop();
    if (index === 100) index = 0;
    const start = performance.now() - index * 10;
    function step(now) {
      index = Math.max(0, Math.min(100, Math.floor((now - start) / 10)));
      frame = index < 100 ? requestAnimationFrame(step) : null;
      showTime();
    }
    frame = requestAnimationFrame(step);
    showTime();
  }

  byId("run").addEventListener("click", () => {
    if (frame === null) return play();
    stop();
    showTime();
  });
  byId("time").addEventListener("input", event => {
    stop();
    index = event.target.valueAsNumber;
    showTime();
  });
  byId("gas").addEventListener("change", event => {
    stop();
    index = 0;
    if (event.target.checked) showTime();
    else play();
  });

  function chartTitle() {
    const mode=byId("plot-kind").value;
    byId("plot-title").lastChild.textContent=({power:" Power",thermal:" Gas shutoff",temperature:" Pin °C"})[mode];
    byId("plot-note").textContent=mode==="temperature"
      ?"Ideal heating from 25 °C, 80 J/°C per pin, no cooling. Pins with equal power overlap."
      :"The 1 s gas shutoff interpolates between steady states. Coolant settling takes longer.";
  }
  function bundleView(csv){
    if(csv)byId("plot-kind").value="temperature";
    PinStudy.toggle("bundle",csv);
    document.querySelector('[data-save="chart"]').hidden=csv;
    chartTitle();
    plot();
  }
  byId("bundle-switch").querySelectorAll("button").forEach((button,i)=>{
    button.onclick=()=>bundleView(i===1);
  });
  byId("plot-kind").onchange=()=>bundleView(false);
  window.addEventListener("resize", plot);
  window.addEventListener("beforeprint", plot);
  window.addEventListener("afterprint", plot);

  function expand(open) {
    byId("figure").classList.toggle("expanded", open);
    const wide = byId("wide");
    wide.setAttribute("aria-pressed", String(open));
    wide.title = open ? "Close expanded view" : "Expand bundle view";
    wide.setAttribute("aria-label", wide.title);
    wide.querySelector("use").setAttribute("href", open ? "#close" : "#expand");
  }
  byId("wide").addEventListener("click", () => expand(!byId("figure").classList.contains("expanded")));
  byId("method").addEventListener("click", () => byId("method-dialog").showModal());

  function menu(open) {
    byId("choices").hidden = !open;
    byId("export").setAttribute("aria-expanded", String(open));
  }
  byId("export").addEventListener("click", () => menu(byId("choices").hidden));
  byId("choices").addEventListener("click", event => {
    const button = event.target.closest("[data-save],[data-pin-save]");
    if (!button) return;
    menu(false);
    if(button.dataset.pinSave) return PinStudy.save(button.dataset.pinSave);
    if (button.dataset.save === "print") window.print();
    else if(button.dataset.save==="temperatures") PinStudy.downloadBundle(result.powersKW);
    else window.exportData(button.dataset.save, result, index);
  });
  document.addEventListener("click", event => {
    if (!event.target.closest(".export")) menu(false);
  });
  document.addEventListener("keydown", event => {
    if (event.key !== "Escape") return;
    if (!byId("choices").hidden) {
      menu(false);
      byId("export").focus();
    } else if (byId("figure").classList.contains("expanded")) {
      expand(false);
      byId("wide").focus();
    }
  });

  window.addEventListener("pin-enter",()=>{stop();showTime()});
  byId("reset-all").addEventListener("click", () => {
    if(document.body.classList.contains("single")) return PinStudy.reset();
    stop();
    index = 0;
    disabled.clear();
    byId("auto").checked = true;
    byId("plot-kind").value = "temperature";
    bundleView(false);
    chartTitle();
    expand(false);
    window.resetDrawing();
    updatePins();
  });
  chartTitle();
  updatePins();
})();
