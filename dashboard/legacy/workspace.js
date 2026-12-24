// Only loaded by Test 1. Simulation state and the renderer stay shared.
(() => {
  const layout=document.querySelector(".spread");
  const bar=document.getElementById("divider");
  const narrow=matchMedia("(max-width: 920px)");
  let ratio=.51;
  function resize(next){
    const width=layout.clientWidth;
    const low=Math.max(.32,375/width);
    const high=Math.min(.68,1-490/width);
    ratio=Math.min(high,Math.max(low,next));
    layout.style.setProperty("--split",ratio*100+"%");
    for(const [name,value] of Object.entries({min:low,max:high,now:ratio})){
      bar.setAttribute("aria-value"+name,Math.round(value*100));
    }
  }
  function fit(){if(!narrow.matches)resize(ratio)}
  fit();
  window.addEventListener("resize",fit);
  bar.onpointerdown=e=>{
    if(e.button!==0)return;
    bar.setPointerCapture(e.pointerId);
    layout.classList.add("resizing");
  };
  bar.onpointermove=e=>{
    if(bar.hasPointerCapture(e.pointerId))resize((e.clientX-layout.getBoundingClientRect().left)/layout.clientWidth);
  };
  bar.onlostpointercapture=()=>layout.classList.remove("resizing");
  bar.ondblclick=()=>resize(.51);
  bar.onkeydown=e=>{
    const next={ArrowLeft:ratio-.025,ArrowRight:ratio+.025,Home:.51}[e.key];
    if(next!==undefined){e.preventDefault();resize(next)}
  };
  for(const section of document.querySelectorAll(".settings")){
    const heading=section.querySelector("h2");
    const button=document.createElement("button");
    button.innerHTML='<svg><use href="#down"/></svg>'+heading.textContent;
    button.setAttribute("aria-expanded","true");
    heading.replaceChildren(button);
    button.onclick=()=>button.setAttribute("aria-expanded",String(!section.classList.toggle("collapsed")));
  }
  const chart=document.getElementById("chart-svg");
  // Refit the plot when the divider moves. Wait for any camera flight to
  // finish, since the shared viewer cancels a flight on a window resize.
  let redraw;
  function refresh(){
    if(!chart.parentElement.clientWidth)return;
    if(document.querySelector(".zoom-copy")){
      redraw=requestAnimationFrame(refresh);
      return;
    }
    window.dispatchEvent(new Event("resize"));
  }
  new ResizeObserver(()=>{
    cancelAnimationFrame(redraw);
    redraw=requestAnimationFrame(refresh);
  }).observe(chart.parentElement);
})();
