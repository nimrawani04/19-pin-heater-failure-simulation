// Shared orthographic model for the compact pin bundle and full assembly.
(function () {
  "use strict";

  const svg = document.getElementById("bundle-svg");
  const rod = document.getElementById("pin-rod");
  const view = document.getElementById("view");
  const tip = document.getElementById("read-pin");
  const { sin, cos, PI } = Math;
  const {dimensions, pins, planes, sensors} = FPSGeometry;
  const byId = id => document.getElementById(id);
  const zoom = byId("zoom");
  const probeButton = byId("probes");
  const sensorPicker = byId("sensor-id");
  const info = byId("info");
  let annotated = false;
  let level = 2;
  // Steps 3 and 4 of the rail draw the model itself, step 5 is the single pin.
  const PIN=5;
  let stage=0,slice=11,picked=null,sideways=false,live=null,flight=0;
  // open: the slice has left the stack. focus: it fills the plate. near: drawn at the size of the assembly.
  let motion={open:1,focus:0,near:0};
  let plate=9.8,settle=null,assemblyFlow=null;
  // While a pin and its channels change places, only pin 3 is drawn and its end is measured.
  let solo=false,pinEnd=null;
  const powered=id=>result.powersKW[id-1]>0;
  let flowing=!matchMedia("(prefers-reduced-motion: reduce)").matches;
  const position=()=>single?PIN:stage||level;
  let exploded=false,compact=false;
  let single = false, pinSensors = false;
  let section = "B";
  let sensorMode = false;
  let selected = null;
  // The original dashboard opts in. Test 1 retains the legacy camera and map.
  const numbered = svg.hasAttribute("data-numbered");
  let compactFraction=0, morphFrame=0;
  let defaultCamera=numbered;
  let azimuth = numbered ? 0 : -.32;
  let elevation = numbered ? PI/2 : Math.asin(1 / Math.sqrt(3));
  let result;
  let drag;
  let pendingFrame = 0;
  let inspectionView;
  const ink = "#19191c";
  const round = n => Math.round(n * 100) / 100;
  const xy = (x,y) => round(x) + "," + round(y);

  function line(points, color=ink, width=1) {
    return `<polyline points="${points}" fill="none" stroke="${color}" stroke-width="${width}"/>`;
  }
  function polygon(points, fill, width=1) {
    return `<polygon points="${points.join(" ")}" fill="${fill}" stroke="${ink}" stroke-width="${width}"/>`;
  }
  function ellipse(x,y,rx,ry,fill,stroke=ink,width=1) {
    return `<ellipse cx="${round(x)}" cy="${round(y)}" rx="${round(rx)}" ry="${round(ry)}" fill="${fill}" stroke="${stroke}" stroke-width="${width}"/>`;
  }
  function callout(number,x,y,endX,endY) {
    return line(xy(x,y)+" "+xy(endX,endY), "white", 3.6)
      + line(xy(x,y)+" "+xy(endX,endY), ink, 0.95)
      + ellipse(endX,endY,3.2,3.2,ink,"white")
      + ellipse(x,y,12.4,12.4,"white")
      + `<text x="${x}" y="${y+5}" font-size="15" text-anchor="middle">${number}</text>`;
  }
  function project(x,y,angle=azimuth) {
    return {u:x*cos(angle)-y*sin(angle), depth:x*sin(angle)+y*cos(angle)};
  }

  const gizmo=byId("orientation"),grid=byId("grid-plane");
  const axes=[];
  const colors=["#d64a40","#48834a","#356fba"];
  let perspective=!numbered,cameraDistance=1050;
  const projection=byId("projection");
  function syncProjection(){
    view.querySelector('[value="iso"]').textContent=perspective?"Perspective 1":"Isometric";
    for(const surface of [svg,rod])surface.dataset.projection=perspective?"perspective":"orthographic";
    projection.setAttribute("aria-pressed",String(perspective));
    projection.title=perspective?"Switch to orthographic":"Switch to perspective";
  }
  syncProjection();
  function changeProjection(){
    window.stopZoom();
    perspective=!perspective;
    syncProjection();
    render();
  }
  projection.onclick=changeProjection;
  function setGrid(active){
    grid.toggleAttribute("hidden",!active);
    byId("nav-grid").setAttribute("aria-pressed",String(active));
    render();
  }
  function projectionPitch(amount,angle=elevation){
    const u=clamp((Math.abs(angle)-PI/3)/(PI/6));
    return angle+Math.sign(angle)*PI/6*u*u*(1-u)*amount;
  }
  function syncNavigation(){
    const pitch=projectionPitch(single || level===1 ? 1 : 0);
    const a=cos(azimuth),b=sin(azimuth),s=sin(pitch),c=cos(pitch);
    const basis=[[a,b*s,b*c],[b,-a*s,-a*c],[0,-c,s]];
    // Separate crowded handles in screen space without changing the camera.
    const handles=axes.map(({button,i,sign})=>{
      const [x,y,z]=basis[i].map(n=>n*sign);
      button.hidden=z<-.9999;
      button.style.zIndex=String(11+Math.round(10*z));
      button.dataset.facing=String(z>.9999);
      return {button,i,sign,x:x*38,y:y*38};
    }).filter(h=>!h.button.hidden);
    for(let pass=0;pass<5;pass++)for(const [j,h] of handles.entries()){
      for(const k of handles.slice(j+1)){
        const dx=h.x-k.x,dy=h.y-k.y,d=Math.hypot(dx,dy);
        const gap=22+(h.sign+k.sign);
        if(d>=gap)continue;
        const shift=(gap-d)/2;
        const sx=d>.001?dx/d:1,sy=d>.001?dy/d:0;
        h.x+=sx*shift;h.y+=sy*shift;
        k.x-=sx*shift;k.y-=sy*shift;
      }
    }
    let lines="";
    for(const {button,i,sign,x,y} of handles){
      button.style.left=(50+x)+"%";
      button.style.top=(50+y)+"%";
      if(sign===1)lines+=`<path d="M50 50L${50+x} ${50+y}" stroke="${colors[i]}" stroke-width="1.7"/>`;
    }
    gizmo.querySelector("svg").innerHTML=lines;
    if(grid.hasAttribute("hidden"))return;
    // Grid vertices and the model share the same origin, lens and camera axes.
    const origin=level===0 && !single ? 269:263;
    const f=perspective?cameraDistance:Infinity;
    const spacing=36/Math.pow(2,Math.floor(Math.log2(magnification)));
    const limit=2400;
    const position=v=>{
      const k=1/(1-v[2]/f);
      return xy(300+v[0]*k,origin+v[1]*k);
    };
    const segment=(axis,offset,t)=>{
      const at=h=>position(axis.map((v,i)=>v*h+offset[i]*t));
      // Clip before the near plane so lines never flip across the lens.
      const available=.92*f-offset[2]*t;
      if(Math.abs(axis[2])<1e-8 && available<=0)return "";
      const lo=axis[2]<0?Math.max(-limit,available/axis[2]):-limit;
      const hi=axis[2]>0?Math.min(limit,available/axis[2]):limit;
      return lo<hi?"M"+at(lo)+"L"+at(hi):"";
    };
    let html="";
    function plane(x,y,opacity){
      if(!opacity)return;
      let major="",minor="";
      for(let i=-Math.floor(limit/spacing);i<=limit/spacing;i++){
        if(!i)continue;
        const path=segment(x,y,i*spacing)+segment(y,x,i*spacing);
        if(i%5)minor+=path;else major+=path;
      }
      html+=`<g opacity="${opacity}" fill="none" stroke="#a3acb8">
       <path vector-effect="non-scaling-stroke" opacity=".21" stroke-width=".8" d="${minor}"/>
       <path vector-effect="non-scaling-stroke" opacity=".36" stroke-width=".9" d="${major}"/></g>`;
    }
    const floor=smooth((Math.abs(s)-.025)/.22);
    plane(basis[0],basis[1],floor);
    plane(Math.abs(a)>Math.abs(b)?basis[0]:basis[1],basis[2],1-floor);
    basis.forEach((axis,i)=>{
      if(Math.hypot(axis[0],axis[1])>.01)html+=`<path vector-effect="non-scaling-stroke" d="${segment(axis,[0,0,0],0)}" stroke="${colors[i]}" opacity=".55" stroke-width="1.05"/>`;
    });
    grid.innerHTML=html;
  }
  for(let i=0;i<3;i++)for(const sign of [-1,1]){
    const button=document.createElement("button");
    button.title=(sign===1?"+":"−")+"XYZ"[i]+" view";
    button.setAttribute("aria-label",button.title);
    button.style.setProperty("--axis",colors[i]);
    if(sign===1)button.textContent="XYZ"[i];else button.className="negative";
    button.onclick=()=>{
      defaultCamera=false;
      const direction=button.dataset.facing==="true"?-sign:sign;
      resetLens();
      azimuth=i===0?direction*PI/2:i===1 && direction===1?PI:0;
      elevation=i===2?direction*PI/2:0;
      view.value=i===2 && direction===1?"plan":i===1 && direction===-1?"front":"rotate";
      render();
    };
    axes.push({button,i,sign});
    gizmo.append(button);
  }
  function dragControl(control,move,click){
    let start;
    control.addEventListener("pointerdown",e=>{
      if(!e.isPrimary || e.button!==0)return;
      start={x:e.clientX,y:e.clientY,moved:false};
      e.target.setPointerCapture(e.pointerId);
    });
    control.addEventListener("pointermove",e=>{
      if(!start || start.released || !e.isPrimary)return;
      const dx=e.clientX-start.x,dy=e.clientY-start.y;
      if(!start.moved && Math.hypot(dx,dy)<3)return;
      start={x:e.clientX,y:e.clientY,moved:true};
      move(dx,dy);
    });
    control.addEventListener("pointercancel",()=>start=null);
    control.addEventListener("click",e=>{
      if(start?.moved && e.detail){e.preventDefault();e.stopPropagation()}
      else click?.();
      start=null;
    },true);
    control.addEventListener("pointerup",()=>{if(start)start.released=true});
  }
  function panBy(dx,dy){
    const unit=(single?rod:svg).getScreenCTM().a;
    cx-=dx/unit;cy-=dy/unit;lens(1);
  }
  dragControl(gizmo,(dx,dy)=>orbit(dx*.012,dy*.012));
  byId("nav-grid").onclick=()=>setGrid(grid.hasAttribute("hidden"));

  function render() {
    if (pendingFrame) cancelAnimationFrame(pendingFrame);
    pendingFrame=0;
    cameraDistance=1050;
    tip.hidden=true;
    if(single) {
      rod.innerHTML=exploded ? window.Slices.pinLayers({azimuth,elevation,perspective,annotated}) : renderAssembly(3);
    } else if(stage) {
      if(live)svg.innerHTML=window.Slices.stack({azimuth,elevation,perspective,annotated,exploded,slice,picked,sideways,plate,quiet,powered,...live,...motion});
    } else if(level === 0) {
      svg.innerHTML=window.drawLoop({azimuth,elevation,activeCount:result.activeCount,annotated,exploded,perspective,state:live?.loop,flowing});
    } else {
      svg.innerHTML=renderAssembly(level);
    }
    if (numbered && !single && !stage && level===2) {
      for (const group of svg.querySelectorAll("[data-pin]")) {
        const cap=group.querySelector("ellipse:last-of-type");
        const id=group.dataset.pin;
        cap.setAttribute("tabindex","0");
        cap.setAttribute("role","button");
        cap.setAttribute("aria-label","Pin "+id);
        cap.setAttribute("aria-pressed",String(result.powersKW[id-1]>0));
      }
    }
    syncNavigation();
  }

  window.refreshPin=()=>{ if(single) render() };
  const mix=(a,b,t)=>a+(b-a)*t;
  const clamp=x=>Math.max(0,Math.min(1,x));
  const smooth=x=>clamp(x)**2*(3-2*clamp(x));
  // Rebuild projected vertices at every camera position. No image transforms.
  function renderAssembly(position, moving=false, reveal=1) {
    const span=clamp(2-position), progress=clamp(position-2);
    // Hold the original pin geometry and camera until the last peer retracts.
    const isolation=smooth(progress/.4);
    const focus=smooth((progress-.57)/.43);
    // Retract the terminal hardware before closing the axial field of view.
    const terminalInk=clamp((span-.76)/.24);
    const reach=smooth(span/.76);
    const full=span===1;
    const FPSDrawing=compactFraction===0 ? window.FPSDrawing :
      compactFraction===1 ? window.FPSDrawing.compact : window.FPSDrawing.intermediate(compactFraction);
    const split=exploded && !moving && position===2;
    const spread=split?1.78:1;
    const annotated=!split && !moving && !focus && document.body.classList.contains("annotated");
    const sensorMode=!moving && !focus && svg.dataset.sensors==="true";
    // Spin about the longitudinal axis. Remove the pin's projected offset
    // below so neither yaw nor pitch moves the midpoint off the optical axis.
    const tiltToDetail=defaultCamera && moving ? smooth(1-Math.abs(position-2)) : 0;
    const yaw=defaultCamera && moving ? mix(-.32,0,tiltToDetail) : azimuth;
    const angle=defaultCamera && moving ? mix(Math.asin(1/Math.sqrt(3)),PI/2,tiltToDetail) : elevation;
    // Ease the last 30 degrees for long, narrow models. The derivative
    // reaches zero at the pole, so fitting the projected length stays smooth.
    const pitch=projectionPitch(focus+reach,angle);
    const s=sin(pitch), c=cos(pitch);
    const below = s<0;
    const plan = c < .001 && !below;
    const scale = FPSDrawing.scale;
    const enlarged=byId("pin-width").getAttribute("aria-pressed")==="true";
    const radial=mix(scale,356/dimensions.heated*(enlarged?10:1),focus);
    const radius = radial*dimensions.diameter/2;
    // Geometric interpolation keeps apparent width changes gradual as the camera backs out.
    const total = 356*(FPSDrawing.length/356)**reach;
    const height = total*mix(1,FPSDrawing.rodLength/FPSDrawing.length,reach);
    const inner = mix(171,dimensions.apothem*scale/cos(PI/6),reach);
    const shell = inner + 9;
    const top = 263-total*c/2;
    // Use a continuous fit through the top view. Avoid a zoom jump when a
    // sensor plan is tilted even slightly away from vertical.
    const radiusLimit=split?122*spread+36:shell;
    const collarDrop=split && !full?190:0;
    const extent = (total+collarDrop)*c + 2*radiusLimit*Math.abs(s);
    const detailFit=sensorMode ? Math.min(79/61,Math.max(1,473/extent)) :
      numbered && !split ? Math.max(1,Math.min(1.3,495/extent)) : 1;
    const assemblyFit=Math.min(split?270/radiusLimit:Infinity,mix(detailFit,1.15,span),mix(Math.max(493,detailFit*(356*c+360*Math.abs(s))),493,span)/extent);
    const baseFit=mix(assemblyFit,
      Math.min(280/(2*radial*(dimensions.diameter/2+dimensions.wire)),436/(height*c+2*radial*(dimensions.diameter/2+dimensions.wire)*Math.abs(s))),focus);
    const depthBound=baseFit*(total*Math.abs(s)/2+mix(radiusLimit,radius+dimensions.wire*radial,focus)*c);
    // Keep the cap plane at the same scale and centre in both projections.
    // A long lens limits foreshortening of the far pins while retaining depth.
    const focal=numbered ? Math.max(5000,depthBound*24) : Math.max(1050,depthBound*3);
    const correction=numbered ? baseFit*total*Math.abs(s)/(2*focal) : Math.min(.27,depthBound/1150);
    const fit=baseFit/(perspective ? 1+correction : 1);
    if(!moving)cameraDistance=focal;
    if(!moving && position===2)plate=scale*fit;
    const factor=(z,d)=>perspective?1/(1-fit*((total/2-z)*s+d*c)/focal):1;
    const projectPoint = (u,z,d=0) => {
      const k=fit*factor(z,d);
      return {x:300+k*u,y:263+k*((z-total/2)*c+d*s)};
    };
    const ordered = pins.map(pin => {
      const {u,depth} = project(pin.x*scale*spread,pin.y*scale*spread,yaw);
      return {id:pin.id, home:pin, u, depth, x:300+u, y:top+depth*s};
    }).sort((a,b)=>a.depth-b.depth);
    const at = (i, r, z) => {
      const theta = i*PI/3+yaw;
      const p=modelPoint(r*cos(theta),z+collarDrop,r*sin(theta));
      return xy(p.x,p.y);
    };
    const ring = (r,z) => Array.from({length:6},(_,i)=>at(i,r,z));
    const lip = height-104;
    const front = i => sin((i+0.5)*PI/3+yaw) > 0;
    const face = (i,r,z1,z2) => [at(i,r,z1),at(i+1,r,z1),at(i+1,r,z2),at(i,r,z2)];
    const parts = [`<defs>
      <linearGradient id="steel">
        <stop stop-color="#c5c6ca"/><stop offset=".14" stop-color="#f6f6f6"/>
        <stop offset=".3" stop-color="#fff"/><stop offset=".67" stop-color="#e9e9eb"/>
        <stop offset=".9" stop-color="#c9cace"/><stop offset="1" stop-color="#aaaaaf"/>
      </linearGradient>
      <linearGradient id="inactive">
        <stop stop-color="#48494e"/><stop offset=".38" stop-color="#82838a"/><stop offset="1" stop-color="#414249"/>
      </linearGradient>
    </defs><g font-family="Arial, sans-serif" stroke-linejoin="round" stroke-linecap="round" fill="${ink}">`];
    const target=ordered.find(pin=>pin.id===3);
    const centerX=300+focus*target.u, centerY=263+focus*target.depth*s+collarDrop*c/2;
    function modelPoint(u,z,d){
      const depth=d-focus*target.depth;
      const k=factor(z,depth);
      return {x:centerX+(u-focus*target.u)*k,y:263+((z-total/2)*c+depth*s)*k+focus*target.depth*s,k};
    }
    parts.push(`<g transform="translate(300 263) scale(${fit}) translate(${-centerX} ${-centerY})">`);
    if(!moving)assemblyFlow=tracerView();
    if(solo){
      const axis=modelPoint(0,0,0);
      pinEnd={azimuth:yaw,elevation:pitch,scale:fit*scale,at:[300+fit*(axis.x-centerX),263+fit*(axis.y-centerY)]};
    }
    // Screen position of a point in the liquid, or null behind a pin or the wrapper.
    function tracerView(){
      const only=focus===1,size=only?radial:scale,rods=only?[target]:ordered,shut=height-104;
      return (x,y,z)=>{
        const q=only ? project((x-target.home.x)*size,(y-target.home.y)*size,yaw) : project(x*size,y*size,yaw);
        const u=q.u+(only?target.u:0),d=q.depth+(only?target.depth:0),axial=full ? FPSDrawing.depth(z) : height*(1-z/600);
        if(c>.001){
          const climb=s/c;
          for(const rod of rods)if(rod.depth>d && Math.abs(rod.u-u)<radius){
            // The line of sight meets the pin at its far side first.
            const at=axial-Math.max(0,rod.depth-Math.sqrt(radius*radius-(rod.u-u)**2)-d)*climb;
            if(at>0 && at<height)return null;
          }
          if(!only){
            const exit=Math.sqrt(Math.max(0,inner*inner-u*u));
            if(axial-Math.max(0,exit-d)*climb>shut)return null;
          }
        }else if(below)return null;
        const p=modelPoint(u,axial,d);
        return [300+fit*(p.x-centerX),263+fit*(p.y-centerY)];
      };
    }
    const frameInk=solo?0:clamp(1-isolation*2.4)*reveal;
    if(split){
      parts.push('<g stroke="#95959b" stroke-dasharray="5 5" fill="none" pointer-events="none">');
      for(const pin of ordered){
        const u=pin.u/spread,d=pin.depth/spread;
        parts.push(`<path stroke-width=".8" vector-effect="non-scaling-stroke" d="M${xy(300+u,top+d*s)}L${xy(pin.x,pin.y)}"/>`);
      }
      parts.push('</g>');
    }
    const terminals = () => traceGeometry(FPSDrawing.terminals({point:perspective?modelPoint:null,ordered,face,front,c,s,polygon,ellipse,line,xy}),terminalInk*reveal);
    if(terminalInk>0 && !plan && !below) {
      parts.push(`<g opacity="${smooth(total*c/160)}">`,terminals(),"</g>");
    }
    if(collarDrop)for(let i=0;i<6;i++){
      parts.push(`<path d="M${at(i,shell,height-collarDrop)}L${at(i,shell,lip)}" stroke="#999" stroke-dasharray="4 5"/>`);
    }
    const rear=parts.length;
    // Draw the far half of the wrapper, then the rods in order of depth,
    // then the near half, which hides the lower ends of the rods.
    const rim = below ? height : lip;
    parts.push(polygon(ring(inner,below ? lip : height-3),"#47484e"));
    for(let i=0;i<6;i++) {
      if(front(i)) continue;
      parts.push(polygon(face(i,inner,lip,height-3),"#929398"));
      parts.push(polygon([at(i,shell,rim),at(i+1,shell,rim),at(i+1,inner,rim),at(i,inner,rim)],"#fff"));
    }
    parts.push(traceGeometry(parts.splice(rear).join(""),frameInk));
    const r = radius;
    const ry = r*Math.abs(s);
    const length = (height-4*(1-focus-reach))*c;
    // The original detail plate deliberately shows two turns in a compact frame.
    // Full FPS follows the physical lead through the entrance and outlet regions.
    const wireWidth = mix(mix(10.4,dimensions.wire*scale,plan?1:reach),dimensions.wire*356/dimensions.heated*(enlarged?10:1),focus);
    const wireR = r + mix(3.8,wireWidth/2,plan?1:reach+focus);
    const wirePoints = [];
    const steps = Math.round(mix(184,460,reach+focus));
    for(let j=0;j<=steps;j++) {
      const t = j/steps;
      // Interpolate the helix in object space, keeping its midpoint registered.
      const turns = mix(mix(2*t,FPSDrawing.turns(t)+1,reach), (planes.A-dimensions.heated*(1-t))/dimensions.lead+1,focus);
      const a = yaw + turns*2*PI;
      const axial = mix(11+t*(height-18), t*height,reach+focus);
      wirePoints.push({z:axial,d:wireR*sin(a),x:wireR*cos(a),y:axial*c+wireR*sin(a)*s, front:sin(a)>=0});
    }
    const spacer=(a,b)=>"rgb("+a.map((v,i)=>Math.round(mix(v,b[i],reach+focus))).join(",")+")";
    const edge=spacer([26,26,29],[224,68,8]);
    const core=spacer([202,203,208],[255,101,30]);
    const glint=spacer([250,250,250],[255,157,82]);
    function wire(near,amount=1,pin=null) {
      let d = "";
      let pen = "M";
      for (const point of wirePoints.slice(0,Math.ceil(amount*wirePoints.length))) {
        if(point.front !== near) { pen="M"; continue; }
        const p=pin?modelPoint(pin.u+point.x,point.z,pin.depth+point.d):point;
        d += pen+xy(p.x,p.y);
        pen="L";
      }
      return `<g fill="none"><path d="${d}" stroke="${edge}" stroke-width="${wireWidth}"/>
        <path d="${d}" stroke="${core}" stroke-width="${wireWidth*.78}"/>
        <path d="${d}" stroke="${glint}" stroke-width="${wireWidth*.34}" transform="translate(${-wireWidth*.08} 0)"/></g>`;
    }
    // A single reusable pair of paths keeps pointer movement inexpensive.
    parts.push(`<defs><g id="wireBack">${wire(false)}</g><g id="wireFront">${wire(true)}</g></defs>`);
    const strokeScale=mix(1,Math.min(1,1/fit),focus);
    function capBand(on) {
        const band = c*Math.min(9,r*.45);
        const sweep = below ? 1 : 0;
        parts.push(`<path d="M${-r} 0v${band}a${r} ${ry} 0 0 ${sweep} ${r*2} 0v${-band}a${r} ${ry} 0 0 ${1-sweep} ${-r*2} 0Z" fill="${on?"#d64616":"#787980"}" stroke="${ink}" stroke-width="${strokeScale}"/>`);
    }
    function capFace(pin,on,x,y,k) {
      const label=numbered && position===2 && !moving && !quiet && s>.65;
      const rim=focus===1 ? "url(#steel)" : on ? "#ff8f62" : "#fafafa";
      const fill=on ? "#ff6733" : "#dfdfe2";
      parts.push(ellipse(x,y,r*k,ry*k,rim,ink,1.2*strokeScale),
        ellipse(x,y,r*k*.865,ry*k*.865,fill,ink,.85*strokeScale));
      if (label || ((annotated || sensorMode) && (plan || (sensorMode && Math.abs(s)>.43 && !full)))) {
        const size=numbered && position===2 && !sensorMode ? 17 : 16;
        parts.push(`<text text-anchor="middle" x="${x}" y="${y+(numbered ? size*.34*k : 5)}" font-size="${size*k}">${pin.id}</text>`);
      } else if (!on && !focus) {
        const d=11*k;
        parts.push(line(xy(x-d,y-d*s)+" "+xy(x+d,y+d*s),ink,1.5),
          line(xy(x-d,y+d*s)+" "+xy(x+d,y-d*s),ink,1.5));
      }
    }
    const endFade=focus || full || (numbered && moving) ? smooth(1-length/(2*r)) : Number(c<=.001);
    for (const pin of ordered) {
      const persistence=pin.id===3 ? 1 : solo ? 0 : clamp(1-isolation*1.55+Math.max(0,.36-.0026*Math.hypot(pin.u-target.u,pin.depth-target.depth)));
      const amount=persistence*reveal;
      if(amount<=0)continue;
      const begin=parts.length;
      const on = !numbered && pin.id===3 && focus>.5 ? PinStudy.enabled : result.powersKW[pin.id-1]>0;
      const color = on ? "#ff6733" : "#dfdfe2";
      const body = on ? "steel" : "inactive";
      if(perspective){
        const a=modelPoint(pin.u,0,pin.depth);
        const b=modelPoint(pin.u,numbered ? height-4*(1-focus-reach) : height,pin.depth);
        const cap=below?b:a;
        const ra=r*a.k,rb=r*b.k;
        parts.push(`<g data-pin="${pin.id}">`);
        if(endFade<1){
          parts.push(`<g opacity="${1-endFade}">`,wire(false,amount,pin));
          const outline="M"+xy(a.x-ra,a.y)+"L"+xy(b.x-rb,b.y)+
            `a${rb} ${rb*Math.abs(s)} 0 0 0 ${2*rb} 0L`+xy(a.x+ra,a.y)+
            `a${ra} ${ra*Math.abs(s)} 0 0 0 ${-2*ra} 0Z`;
          parts.push(`<path d="${outline}" fill="url(#${body})" stroke="${ink}" stroke-width="${numbered?1.1*strokeScale:strokeScale}"/>`);
          if (numbered) parts.push(line(xy(a.x+ra*.87,a.y+Math.min(1,length))+" "+xy(b.x+rb*.87,b.y),"#63646a",.65*strokeScale));
          parts.push(wire(true,amount,pin));
          if (numbered) {
            parts.push(`<g transform="translate(${a.x} ${a.y}) scale(${a.k})">`);
            capBand(on);
            parts.push("</g>");
          }
          parts.push("</g>");
        }
        if (numbered) capFace(pin,on,cap.x,cap.y,cap.k);
        else {
          parts.push(ellipse(cap.x,cap.y,r*cap.k,ry*cap.k,"url(#steel)",ink,strokeScale));
          parts.push(ellipse(cap.x,cap.y,r*cap.k*.865,ry*cap.k*.865,color,ink,strokeScale));
          if((annotated||sensorMode)&&plan)parts.push(`<text x="${cap.x}" y="${cap.y+5}" font-size="16" text-anchor="middle">${pin.id}</text>`);
        }
        parts.push("</g>");
        if(amount<1)parts.push(traceGeometry(parts.splice(begin).join(""),amount));
        continue;
      }
      parts.push(`<g data-pin="${pin.id}" transform="translate(${xy(pin.x,pin.y)})">`);
      if(c>(focus || full ? .00001 : .001)) {
        if(endFade)parts.push(`<g opacity="${1-endFade}">`);
        parts.push(amount<1 ? wire(false,amount) : '<use href="#wireBack"/>');
        const outline = below
          ? `M${-r} 0a${r} ${ry} 0 0 1 ${r*2} 0V${length}H${-r}Z`
          : `M${-r} 0V${length}a${r} ${ry} 0 0 0 ${r*2} 0V0Z`;
        parts.push(`<path d="${outline}" fill="url(#${body})" stroke="${ink}" stroke-width="${1.1*strokeScale}"/>`);
        parts.push(line(xy(r*.87,Math.min(1,length))+" "+xy(r*.87,length),"#63646a",.65*strokeScale));
        parts.push(amount<1 ? wire(true,amount) : '<use href="#wireFront"/>');
        capBand(on);
        if(endFade)parts.push("</g>");
      }
      const cap = below ? length : 0;
      capFace(pin,on,0,cap,1);
      parts.push("</g>");
      if(amount<1)parts.push(traceGeometry(parts.splice(begin).join(""),amount));
    }
    if(endFade) for (const pin of ordered) {
      if((solo || isolation>.3) && pin.id!==3)continue;
      const phase=yaw+reach*FPSDrawing.turns(below?1:0)*2*PI+focus*(planes.A-(below?0:dimensions.heated))/dimensions.lead*2*PI;
      const tip=modelPoint(pin.u,below?height:0,pin.depth);
      const endY=tip.y;
      parts.push(`<g transform="translate(${tip.x} ${tip.y}) scale(${tip.k}) translate(${-pin.x} ${-tip.y})">`);
      parts.push(`<g opacity="${endFade}" pointer-events="none">`);
      if(focus>0)parts.push(ellipse(pin.x,endY,wireR,wireR,"none",edge,wireWidth),
        ellipse(pin.x,endY,wireR,wireR,"none",core,wireWidth*.84),
        ellipse(pin.x,endY,wireR,wireR,"none",glint,wireWidth*.15));
      parts.push(ellipse(pin.x+wireR*cos(phase),endY+wireR*sin(phase)*s,
        wireWidth/2,wireWidth/2*Math.abs(s),focus||full?glint:"#d6d6d8",ink,focus?1.2/fit:1),"</g></g>");
    }
    const frontStart=parts.length;
    let mark;
    for(let i=0;i<6;i++) {
      if(!front(i)) continue;
      const angle = (i+.5)*PI/3+yaw;
      const color = cos(angle)>.45 ? "#a7a8ad" : cos(angle)<-.45 ? "#f6f6f7" : "#dedfe2";
      parts.push(polygon(face(i,shell,lip,height),color,1.25));
      parts.push(polygon(face(i,shell,height-9,height-4),"#55565e",.8));
      parts.push(line(at(i,shell,lip+6)+" "+at(i+1,shell,lip+6),"#54545a",.7));
      parts.push(polygon([at(i,shell,rim),at(i+1,shell,rim),at(i+1,inner,rim),at(i,inner,rim)],"#fff"));
      const {x:mx,y:my}=projectPoint(shell*.866*cos(angle),(lip+height)/2,shell*.866*sin(angle));
      if(!mark || mx<mark.x) mark={x:mx,y:my};
    }
    parts.push(traceGeometry(parts.splice(frontStart).join(""),frameInk));
    if(terminalInk>0 && below) parts.push(terminals());
    parts.push("</g>");
    if(annotated) {
      if(full && plan) {
        parts.push('<text x="300" y="31" text-anchor="middle" font-size="15">39.34 mm inside flats · 8.40 mm pitch</text>');
        parts.push('<text x="300" y="503" text-anchor="middle" font-size="15">Pin Ø 6.55 mm · Wire Ø 1.75 mm</text>');
      } else if(full) {
        parts.push(FPSDrawing.labels({projectPoint,selected,sensors,line,xy,ellipse}));
      } else if(!sensorMode) {
        const left = ordered.reduce((a,b)=>a.u<b.u?a:b);
        const right = ordered.reduce((a,b)=>a.u>b.u?a:b);
        const wrap = wirePoints.find(p=>p.front && p.y>28*c && p.y<210*c && p.x>0);
        parts.push('<g pointer-events="none">');
        if (plan) {
          const upper = ordered.find(pin => pin.id === 11);
          const rimAngle = 2*PI/3 + yaw;
          const end=projectPoint(upper.u-11,0,upper.depth-12);
          parts.push(callout(1,92,60,end.x,end.y));
          const wireEnd=projectPoint(right.u+wireR*cos(yaw),0,right.depth+wireR*sin(yaw));
          parts.push(callout(2,522,181,wireEnd.x,wireEnd.y));
          const rimPoint=projectPoint((shell-4)*cos(rimAngle),rim,(shell-4)*sin(rimAngle));
          parts.push(callout(3,69,419,rimPoint.x,rimPoint.y));
        } else {
          const tip=projectPoint(left.u,0,left.depth);
          parts.push(callout(1,92,60,tip.x,tip.y));
          const point = wrap || wirePoints.find(p=>p.front);
          const hit=projectPoint(right.u+point.x,point.z,right.depth+point.d);
          parts.push(callout(2,522,181,hit.x,hit.y));
          parts.push(callout(3,69,419,mark.x,mark.y));
        }
        parts.push("</g>");
      }
      if(!full && sensorMode) {
        parts.push(`<text x="30" y="35" font-family="Georgia, serif" font-size="19">Section ${section} · ${planes[section]} mm</text>`);
      }
      if(!sensorMode && grid.hasAttribute("hidden")) {
        parts.push('<g class="drawing-axes">');
        const axes = [[cos(yaw),sin(yaw)*s,"x"],[sin(yaw),-cos(yaw)*s,"y"],[0,-c,"z"]];
        for(const [dx,dy,label] of axes) {
          if (Math.hypot(dx,dy)<.15) continue;
          const x=530+dx*40, y=465+dy*40;
          parts.push(line("530,465 "+xy(x,y),"#43444a",1.1));
          parts.push(ellipse(x,y,1.9,1.9,ink,ink,0));
          const offset = 40 + 13 / Math.hypot(dx, dy);
          parts.push(`<text x="${530+dx*offset}" y="${470+dy*offset}" text-anchor="middle" font-family="Georgia,serif" font-size="15" font-style="italic">${label}</text>`);
        }
        parts.push("</g>");
      }
    }
    if(sensorMode) {
      const visible = full ? [...sensors] : sensors.filter(tc=>tc.plane===section);
      // The inspected marker is always drawn last, above the other projected probes.
      visible.sort((a,b)=>Number(a.id===selected)-Number(b.id===selected));
      for(const probe of visible) {
        const {u,depth}=project(probe.x*scale,probe.y*scale);
        const axial=full ? FPSDrawing.depth(probe.z) : 0;
        const {x,y}=projectPoint(u,axial,depth);
        const bulk=probe.type==="bulk";
        const active=selected===probe.id;
        const size=full && !plan ? 3 : 5;
        if(active && annotated) {
          const rightSide=!full && u>=0;
          const anchorX=rightSide ? 550 : 50;
          const anchorY=y>263 ? 475 : 51;
          const leader=xy(x,y)+" "+xy(anchorX,anchorY);
          parts.push('<g pointer-events="none">',line(leader,"white",3),line(leader,ink,1.25));
          parts.push(`<text x="${rightSide ? 580 : 20}" y="${anchorY+18}" text-anchor="${rightSide ? "end" : "start"}" font-size="16" stroke="white" stroke-width="5" paint-order="stroke">${sensorLabel(probe)}</text></g>`);
        }
        parts.push(`<g data-tc="${probe.id}"><title>${sensorLabel(probe)}</title>`);
        if(active) {
          parts.push(ellipse(x,y,9,9,"none","white",5),ellipse(x,y,9,9,"none",ink,2.5));
        }
        parts.push(ellipse(x,y,size,size,bulk?ink:"white",bulk?"white":ink,1.3));
        parts.push(ellipse(x,y,size*.3,size*.3,bulk?"white":ink,"none"));
        parts.push(ellipse(x,y,size+2,size+2,"transparent","none"),"</g>");
      }
    }
    parts.push("</g>");
    if((pinSensors || document.body.classList.contains("pin-info")) && focus===1 && !moving){
      parts.push(pinReadings({radial,yaw,height,c,projectPoint}));
    }
    const html=parts.join("");
    return focus===1 && !moving ? namespaceSVG(html,"solo") : html;
  }

  // Pin 3 carries 13 wall thermocouples in one line, TC55 to TC67, every 43.66 mm from 38 mm up
  // (ENEA LP2-108, p. 21). They face the channel between pins 1, 2 and 3.
  function pinReadings({radial,yaw,height,c,projectPoint}){
    const axis=pins.find(pin=>pin.id===3),named=document.body.classList.contains("pin-info");
    const row=sensors.filter(tc=>tc.type==="axial").map(tc=>{
      const {u,depth}=project((tc.x-axis.x)*radial,(tc.y-axis.y)*radial,yaw);
      return {tc,behind:depth<0,...projectPoint(u,height*(1-tc.z/dimensions.heated),depth)};
    });
    const shown=pinSensors ? row : row.filter(r=>r.tc.plane),small=rod.clientWidth<420;
    const dots=pinSensors ? row.map(({tc,x,y,behind})=>
      `<g opacity="${behind?.45:1}">${ellipse(x,y,4.5,4.5,behind?"white":"#ff632e",ink,1.2)}</g>`).join("") : "";
    // From above, the sensors lie on one point.
    if(c<.3)return dots;
    const middle=(shown.length-1)/2,centre=(shown[0].y+shown.at(-1).y)/2,natural=(shown.at(-1).y-shown[0].y)/(shown.length-1);
    const pitch=Math.sign(natural)*Math.max(19,Math.abs(natural));
    const text=(x,y,value,anchor="start",weight=400)=>`<text x="${x}" y="${round(y)}" text-anchor="${anchor}" font-size="15" font-weight="${weight}" xml:space="preserve">${value}</text>`;
    return `<g font-family="Arial" pointer-events="none">`+shown.map(({tc,x,y},i)=>{
      const at=centre+(i-middle)*pitch,T=pinSensors && live && window.Engine.sensor(live.frame,3,3,tc.z,live.off);
      return line(xy(x,y)+" "+xy(392,at)+" "+xy(404,at),"#76767a",.8)+
        (pinSensors ? (small ? text(196,at+5,"TC"+tc.id,"end") : text(411,at+5,"TC"+tc.id))+(live?text(small?520:512,at+5,T.toFixed(1)+" °C","end",600):"") : text(411,at+5,tc.plane))+
        (named && !(small && pinSensors) ? text(596,at+5,(pinSensors && tc.plane?tc.plane+"  ":"")+tc.z.toFixed(0)+" mm","end") : "");
    }).join("")+"</g>"+dots;
  }

  function sensorLabel(tc) {
    return "TC "+String(tc.id).padStart(2,"0")+" · "+(tc.pin ? "Pin "+tc.pin : tc.channel);
  }
  sensorPicker.add(new Option("Select a sensor", ""));
  for(const tc of sensors) sensorPicker.add(new Option(sensorLabel(tc), tc.id));

  const headings=["Primary loop","Full FPS","Pin assembly"];
  const captions=[
    "Select the FPS to inspect the bundle. Fittings and probe locations are schematic.",
    "True proportions · 600 mm heated · *Terminal layout estimated. Select A, B or C for a section.",
    "Open circles mark wall sensors. Solid circles mark coolant probes. Marker outlines are enlarged."
  ];
  const zoomNames=["Primary loop","Full FPS","Pin detail"];
  const descriptions=[
    "NACIE-UP primary loop with thermocouple stations. Select the FPS to inspect it.",
    "Full fuel pin simulator. Middle-drag to rotate. Click a pin to switch it. Show labels to locate each measurement plane.",
    "Pin bundle cutaway. Click a pin to switch it. Middle-drag to rotate or use the arrow keys."
  ];
  function updateGuide(inspecting) {
    const guide=byId("annotations");
    guide.hidden=!annotated;
    if (!annotated) return;
    const key=!single && !stage && level===2 && !inspecting && !exploded;
    const touch=matchMedia("(pointer: coarse)").matches;
    const orbit=touch ? "Drag to rotate." : "Middle-drag to orbit. Hold Shift to pan.";
    let caption, hint;
    if (stage===3) {
      caption=exploded ? "The 12 slices, moved apart." : "12 slices of 50 mm. Height is shortened.";
      hint="Select a slice. Select it again to open it.";
    } else if (stage===4) {
      caption=exploded ? "Channels and pins, moved apart." : "54 channels between 19 pins.";
      hint=exploded ? "Use the layers button to reassemble." : sideways ? "Arrows show flow pushed sideways by the wires." : "Use the eye to show sideways flow.";
    } else if (single && exploded) {
      caption="Five layers of a pin.";
      hint="The heater is the orange tube.";
    } else if (single) {
      caption="A, B and C mark heights along pin 3.";
      hint=pinSensors ? "The dots mark sensor positions." : "Use the eye to show sensor positions.";
    } else if (exploded) {
      caption=level===2 ? "Pins and wrapper are separated." : "Loop components are separated.";
      hint="Use the layers button to reassemble.";
    } else if (inspecting) {
      caption=level===2 ? "Open circles mark walls. Solid dots mark coolant." : "67 thermocouples along the assembly.";
      hint="Select a probe to inspect its position.";
    } else if (level===0) {
      caption="Select the FPS to inspect the bundle.";
      hint="Fittings and probe positions are schematic.";
    } else if (level===1) {
      caption=(compact ? "Shortened axis" : "True scale")+" · 600 mm heated · *Estimated terminals";
      hint="Select A, B or C to see that section.";
    } else {
      caption="";
      hint=orbit;
    }
    byId("detail-key").hidden=!key;
    byId("loop-measures").hidden=single || stage>0 || level!==0 || exploded;
    byId("scale-caption").hidden=key;
    byId("scale-caption").textContent=caption;
    byId("detail-hint").textContent=hint;
  }

  function controls() {
    const detail = level===2 && !stage;
    const inspecting = level!==0 && !stage && sensorMode;
    const tc = selected ? sensors[selected-1] : null;
    zoom.value=position();
    zoom.setAttribute("aria-valuetext",single?"Pin 3":["","","","Slices","Channels"][stage] || zoomNames[level]);
    svg.dataset.level=stage||level;
    svg.dataset.exploded=String(exploded);
    svg.dataset.section=section;
    svg.dataset.sensors=String(inspecting);
    svg.dataset.annotated=String(annotated);
    document.body.classList.toggle("annotated",!single && annotated);
    document.body.classList.toggle("pin-info",single && annotated);
    info.setAttribute("aria-pressed",String(annotated));
    info.title=annotated ? "Hide labels and explanations" : "Show labels and explanations";
    info.setAttribute("aria-label",info.title);
    svg.setAttribute("aria-label", stage===3 ? "The 12 slices of the model, coloured by temperature." : stage===4 ? "Channels and pins of one slice, coloured by temperature." : level===1 ? "Full FPS. Rotate to inspect, switch pins in Assembly." : descriptions[level]);
    byId("fig-title").lastChild.textContent=single?" Pin 3":" "+(["","","","Slices","Channels"][stage] || headings[level]);
    byId("slice-picker").hidden=!stage;
    byId("slice").value=slice;
    byId("view-picker").hidden=false;
    svg.dataset.compact=String(compact);
    byId("explode").hidden=!single && !stage && level===1;
    byId("compact").hidden=single || stage>0 || level!==1;
    byId("compact").setAttribute("aria-pressed",String(compact));
    byId("compact").title=compact?"Restore true proportions":"Representative FPS";
    byId("explode").setAttribute("aria-pressed",String(exploded));
    byId("explode").title=exploded?"Reassemble":"Exploded view";
    byId("flow").setAttribute("aria-pressed",String(flowing));
    byId("flow").title="Coolant flow, "+(level===0 && !stage && !single ? window.Flow.FASTER+"× faster" : window.Flow.SLOWER+"× slower")+" than real";
    probeButton.hidden=single || stage===4 ? exploded : stage===3 || !stage && level===0;
    probeButton.title=stage===4 ? "Sideways flow" : "Sensors";
    probeButton.setAttribute("aria-label",probeButton.title);
    probeButton.setAttribute("aria-controls",single?"pin-rod":"sensor-tools");
    probeButton.setAttribute("aria-pressed",String(single?pinSensors:stage===4?sideways:inspecting));
    byId("sensor-tools").hidden=!inspecting;
    sensorPicker.value=selected || "";
    const z=tc ? tc.z : planes[section];
    byId("sensor-height").textContent=tc || detail ? "z = "+Number(z.toFixed(2))+" mm" : "67 thermocouples";
    const description=byId("sensor-description");
    if(tc) {
      const location = tc.type==="bulk" ? "Coolant probe · Ø0.50 mm" :
        (tc.type==="axial" ? "Pin 3 axial line" : "Wall probe") + " · Ø0.35 mm";
      description.textContent=location + (tc.plane ? " · Section "+tc.plane : "") +
        (tc.pin && tc.channel ? " · Faces "+tc.channel : "");
    } else {
      description.textContent = detail ? "5 coolant probes · 13 wall probes · 1 from the pin 3 line" :
        "15 coolant probes · 39 wall probes at A/B/C · 13 along pin 3";
    }
    if (numbered) {
      updateGuide(inspecting);
    } else {
      byId("scale-caption").hidden=!annotated || (detail && !inspecting);
      byId("scale-caption").textContent=compact?"Representative FPS · 600 mm heated":captions[level];
      if(exploded)byId("scale-caption").hidden=true;
      byId("detail-hint").hidden=exploded || !annotated || level===0 || inspecting;
      byId("detail-key").hidden=exploded || !annotated || !detail || inspecting;
    }
    for(const button of document.querySelectorAll("[data-zoom]")) {
      button.setAttribute("aria-pressed",String(+button.dataset.zoom===position()));
    }
    for(const button of document.querySelectorAll("[data-section]")) {
      button.setAttribute("aria-pressed",String(detail && button.dataset.section===section));
    }
  }

  function setView(name) {
    
    resetLens();
    azimuth = name === "iso" ? -.32 : 0;
    elevation = name === "plan" ? PI/2 : name === "front" ? 0 : Math.asin(1/Math.sqrt(3));
    view.value=name;
    render();
  }
  // The rail is one road. A jump drives through every stop between, and a new choice
  // on the way turns round at the next stop.
  let goal=null,chained=false,warp=null,pace=1,quiet=false;
  function changeScale(next){
    if(next===position() && !settle){place(next);return}
    goal=next;
    if(settle)return;
    chained=false;warp=null;pace=1;
    leaveCloseUp();
  }
  // Zoom out and reassemble first, so every move starts from the whole drawing.
  function leaveCloseUp(){
    if(magnification>1){
      const from=[magnification,cx,cy];
      animate(260,t=>{t=part(t,0,1);magnification=from[0]**(1-t);cx=mix(from[1],300,t);cy=mix(from[2],262.5,t);lens(1);return false},leaveCloseUp);
    }else if(exploded || compact){
      const ghost=snapshot();
      exploded=compact=false;compactFraction=0;
      controls();render();
      animate(300,t=>{fade(ghost,part(t,0,1));return false},drive);
    }else drive();
  }
  function drive(){
    const here=position();
    if(goal===null || here===goal){
      const labels=quiet;
      goal=null;chained=false;warp=null;pace=1;quiet=false;
      window.stopZoom();
      if(labels)render();
      return;
    }
    // A viewer without axial data uses the four-stop camera path.
    if(svg.hasAttribute("data-direct-pin") && (here===PIN || goal===PIN)){
      const destination=goal;
      goal=null;
      place(destination);
      fly(here===PIN?3:here,destination===PIN?3:destination);
      return;
    }
    const next=here+Math.sign(goal-here),first=!chained,last=next===goal,named=next===2 || next===4;
    // Speed up once, hold through the stops and slow down once.
    const rush=t=>t*t*(2-t);
    pace=first && last ? 1 : .62;
    warp=first && last ? null : first ? rush : last ? t=>1-rush(1-t) : t=>t;
    quiet=first ? named && !last : !(named && last);
    chained=!last;
    step(here,next);
  }
  // Show a stop at rest.
  function place(next){
    cancelAnimationFrame(morphFrame);
    compactFraction=0;
    exploded=false;compact=false;
    resetLens();
    window.stopZoom?.();
    // The default Detail cross-section hides the full axial geometry.
    // Use the existing isometric view elsewhere until the user picks a camera.
    if (defaultCamera) {
      const flat=next===2 || next===4;
      view.value=flat ? "plan" : "iso";
      azimuth=flat ? 0 : -.32;
      elevation=flat ? PI/2 : Math.asin(1/Math.sqrt(3));
    }
    const wasStage=stage;
    stage=next===3 || next===4 ? next : 0;
    motion={open:1,focus:stage===4?1:0,near:0};
    if(stage){sensorMode=false;selected=null;level=2}
    const returning=single && next===level && !wasStage;
    single=next===PIN;
    document.body.classList.toggle("single",single);
    tip.hidden=true;
    if(single) {
      window.dispatchEvent(new Event("pin-enter"));
      controls();
    } else {
      if(!returning && !stage){
        inspectionView=null;
        level=next;
        if(level===0) { sensorMode=false; selected=null; }
        if(level===2 && selected && !sensors[selected-1].plane) selected=null;
      }
      controls();
      if(!returning && !stage && level===2 && sensorMode)setView("plan");
    }
    render();
  }
  const still=matchMedia("(prefers-reduced-motion: reduce)");
  // paint gets the elapsed share. A drag settles the running move at its end.
  function animate(ms,paint,done){
    const begin=performance.now(),ease=warp || (t=>t),length=ms*pace;
    const end=draw=>{cancelAnimationFrame(flight);settle=null;paint(1);done?.();if(draw && !settle)render()};
    settle=end;
    (function tick(now){
      const t=still.matches?1:clamp((now-begin)/length);
      if(t===1){end(true);return}
      if(paint(ease(t))!==false)render();
      flight=requestAnimationFrame(tick);
    })(begin);
  }
  // Softer inside a longer drive, so a stop is passed without a pause.
  const part=(t,from,to)=>{const x=clamp((t-from)/(to-from));return warp?mix(x,smooth(x),.45):smooth(x)};
  // A copy of the current drawing lies over the next one and fades.
  function snapshot(){
    if(still.matches)return null;
    const from=document.querySelector(".zoom-copy") || (single?rod:svg),copy=from.cloneNode(false);
    copy.innerHTML=namespaceSVG(from.innerHTML,"ghost");
    for(const a of ["id","tabindex","role","aria-label"])copy.removeAttribute(a);
    copy.setAttribute("class","zoom-copy");copy.setAttribute("aria-hidden","true");
    return copy;
  }
  function fade(ghost,t,size=1){
    if(!ghost)return;
    if(t>=1){ghost.remove();return}
    if(!ghost.isConnected)svg.parentElement.append(ghost);
    ghost.style.opacity=1-t;
    const k=1/mix(1,size,t);
    if(size!==1)ghost.setAttribute("viewBox",[300-300*k,263-263*k,600*k,525*k].join(" "));
  }
  // The original flight between loop, FPS, assembly and pin.
  const fly=(from,to)=>window.flyCamera(from,to,renderAssembly,
    camera=>window.drawLoop({azimuth,elevation,activeCount:result.activeCount,annotated:false,camera,perspective,state:live?.loop,flowing}),{pace,warp});
  function turnFrom([a0,e0]){
    const a1=azimuth,e1=elevation,turn=((a0-a1+PI)%(2*PI)+2*PI)%(2*PI)-PI;
    return t=>{azimuth=a1+turn*(1-t);elevation=mix(e0,e1,t)};
  }
  function step(here,next){
    const camera=[azimuth,elevation];
    if(here===3 && next===2){fold(camera);return}
    const ghost=here===2 && next===3 ? snapshot() : null;
    place(next);
    if(next<3 && here<3){
      if(sensorMode){drive();return}
      fly(here,next);
      animate(1050,()=>false,drive);
    }else if(here===2){
      // The assembly turns into the stack at its own size, tilts, and one slice slides out.
      const face=turnFrom(camera);
      // From above, the stack starts in the clothes of the assembly and the change of picture cannot be seen.
      const above=camera[1]>1.5;
      animate(1700,t=>{const u=part(t,.06,.68);fade(ghost,part(t,0,above?.06:.3));face(u);motion={open:part(t,.58,1),focus:0,near:1-u,dress:1-clamp(t/.6)}},drive);
    }else if(next===PIN || here===PIN){
      const film=document.createElementNS("http://www.w3.org/2000/svg","svg");
      film.setAttribute("class","zoom-copy");film.setAttribute("aria-hidden","true");film.setAttribute("viewBox","0 0 600 525");
      svg.parentElement.append(film);
      animate(2100,t=>{film.innerHTML=namespaceSVG(growth(next===PIN?1-t:t),"film");return false},()=>{film.remove();drive()});
    }else{
      const face=turnFrom(camera);
      animate(1000,t=>{t=part(t,0,1);face(t);motion={open:1,focus:stage===4?t:1-t,near:0}},drive);
    }
  }
  // 0: pin 3 alone. 1: its slice, grown outward from the end of the pin.
  function growth(q){
    solo=true;
    // The pin takes its full width in the first third, the slice has the rest to grow.
    const pin=renderAssembly(3-(q<.34 ? q/.34*.43 : .43+(q-.34)/.66*.57),true);
    solo=false;
    const {at,scale,...view}=pinEnd,w=part(q,.45,1),size=mix(1,10.9/scale,w);
    const thick=mix(24,58,w),home=[300,263-thick/2*cos(view.elevation)],to=at.map((v,i)=>mix(v,home[i],w));
    const [x3,y3]=[-4.2,-7.275],edge=clamp((q-.33)/.62)*46;
    const reveal=(x,y)=>smooth((edge-Math.hypot(x-x3,y-y3))/14);
    const slab=edge>0 && live ? window.Slices.sheet({...live,...view,perspective,slice,quiet,powered},at,scale,thick/size,reveal) : "";
    const key=edge>0 && live ? `<g opacity="${round(clamp(edge/46))}">${window.Slices.key(live.range)}</g>` : "";
    return `<g transform="translate(${to}) scale(${size}) translate(${-at[0]} ${-at[1]})"><g opacity="${round(1-part(q,.66,.98))}">${pin}</g>${slab}</g>${key}`;
  }
  // The slice slides back and the stack turns up to the reader, then becomes the assembly.
  function fold(camera){
    if(defaultCamera){view.value="plan";azimuth=0;elevation=PI/2}
    const face=turnFrom(camera);
    let ghost,landed=false;
    for(const button of document.querySelectorAll("[data-zoom]"))button.setAttribute("aria-pressed",String(+button.dataset.zoom===2));
    zoom.value=2;
    animate(1700,t=>{
      const u=part(t,.22,.86);
      if(!landed){
        face(u);motion={open:1-part(t,0,.34),focus:0,near:u,dress:clamp((t-.28)/.56)};
        if(t<.88)return;
        landed=true;
        render();
        ghost=snapshot();
        stage=0;level=2;place(2);
      }
      fade(ghost,part(t,.88,1));
      return false;
    },drive);
  }
  function pick(next){
    picked=next && picked && picked.pin===next.pin && picked.channel===next.channel ? null : next;
    window.dispatchEvent(new CustomEvent("stage-pick",{detail:{slice,picked}}));
    controls();render();
  }
  function setSlice(next){
    slice=Math.max(0,Math.min(11,next));
    window.dispatchEvent(new CustomEvent("stage-pick",{detail:{slice,picked}}));
    controls();render();
  }
  window.setFrame=next=>{
    live=next;
    if((single ? pinSensors : stage || level===0) && !pendingFrame)pendingFrame=requestAnimationFrame(render);
  };
  for(let k=11;k>=0;k--)byId("slice").add(new Option(`Slice ${k+1}`,k));
  byId("slice").onchange=()=>setSlice(+byId("slice").value);
  function openSection(plane) {
    section=plane;
    selected=null;
    sensorMode=true;
    changeScale(2);
  }
  function inspect(id) {
    selected=id || null;
    const probe=sensors[id-1];
    if(!probe) { controls(); render(); return; }
    if(level===1) {
      controls();
      render();
    } else if(probe.plane) {
      section=probe.plane;
      sensorMode=true;
      if(level===2 && view.value!=="front") { controls(); render(); }
      else changeScale(2);
    } else {
      changeScale(1);
    }
  }
  for(const button of document.querySelectorAll("[data-section]")) {
    button.addEventListener("click",()=>openSection(button.dataset.section));
  }
  for(const button of document.querySelectorAll("[data-zoom]")) {
    button.addEventListener("click",()=>changeScale(+button.dataset.zoom));
  }
  zoom.addEventListener("input",()=>changeScale(+zoom.value));
  // Zoom the orthographic camera about the pointer, without changing geometry.
  let magnification=1,cx=300,cy=262.5;
  function lens(factor,anchor){
    window.stopZoom?.();
    const old=magnification;
    magnification=Math.min(12,Math.max(1,old*factor));
    const w=600/magnification,h=525/magnification;
    if(anchor){
      cx+=(anchor.x-cx)*(1-old/magnification);
      cy+=(anchor.y-cy)*(1-old/magnification);
    }
    cx=Math.max(0,Math.min(600,cx));
    cy=Math.max(0,Math.min(525,cy));
    for(const surface of [svg,rod,byId("grid-plane")])surface.setAttribute("viewBox",[cx-w/2,cy-h/2,w,h].join(" "));
    byId("fit").textContent=Math.round(100*magnification)+"%";
    byId("zoom-out").disabled=magnification===1;
    byId("zoom-in").disabled=magnification===12;
    if(!grid.hasAttribute("hidden"))syncNavigation();
  }
  function resetLens(){cx=300;cy=262.5;magnification=1;lens(1)}
  byId("zoom-in").onclick=()=>lens(1.35);
  byId("zoom-out").onclick=()=>lens(1/1.35);
  byId("fit").onclick=resetLens;
  function setFlow(on){
    flowing=on;
    if(on)exploded=false;
    controls();render();
  }
  byId("flow").onclick=()=>setFlow(!flowing);
  window.Flow.scene=()=>{
    if(!flowing || exploded || !live || settle || document.querySelector(".zoom-copy"))return null;
    const {frame,range}=live,common={frame,range,surface:single?"#pin-rod":"#bundle-svg"};
    if(!single && !stage && level===0){
      const {runs,scale}=window.drawLoop;
      return runs && {...common,kind:"loop",runs,scale};
    }
    if(stage){
      const seen=window.Slices.stack.view,{wallOf,APOTHEM,SLICE}=window.Flow,k=seen.slice;
      const inSlice=z=>(z-k*SLICE)/SLICE;
      const whole=stage===4;
      return {...common,flat:true,kind:"stage"+stage+(whole?k:""),count:whole?520:1300,width:whole?1.4:1,soft:whole?.22:.02,
        span:whole ? [k*SLICE,(k+1)*SLICE] : [0,600],
        skip:p=>{const share=inSlice(p.z);return !(share>=0 && share<1.6) && wallOf(p.x,p.y)[0]<15.4},
        place(p,q,line){
          const [h,n]=wallOf(p.x,p.y),front=seen.facing(n),share=inSlice(p.z),here=share>=0 && share<1;
          // Liquid beside the wrapper shows through the side facing the reader.
          if(h>15.6 && front>.12){
            const skin=v=>{const m=APOTHEM-(v.x*n[0]+v.y*n[1]);return [v.x+m*n[0],v.y+m*n[1]]};
            const strength=Math.min(1,front*2),level=Math.floor(p.z/SLICE)===Math.floor(q.z/SLICE);
            if(seen.open && here && level)line(seen.open(...skin(q),inSlice(q.z)),seen.open(...skin(p),share),strength);
            else if(seen.column && !here && level)line(seen.column(...skin(q),q.z),seen.column(...skin(p),p.z),strength);
          }
          if(seen.open && here && !onWire(p,seen.wire) && !onWire(q,seen.wire))
            line(seen.open(q.x,q.y),seen.open(p.x,p.y),whole?1:Math.max(0,Math.min(1,share*4,(1-share)*4)));
        }};
    }
    const pin=single,full=!single && level===1,above=elevation>1.5 && !pin;
    return {...common,kind:pin?"pin":full?"fps":"plate",near:pin,reach:2.2,count:pin?170:full?600:800,width:pin?1.2:full?.7:1.5,halo:!above,soft:.04,
      span:full?[-600,700]:[0,600],
      place(p,q,line){
        if(above && !full && onWire(p,0))return;
        const b=assemblyFlow(p.x,p.y,p.z),a=b && assemblyFlow(q.x,q.y,q.z);
        if(a)line(a,b);
      }};
  };
  // Is the point under the spacer wire drawn beside its nearest pin?
  function onWire(p,angle){
    const [i,r]=window.Flow.nearest(p.x,p.y);
    if(r>5.2)return false;
    const [x,y]=NACIE.pins[i];
    return Math.hypot(p.x-x-4.175*cos(angle),p.y+y-4.175*sin(angle))<1;
  }
  byId("explode").onclick=()=>{
    exploded=!exploded;
    if(exploded)flowing=false;
    sensorMode=false;selected=null;inspectionView=null;
    resetLens();
    controls(); render();
  };
  byId("compact").onclick=()=>{
    cancelAnimationFrame(morphFrame);
    compact=!compact;
    resetLens();
    controls();
    const from=compactFraction, to=Number(compact);
    const duration=numbered && !matchMedia("(prefers-reduced-motion: reduce)").matches
      ? 720*Math.abs(to-from) : 0;
    const start=performance.now();
    function advance(now) {
      const t=duration ? clamp((now-start)/duration) : 1;
      compactFraction=t===1 ? to : mix(from,to,smooth(t));
      render();
      if(t<1) morphFrame=requestAnimationFrame(advance);
    }
    advance(start);
  };
  svg.parentElement.addEventListener("wheel",e=>{
    if(e.ctrlKey || e.metaKey || !e.deltaY)return;
    e.preventDefault();
    const surface=single?rod:svg;
    const anchor=new DOMPoint(e.clientX,e.clientY).matrixTransform(surface.getScreenCTM().inverse());
    lens(Math.exp(-Math.max(-300,Math.min(300,e.deltaY*(e.deltaMode?16:1)))*.002),anchor);
  },{passive:false});
  resetLens();
  window.addEventListener("load",()=>{
    if(/^#level[0-5]$/.test(location.hash)) changeScale(+location.hash.slice(-1));
  });
  sensorPicker.addEventListener("change",()=>inspect(+sensorPicker.value));
  info.addEventListener("click",()=>{
    annotated=!annotated;
    controls();
    render();
  });
  if (numbered) byId("close-guide").onclick=()=>{
    info.click();
    info.focus({preventScroll:true});
  };
  probeButton.addEventListener("click",()=>{
    if(single){pinSensors=!pinSensors; controls(); render(); return}
    if(stage){sideways=!sideways; controls(); render(); return}
    exploded=false;resetLens();
    sensorMode=!sensorMode;
    selected=null;
    controls();
    if(level===2 && sensorMode) {
      inspectionView={azimuth,elevation,view:view.value};
      setView("plan");
    } else {
      if(inspectionView && view.value==="plan") {
        ({azimuth,elevation}=inspectionView);
        view.value=inspectionView.view;
      }
      inspectionView=null;
      render();
    }
  });
  window.resetDrawing = () => {
    setGrid(false);
    flowing=!still.matches;
    annotated=false;
    pinSensors=false;
    sideways=false;picked=null;slice=11;
    sensorMode=false;
    section="B";
    selected=null;
    goal=null;
    while(settle)settle(false);
    place(2);
    if (numbered) {
      window.stopZoom();
      perspective=false;
      syncProjection();
      byId("pin-width").setAttribute("aria-pressed","false");
      byId("pin-width").title="Enlarge pin width tenfold";
      byId("pin-width").setAttribute("aria-label",byId("pin-width").title);
    }
    defaultCamera=numbered;
    setView(numbered ? "plan" : "iso");
  };
  controls();
  const map = document.getElementById("array");
  function locate(parent,id) {
    if (!parent) return;
    parent.querySelector(".locate")?.classList.remove("locate");
    if(id) parent.querySelector(`[data-pin="${id}"]`)?.classList.add("locate");
  }
  map?.addEventListener("pointerover",event=>locate(svg,event.target.dataset.pin));
  map?.addEventListener("pointerleave",()=>locate(svg));
  window.drawBundle = data => { result=data; tip.hidden=true; locate(map); render(); };
  view.addEventListener("change",()=>{defaultCamera=false;setView(view.value)});
  document.getElementById("home").addEventListener("click",numbered ? window.resetDrawing : ()=>{exploded=false;compact=false;controls();setView("iso")});

  // Upright orbit. Positive depth faces the viewer, so subtract horizontal
  // pointer motion from azimuth and add vertical motion to elevation.
  function orbit(dx,dy) {
    defaultCamera=false;
    azimuth=(azimuth-dx)%(2*PI);
    const limit = PI/2;
    elevation=Math.max(-limit,Math.min(limit,elevation+dy));
    view.value="rotate";
    if (!pendingFrame) pendingFrame=requestAnimationFrame(render);
  }
  byId("pin-width").onclick=event=>{
    const button=event.currentTarget;
    const magnify=button.getAttribute("aria-pressed")!=="true";
    button.setAttribute("aria-pressed",String(magnify));
    button.title=magnify?"Restore true width":"Enlarge pin width tenfold";
    button.setAttribute("aria-label",button.title);
    window.stopZoom();
    render();
  };
  for(const surface of [svg,rod]) {
  surface.addEventListener("keydown",event=>{
    if(stage && ["PageUp","PageDown"].includes(event.key)){
      event.preventDefault();setSlice(slice+(event.key==="PageUp"?1:-1));return;
    }
    if (numbered && event.target.matches('[role="button"]') && ["Enter"," "].includes(event.key)) {
      event.preventDefault();
      if (event.repeat) return;
      const id=event.target.closest("[data-pin]").dataset.pin;
      window.togglePin(id);
      svg.querySelector(`[data-pin="${id}"] [role="button"]`).focus({preventScroll:true});
      return;
    }
    if(event.code==="Numpad5"){event.preventDefault();changeProjection();return}
    if(event.key==="Home"){event.preventDefault();resetLens();return}
    if(event.code==="NumpadAdd" || event.code==="NumpadSubtract"){
      event.preventDefault(); lens(event.code==="NumpadAdd"?1.2:1/1.2);return;
    }
    const step={Numpad4:[-PI/12,0],Numpad6:[PI/12,0],Numpad8:[0,-PI/12],Numpad2:[0,PI/12]}[event.code] || {ArrowLeft:[-.12,0],ArrowRight:[.12,0],ArrowUp:[0,-.1],ArrowDown:[0,.1]}[event.key];
    if (!step) return;
    event.preventDefault();
    orbit(...step);
  });
  surface.addEventListener("pointerdown",e=>{
    if(drag || !e.isPrimary || (e.button!==1 && e.button!==0)) return;
    e.preventDefault();
    if(settle){while(settle)settle(true);window.stopZoom()}
    tip.hidden=true;
    locate(map);
    surface.focus({preventScroll:true});
    // Capture on the stable SVG root. A redraw replaces all its children.
    surface.setPointerCapture(e.pointerId);
    const item=e.target.closest("[data-channel],[data-cell],[data-slice],[data-open-slice],[data-i],[data-tc],[data-plane],[data-open-fps],[data-pin],[data-terminal]");
    const navigate=e.button===1 || e.altKey || e.pointerType==="touch";
    drag={
      mode:!navigate?"select":e.shiftKey?"pan":e.ctrlKey?"zoom":"orbit", id:e.pointerId, x:e.clientX, y:e.clientY, moved:false,
      action:e.button===0 && !e.altKey && item ? {...item.dataset} : null,
      threshold:e.pointerType==="touch" ? 7 : 4,
      speed:2*PI*.68/Math.max(320,surface.clientHeight)
    };
  });

  function movePointer(e) {
    if(!drag || e.pointerId!==drag.id) return;
    const dx=e.clientX-drag.x, dy=e.clientY-drag.y;
    if(!drag.moved) {
      if(Math.hypot(dx,dy)<drag.threshold) return;
      drag.moved=true;
      surface.classList.add("dragging");
    }
    if(drag.mode==="zoom"){
      lens(Math.exp((dx-dy)*.009));
    }else if(drag.mode==="pan"){
      panBy(dx,dy);
    }else if(drag.mode==="orbit" && (dx || dy)) orbit(dx*drag.speed,dy*drag.speed);
    drag.x=e.clientX;
    drag.y=e.clientY;
  }

  surface.addEventListener("pointermove",e=>{
    if(drag) return movePointer(e);
    if(stage && live){
      const item=e.target.closest("[data-channel],[data-cell],[data-slice]")?.dataset;
      if(!item || e.pointerType==="touch"){tip.hidden=true;return}
      tip.textContent=item.slice ? `Slice ${+item.slice+1} · ${item.slice*50}–${item.slice*50+50} mm` :
        item.channel ? `S${item.channel} · ${window.Engine.liquid(live.frame,+item.channel,slice).toFixed(1)} °C` :
        `Pin ${item.cell} · ${window.Engine.wall(live.frame,item.cell,slice).toFixed(1)} °C`;
      place(e);
      return;
    }
    if(single || level===0) return;
    const data=e.target.closest("[data-pin],[data-terminal]")?.dataset;
    const id=data?.pin || data?.terminal;
    locate(map,id);
    if(!id || e.pointerType==="touch") { tip.hidden=true; return; }
    const kw=result.powersKW[id-1];
    tip.textContent="Pin "+id+" · "+(kw ? kw.toFixed(3)+" kW":"Off");
    place(e);
  });
  function place(e){
    const box=surface.getBoundingClientRect();
    tip.hidden=false;
    tip.style.left=Math.min(box.width-tip.offsetWidth,e.clientX-box.left+12)+"px";
    tip.style.top=Math.max(0,e.clientY-box.top-34)+"px";
  }
  function stopDrag(e) {
    if(!drag || (e.pointerId!==undefined && e.pointerId!==drag.id)) return;
    const {id}=drag;
    drag=null;
    surface.classList.remove("dragging");
    if(surface.hasPointerCapture(id)) surface.releasePointerCapture(id);
    if(pendingFrame) render();
  }
  surface.addEventListener("pointerup",e=>{
    if(!drag || e.pointerId!==drag.id) return;
    movePointer(e);
    const action=drag.moved ? null : drag.action;
    stopDrag(e);
    if(!action) return;
    if(single)return;
    if(action.slice)setSlice(+action.slice);
    else if(action.openSlice)changeScale(4);
    else if(action.channel)pick({channel:+action.channel});
    else if(action.cell)pick({pin:+action.cell});
    else if(stage)return;
    else if(action.tc) inspect(+action.tc);
    else if(action.plane) openSection(action.plane);
    else if(action.openFps) changeScale(1);
    else if((!numbered || level===2) && (action.pin || action.terminal)) window.togglePin(action.pin || action.terminal);
  });
  surface.addEventListener("pointercancel",stopDrag);
  surface.addEventListener("lostpointercapture",stopDrag);
  window.addEventListener("blur",stopDrag);
  surface.addEventListener("pointerleave",()=>{tip.hidden=true;locate(map);});
  surface.addEventListener("auxclick",event=>event.preventDefault());
  }
})();
