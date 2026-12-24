// NACIE-UP primary circuit. Distances between pipe axes are in millimetres.
// The fittings and probe offsets are schematic, following Fig. 1.
(function () {
  "use strict";

  const height = 7700;
  const span = 2400;
  const heaterCentre = 615 + 600 / 2;
  const exchangerCentre = heaterCentre + 5500;
  const bore = 62.68;
  const ink = "#19191c";
  const gray = "#56565c";
  const orange = "#ff632e";
  const metal = "url(#loop-metal)";
  const round = x => Math.round(x * 100) / 100;
  const point = (x, y) => round(x) + " " + round(y);

  window.drawLoop = function ({ azimuth, elevation, activeCount, annotated, camera, perspective=false, exploded=false, state=null, flowing=false }) {
    // Project the two pipe axes directly. Signed width lets the riser move
    // through edge-on to the opposite side without reversing the drag.
    const yaw = azimuth;
    const pitch = elevation;
    const slope = Math.abs(Math.sin(pitch));
    const scale = 380 / height;
    const projectedHeight = 380*Math.cos(pitch);
    const dz = mm => projectedHeight * mm / height;
    const side = Math.cos(yaw)<0 ? -1 : 1;
    const width = side*Math.max(.001,span * scale * Math.abs(Math.cos(yaw)));
    const skew = span * scale * Math.sin(yaw) * Math.sin(pitch);
    const hot = 300 - width / 2;
    const cold = 300 + width / 2;
    const top = x => 269 - projectedHeight/2 + (x-300)*skew/width;
    const base = x => top(x) + projectedHeight;
    const fps = base(hot) - dz(heaterCentre);
    const hx = base(cold) - dz(exchangerCentre);
    const pipe = bore * scale;
    const parts = [`<defs>
      <linearGradient id="loop-metal">
        <stop stop-color="#bcbec3"/><stop offset=".18" stop-color="#fafafa"/>
        <stop offset=".36" stop-color="#fff"/><stop offset=".8" stop-color="#d8d9dd"/>
        <stop offset="1" stop-color="#95969c"/>
      </linearGradient>
    </defs><g font-family="Arial, sans-serif" font-size="15" fill="${ink}" stroke-linejoin="round" stroke-linecap="round">`];

    function path(d, stroke = ink, w = 1, fill = "none", dash = "none") {
      parts.push(`<path d="${d}" stroke="${stroke}" stroke-width="${w}" fill="${fill}" stroke-dasharray="${dash}"/>`);
    }
    function ellipse(x, y, rx, ry, fill, stroke = ink, w = 1) {
      parts.push(`<ellipse cx="${x}" cy="${y}" rx="${rx}" ry="${ry}" fill="${fill}" stroke="${stroke}" stroke-width="${w}"/>`);
    }
    function text(x, y, value, align="middle", size=15, weight=400, fill=ink) {
      parts.push(`<text x="${x}" y="${y}" text-anchor="${align}" font-size="${size}" font-weight="${weight}" fill="${fill}">${value}</text>`);
    }
    // All positions are world coordinates in drawing units, with z upward.
    // The same orthographic camera projects the shell, off-axis fittings and pipes.
    const H=height*scale, X=span*scale/2, Z=heaterCentre*scale, E=exchangerCentre*scale;
    const vessel=top(hot), meter=300+width*.09;
    const sin=Math.sin, cos=Math.cos;
    function project([x,y,z]){
      const d=x*sin(yaw)+y*cos(yaw);
      const depth=d*cos(pitch)+(z-H/2)*sin(pitch);
      const k=perspective?1/(1-depth/1050):1;
      return [300+k*(x*cos(yaw)-y*sin(yaw)),269+k*((H/2-z)*cos(pitch)+d*sin(pitch)),depth,k];
    }
    function P(v){return point(...project(v))}
    function group(x,y,a){parts.push(`<g transform="translate(${point(x,y)}) rotate(${a})">`)}
    function end(){parts.push("</g>")}
    // Move whole components in world coordinates. Keep their pipe seats
    // visible and project the guides through the same rotating camera.
    const layers=[];
    let offset=[0,0,0];
    function separate(dx,dy,seats){
      offset=exploded?[dx,dy,0]:[0,0,0];
      if(!exploded)return;
      for(const [x,y,z] of seats){
        path("M"+P([x,y,z])+"L"+P([x+dx,y+dy,z]),"#818187",.95,"none","4 4");
        ellipse(...project([x,y,z]).slice(0,2),2,2,"white",gray,.8);
      }
    }
    function layer(location,draw){
      const start=parts.length;
      draw();
      const home=project(location);
      const dest=project(location.map((n,i)=>n+offset[i]));
      const content=parts.splice(start).join("");
      layers.push([dest[2],exploded?`<g transform="translate(${point(dest[0]-home[0],dest[1]-home[1])})">${content}</g>`:content]);
    }
    function tube(A,B,r,fill=metal,bolts=false){
      let a=project(A),b=project(B);
      if(a[2]<b[2])[a,b]=[b,a];
      r*=(a[3]+b[3])/2;
      const dx=b[0]-a[0],dy=b[1]-a[1],h=Math.hypot(dx,dy);
      const q=(a[2]-b[2])/Math.hypot(h,a[2]-b[2]);
      const v=Math.max(.01,r*q);
      group(a[0],a[1],Math.atan2(-dx,dy)*180/Math.PI);
      path(`M${-r} 0V${h}a${r} ${v} 0 0 0 ${2*r} 0V0Z`,ink,1,fill);
      if(bolts)path(`M${-r} ${h*.55}a${r} ${v} 0 0 0 ${2*r} 0`,gray,.75);
      ellipse(0,0,r,v,"#f4f4f5");
      if(bolts){
        ellipse(0,0,r*.61,v*.61,"#cccdd1",gray,.7);
        for(let i=0;i<10;i++){
          const a=i*Math.PI/5+yaw;
          ellipse(.81*r*cos(a),.81*v*sin(a),.84,.32+q*.5,ink,ink,.3);
        }
      }
      end();
    }
    function pipeRun(d){
      path(d,ink,pipe+2.5);path(d,"#b5b6bb",pipe+.4);path(d,"#fff",pipe*.54);
    }
    function vertical(x,z1,z2,r,fill=metal,bolts=false){
      layer([x,0,(z1+z2)/2],()=>tube([x,0,z1],[x,0,z2],r,fill,bolts));
    }
    function flange(x,z,r){vertical(x,z-2,z+2,r,metal,true)}
    // Terminate pipe runs at fittings so the pipe cannot cover a flange.
    function run(A,B){
      layer(A.map((v,i)=>(v+B[i])/2),()=>pipeRun("M"+P(A)+"L"+P(B)));
    }
    const m=X*.18;
    for(const [x,a,b] of [[-X,Z+26,Z+40],[-X,Z+62,H-1],
        [X,120,E-57],[X,10,98]])run([x,0,a],[x,0,b]);
    run([-X+8,0,0],[m-20,0,0]);
    for(const z of [0,H]){
      const endZ=z?E+57:10;
      const startX=z?-X+10:m+20;
      layer([(startX+X)/2,0,z],()=>pipeRun("M"+P([startX,0,z])+"L"+P([X-10,0,z])+"Q"+P([X,0,z])+" "+P([X,0,endZ])));
    }
    // Expansion tank and argon line, offset toward the back of the loop.
    separate(-80,-25,[[-X,0,H]]);
    vertical(-X,H-1,H+8,12,"#adb0b6");
    vertical(-X,H+8,H+31,15);
    flange(-X,H+32,18);
    vertical(-X,H+34,H+41,7);
    layer([-X,0,H+46],()=>pipeRun("M"+P([-X,0,H+41])+"L"+P([-X,0,H+48])+"L"+P([-X+34,-22,H+48])));
    offset=[0,0,0];
    layer([-X,0,H-70],()=>{
      path("M"+P([-X,0,H])+"L"+P([-X,0,H-139]),gray,1,"none","3 3");
      for(let i=-1;i<=1;i++)ellipse(...project([-X+i*3,0,H-139]).slice(0,2),1.35,1.35,"white",gray,.8);
    });
    // Heat exchanger. Each branch projects along its own transverse axis.
    separate(86,22,[[X,0,E-57],[X,0,E+57]]);
    vertical(X,E-44,E+44,19);
    for(const sign of [-1,1]){
      vertical(X,E+sign*46,E+sign*54,13);
      flange(X,E+sign*44,23);
      flange(X,E+sign*55,8);
      const z=E+sign*29;
      const branch=t=>[X+t*.8,t*.6,z];
      layer(branch(27),()=>{
        tube(branch(16),branch(36),4);
        tube(branch(35),branch(39),7,metal,true);
      });
      flange(X,E+sign*18,20);
    }
    // Exchanger cutaway on the outward-facing cylindrical surface.
    if(exploded){
      separate(29,-28,[]);
      for(const sign of [-1,1]){
        path("M"+P([X+86,22,E+sign*18])+"L"+P([X+29,-9,E+sign*14]),gray,.8,"none","4 4");
      }
    }
    if(exploded || cos(yaw)>.5)layer([X,20,E],()=>{
      for(let j=-2;j<=2;j++){
        const x=j*4,y=Math.sqrt(19*19-x*x);
        tube([X+x,y,E-14],[X+x,y,E+14],1.85);
      }
    });
    for(const [x,z] of [[X,109],[-X,Z+51]]){
      separate(x>0?54:-49,-18,[[x,0,z-11],[x,0,z+11]]);
      for(const t of [-11,11])flange(x,z+t,8);
      layer([x,0,z],()=>{
        const [u,v]=project([x,0,z]);
        ellipse(u,v,8,8,metal);
        tube([x,0,z],[x,14,z],3);
        tube([x,14,z],[x,16,z],7,metal,true);
      });
    }
    separate(0,64,[[m-19,0,0],[m+19,0,0]]);
    layer([m,0,0],()=>{
      tube([m-19,0,0],[m+19,0,0],6);
      tube([m-7,0,0],[m+7,0,0],6.5,"#707178");
      for(const x of [m-19,m+19])tube([x-2,0,0],[x+2,0,0],8,metal,true);
    });
    offset=[0,0,0];
    layer([-X*.7,0,0],()=>tube([-X*.7-2,0,0],[-X*.7+2,0,0],8,metal,true));
    separate(-86,15,[[-X,0,0],[-X,0,Z+26]]);
    const centre=project([-X+offset[0],offset[1],(Z+24-28)/2]);
    const size=((Z+52)*cos(pitch)+22*slope)*centre[3];
    if(camera){camera.x=hot;camera.y=centre[1];camera.height=size}
    layer([-X,0,Z],()=>{
      parts.push(`<g opacity="${camera?.shell??1}">`);
      const body=(a,b,r,fill,bolts)=>tube([-X,0,a],[-X,0,b],r,fill,bolts);
      const segments=[[-24,-22,10,metal,true],[-22,0,5],[0,4,11,metal,true],[4,Z-15,8],
        [Z-15,Z+15,8,activeCount?orange:"#aaaab0"],[Z+15,Z+22,8],[Z+22,Z+26,12,metal,true]];
      if(pitch<0)segments.reverse();
      for(const segment of segments)body(...segment);
      for(let i=0;i<18;i++){
        const a=yaw+i*Math.PI/9;
        if(sin(a)<.05)continue;
        const [u,v]=project([-X+8*cos(i*Math.PI/9),8*sin(i*Math.PI/9),Z]);
        path("M"+point(u,v-14*cos(pitch))+"v"+28*cos(pitch),ink,.6);
      }
      end();
    });
    parts.push(...layers.sort((a,b)=>a[0]-b[0]).map(item=>item[1]));
    // Metal in the pipes: colour is temperature, speed follows the calculated flow.
    if(state){
      const seconds=.7*2.56/Math.max(.05,state.flow),delay=-(performance.now()/1000)%seconds;
      window.drawLoop.scale=scale;
      const runs=window.drawLoop.runs=[];
      const metalRun=(T,...points)=>{
        const d="M"+points.map(P).join("L");
        path(d,window.Slices.tint(T,state.range),pipe+.6);
        // Lengths stay in world units, so the speed looks right from every side.
        runs.push({T,points:points.map(p=>project(p)),lengths:points.slice(1).map((p,i)=>Math.hypot(...p.map((v,j)=>v-points[i][j])))});
        if(flowing)return;
        parts.push(`<path class="metal-flow" d="${d}" stroke="${ink}" stroke-width="1.1" fill="none" stroke-dasharray="4 8" style="animation-duration:${seconds.toFixed(3)}s;animation-delay:${delay.toFixed(3)}s"/>`);
      };
      metalRun(state.hot,[-X,0,Z+64],[-X,0,H-2]);
      metalRun(state.top,[-X+13,0,H],[X-6,0,H],[X-1,0,H-2],[X,0,H-6],[X,0,E+59]);
      metalRun(state.h2,[X,0,E-59],[X,0,122]);
      metalRun(state.cold,[X,0,97],[X,0,7],[X-2,0,2],[X-7,0,0],[m+23,0,0]);
      metalRun(state.feed,[m-23,0,0],[-X*.7+4,0,0]);
    }
    parts.push(`<g data-open-fps="true" cursor="pointer"><title>Open the full fuel pin simulator</title>
      <rect x="${centre[0]-15}" y="${centre[1]-size/2}" width="30" height="${size}" fill="transparent"/></g>`);
    if(exploded)annotated=false;
    if(annotated){
      for(const [x,v] of [[hot+side*15,-1],[cold-side*15,1]]){
        const y=269+v*34;
        path(`M${point(x,y-v*13)}v${v*23}`,ink,1.3);
        path(`M${point(x,y+v*14)}l-3.5 ${-v*8}h7Z`,ink,.5,ink);
      }
    }
    if (!annotated) {
      end();
      return parts.join("");
    }
    // Dimension lines refer to the axes, independent of the apparent width
    // of a shell or the amount of foreshortening at the current view angle.
    function dimension(x, y1, y2, label) {
      const mid = (y1+y2)/2;
      path(`M${point(x,y1)}V${mid-29}M${point(x,mid+29)}V${y2}`,gray,.9);
      path(`M${point(x,y1)}l-2.5 7h5ZM${point(x,y2)}l-2.5 -7h5Z`,gray,.5,gray);
      group(x,mid,-90);
      text(0,5,label,"middle",14,500,gray);
      end();
    }
    parts.push('<g class="loop-dimensions">');
    for (const y of [top(hot),base(hot)]) path(`M23 ${y}H59`,gray,.8);
    if(projectedHeight>85)dimension(36,top(hot),base(hot),"≈ 7.7 m");
    const high = base(300)-dz(exchangerCentre);
    const low = base(300)-dz(heaterCentre);
    if(Math.abs(width)>82 && projectedHeight>120) {
      path(`M${point(cold-24*side,hx-24*side*skew/width)}L${point(300,high)}h-6M${point(hot+12*side,fps+12*side*skew/width)}L${point(300,low)}h6`,gray,.9,"none","3 3");
      dimension(300,high,low,"5.5 m");
    }
    // Keep dimension text upright when viewing the back of the loop.
    if(Math.abs(width)>76) {
      for (const x of [hot,cold]) path(`M${point(x,base(x)+36)}V${base(x)+47}`,gray,.85);
      group(300,base(300)+41,Math.atan(skew/width)*180/Math.PI);
      const half = Math.hypot(width,skew)/2;
      path(`M${-half} 0H-25M25 0H${half}`,gray,.9);
      path(`M${-half} 0l7 -2.5v5ZM${half} 0l-7 -2.5v5Z`,gray,.5,gray);
      text(0,5,"2.4 m","middle",14,500,gray);
      end();
    }

    end();
    // Additional thermometers from the facility description carry a dagger.
    const shortNames={"Expansion vessel":"Vessel","Fuel pin simulator":"FPS",
      "Heat exchanger":"Exchanger","Thermal flow meter":"Flow meter"};
    let left = side===1;
    function leader(name,x,y,row,description="",extra=false) {
      const labelX = left ? 193 : 411;
      const side = left ? -1 : 1;
      const edge = labelX-side*8;
      if (description) parts.push(`<g data-probe="${name}"><title>${name} · ${description}</title>`);
      const d = `M${point(x,y)}L${point(edge-side*11,row)}H${edge}`;
      path(d,"#fff",2.6);
      path(d,gray,.9);
      ellipse(x,y,description ? 3.3 : 2.4,description ? 3.3 : 2.4,description ? "#fff" : ink,description ? ink : "white",1);
      if (description) ellipse(x,y,1.5,1.5,ink,ink,.1);
      const reading=state?.readings[name];
      const label=reading!=null ? `${name} · ${Math.round(reading)} °C` : shortNames[name] ?
        `<tspan class="long-name">${name}</tspan><tspan class="short-name" display="none">${shortNames[name]}</tspan>` : name;
      text(labelX,row+5,label+(extra ? '<tspan class="long-name">†</tspan>' : ""),left ? "end":"start",description?14:15,description?400:600);
      if (description) end();
    }
    leader("Argon inlet",...project([-X+20,-13,H+48]).slice(0,2),15);
    leader("Expansion vessel",hot-9*side,vessel-22*cos(pitch),41);
    leader("TP310",hot-8*side,vessel-9*cos(pitch),75,"Expansion vessel",true);
    leader("TP104",hot,vessel+31*cos(pitch),119,"Upper riser");
    leader("Riser",hot,vessel+dz(1900),171);
    leader("TP103",hot,vessel+dz(3900),267,"Riser",true);
    leader("TP102",hot,fps-33*cos(pitch),370,"FPS outlet");
    leader("Fuel pin simulator",hot-5*side,fps,413);
    parts.push('<g class="loop-notes">');
    text(left ? 193 : 411,437,`${activeCount} / 19 active`,left ? "end" : "start",14,400,gray);
    end();
    leader("TP101",hot+width*.27,base(hot+width*.27),485,"FPS inlet");
    left = !left;
    leader("TP105",cold-width*.15,top(cold-width*.15),44,"Upper horizontal run");
    leader("Heat exchanger",cold+14*side,hx,143);
    leader("Downcomer",cold,top(cold)+dz(3900),260);
    leader("TP106",cold,base(cold)-89*cos(pitch),368,"Downstream of the heat exchanger and return valve");
    leader("TP107",cold,base(cold)-53*cos(pitch),408,"Lower return leg",true);
    leader("Thermal flow meter",meter,base(meter),473);
    parts.push('<g class="loop-notes">');
    text(left ? 193 : 411,511,"† Additional loop probes",left ? "end" : "start",13,400,gray);
    end();
    end();
    return parts.join("");
  };
})();
