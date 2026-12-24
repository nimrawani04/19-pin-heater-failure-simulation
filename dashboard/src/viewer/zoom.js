// A continuous orthographic camera. Fractional levels are projected by bundle.js.
function namespaceSVG(html,prefix){
  return html.replace(/(id="|href="#|url\(#)([\w-]+)/g,'$1'+prefix+'-$2');
}
function traceGeometry(html,amount){
  if(amount<=0)return '';
  if(amount>=1)return html;
  // Reduce solid surfaces first, then retract the outlines along their paths.
  const ink=Math.min(1,amount*1.25);
  const fill=Math.max(0,(amount-.45)/.55);
  return '<g opacity="'+Math.min(1,amount*6)+'" fill-opacity="'+fill+'">'+
    html.replace(/<(path|polyline|polygon|ellipse|rect|circle) /g,
      '<$1 pathLength="1" stroke-dasharray="1 1" stroke-dashoffset="'+(1-ink)+'" ')
    .replaceAll('<use ','<use opacity="'+amount+'" ')+'</g>';
}
(() => {
  const plate=document.querySelector('.drawing');
  let frame,viewport;
  function stop(){
    cancelAnimationFrame(frame);
    viewport?.remove();
    viewport=null;
  }
  window.stopZoom=stop;
  // Optional: pace scales the time and warp replaces the easing. test.html chains flights with them.
  window.flyCamera=(from,to,assembly,loop,{pace=1,warp}={})=>{
    stop();
    if(matchMedia('(prefers-reduced-motion: reduce)').matches)return;
    viewport=document.createElementNS('http://www.w3.org/2000/svg','svg');
    viewport.setAttribute('class','zoom-copy');
    viewport.setAttribute('aria-hidden','true');
    viewport.setAttribute('viewBox','0 0 600 525');
    plate.append(viewport);
    const clamp=t=>Math.min(1,Math.max(0,t));
    const smooth=t=>clamp(t)**2*(3-2*clamp(t));
    const start=performance.now(),distance=Math.abs(to-from);
    const pinStep=Math.max(from,to)===3;
    const normal=distance===1?1050:730;
    const lengths=Array.from({length:distance},(_,i)=>
      pinStep && i===(from===3?0:distance-1)?1650:normal);
    const duration=lengths.reduce((a,b)=>a+b,0);
    const ease=warp || (t=>t);
    function paint(ms){
      const t=clamp((ms-start)/(duration*pace));
      if(t>=1){stop();return}
      let elapsed=ease(t)*duration,step=0;
      while(step<distance-1 && elapsed>=lengths[step]) elapsed-=lengths[step++];
      const local=elapsed/lengths[step];
      const position=from+Math.sign(to-from)*(step+(warp || lengths[step]===1650?local:smooth(local)));
      let html;
      if(position<1){
        // Use the projected FPS casing as the optical anchor at every loop yaw.
        const camera={shell:1-smooth((position-.38)/.34)};
        const pipes=loop(camera);
        const magnification=Math.pow(493/camera.height,position);
        const x=camera.x+(300-camera.x)*(1-position)/magnification;
        const y=camera.y+(262.5-camera.y)*(1-position)/magnification;
        const w=600/magnification,h=525/magnification;
        html='<svg width="600" height="525" viewBox="'+[x-w/2,y-h/2,w,h].join(' ')+'"><g opacity="'+
          (1-smooth((position-.51)/.48))+'">'+pipes+'</g></svg>';
        if(position>.32){
          // The emerging bundle shares the casing centre and the same camera scale.
          const ratio=magnification*camera.height/493;
          const cx=300+(camera.x-x)*magnification,cy=262.5+(camera.y-y)*magnification;
          html+='<svg x="'+(cx-300*ratio)+'" y="'+(cy-262.5*ratio)+'" width="'+(600*ratio)+
            '" height="'+(525*ratio)+'" viewBox="0 0 600 525">'+
            assembly(1,true,smooth((position-.32)/.57))+'</svg>';
        }
      }else html=assembly(position,true);
      viewport.innerHTML=namespaceSVG(html,'flight');
      frame=requestAnimationFrame(paint);
    }
    paint(start);
  };
  plate.addEventListener('pointerdown',stop,true);
  window.addEventListener('resize',stop);
  document.addEventListener('keydown',stop);
})();
