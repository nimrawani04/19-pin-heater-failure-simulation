// Coolant tracers carried by the speeds of the 54-channel model.
// Up: calculated flow over flow area. Sideways: the push of the wires and the flow along the wrapper.
// The path around each pin is drawn as ideal flow past a cylinder, scaled to the model's mean speed in the gap.
(function(){
  "use strict";
  const {sin,cos,PI,abs,hypot,atan2,min,max,random,floor}=Math;
  const R=3.275,APOTHEM=19.674,ROW=14.549,TOP=600,SLICE=50,N=12,RHO=10370;
  const PUSH=.065;          // CROSS in channels.py
  const PIPE=62.68;         // mm, loop pipe bore
  const SLOWER=4,FASTER=10; // bundle and loop playback
  const M=NACIE.model,area=M.area.reduce((a,b)=>a+b,0);
  const pins=NACIE.pins.map(([x,y])=>[x,-y]);
  const normals=Array.from({length:6},(_,i)=>[cos(PI/6+i*PI/3),sin(PI/6+i*PI/3)]);
  const triangles=NACIE.channels.map(c=>c.points.map(([x,y])=>[x,-y]));
  const wallOf=(x,y)=>{
    let best=normals[0],h=-1;
    for(const n of normals){const d=x*n[0]+y*n[1];if(d>h){h=d;best=n}}
    return [h,best];
  };
  // Clockwise edge speed at the 30 wall gaps, for unit upward speed.
  const edge=NACIE.gaps.filter(g=>wallOf(g.x,-g.y)[0]>16).map(g=>{
    const n=wallOf(g.x,-g.y)[1],way=g.nx*-n[1]-g.ny*n[0];
    return {a:atan2(-g.y,g.x),speed:g.flow.map(f=>f*Math.sign(way))};
  }).sort((p,q)=>p.a-q.a);
  function edgeSpeed(x,y,z){
    const a=atan2(y,x),k=min(N-1,max(0,floor(z/SLICE)));
    let j=edge.findIndex(e=>e.a>a);
    if(j<0)j=0;
    const q=edge[j],p=edge[(j+edge.length-1)%edge.length];
    const wrap=v=>(v+2*PI)%(2*PI),t=wrap(a-p.a)/wrap(q.a-p.a);
    return p.speed[k]*(1-t)+q.speed[k]*t;
  }
  function nearest(x,y){
    let best=0,d=1e9;
    for(let i=0;i<19;i++){const e=(x-pins[i][0])**2+(y-pins[i][1])**2;if(e<d){d=e;best=i}}
    return [best,Math.sqrt(d)];
  }
  // Sideways velocity over upward velocity at a point, mm, y down the page.
  function sideways(x,y,z){
    const way=(M.angle-360*(z-38)/(M.lead*1000)-90)*PI/180;
    let u=PUSH*cos(way),v=-PUSH*sin(way);
    const [h,n]=wallOf(x,y);
    if(h>ROW){
      const out=(u*n[0]+v*n[1])*max(0,1-(h-ROW)/(APOTHEM-ROW)),along=edgeSpeed(x,y,z);
      u=out*n[0]-along*n[1];v=out*n[1]+along*n[0];
    }
    const [i,r]=nearest(x,y),rx=(x-pins[i][0])/r,ry=(y-pins[i][1])/r,q=min(1,(R/r)**2),a=u*rx+v*ry;
    // Mean of the cylinder field across a gap: between two pins, easing to pin and wrapper.
    const mean=1+R/4.2-.54*min(1,max(0,h-ROW)/2.5);
    return [(u-q*(2*a*rx-u))/mean,(v-q*(2*a*ry-v))/mean];
  }
  // Keep a point in the liquid.
  function hold(p){
    const [i,r]=nearest(p.x,p.y);
    if(r<R+.12){const k=(R+.12)/max(r,.01);p.x=pins[i][0]+(p.x-pins[i][0])*k;p.y=pins[i][1]+(p.y-pins[i][1])*k}
    const [h,n]=wallOf(p.x,p.y),over=h-APOTHEM+.12;
    if(over>0){p.x-=over*n[0];p.y-=over*n[1]}
  }
  function inside([a,b,c],x,y){
    const s=(p,q)=>(q[0]-p[0])*(y-p[1])-(q[1]-p[1])*(x-p[0]);
    const i=s(a,b),j=s(b,c),k=s(c,a);
    return i>=-1e-6 && j>=-1e-6 && k>=-1e-6 || i<=1e-6 && j<=1e-6 && k<=1e-6;
  }
  function channelAt(x,y,old=0){
    if(inside(triangles[old],x,y))return old;
    const i=triangles.findIndex(t=>inside(t,x,y));
    return i<0?old:i;
  }
  function temperature(f,c,z){
    const s=min(N,max(0,z/SLICE)),k=floor(min(N-1,s)),t=s-k;
    const low=k?Engine.liquid(f,c+1,k-1):f.inlet;
    return low+(Engine.liquid(f,c+1,k)-low)*t;
  }
  const speed=f=>f.flow/(RHO*area)*1000;                    // mm/s in the bundle
  const pipeSpeed=f=>f.flow/(RHO*PI/4*PIPE*PIPE*1e-6)*1000; // mm/s in the pipes

  const canvas=document.getElementById("coolant"),pen=canvas.getContext("2d");
  const KNOT=.09,KNOTS=9;   // s between points of a trail, points kept
  let particles=[],kind="",last=0,shown=0;
  function born(p,scene,fresh){
    const [lo,hi]=scene.span;
    for(let tries=0;tries<60;tries++){
      if(scene.near){const a=random()*2*PI,r=R+.15+random()*scene.reach;p.x=pins[2][0]+r*cos(a);p.y=pins[2][1]+r*sin(a)}
      else{p.x=(random()*2-1)*22.7;p.y=(random()*2-1)*APOTHEM}
      if(wallOf(p.x,p.y)[0]<APOTHEM-.15 && nearest(p.x,p.y)[1]>R+.12)break;
    }
    p.z=fresh?lo+random()*(hi-lo):lo;
    p.channel=channelAt(p.x,p.y);
    p.pace=.92+random()*.16;
    p.age=0;p.trail=[];p.since=0;
  }
  function move(p,dt,v,scene){
    const [a,b]=sideways(p.x,p.y,p.z);
    p.since+=dt;
    if(p.since>=KNOT){p.since=min(KNOT,p.since-KNOT);p.trail.unshift({x:p.x,y:p.y,z:p.z});p.trail.length=min(p.trail.length,KNOTS)}
    p.x+=a*v*dt;p.y+=b*v*dt;p.z+=v*p.pace*dt;p.age+=dt;
    hold(p);
    p.channel=channelAt(p.x,p.y,p.channel);
    if(p.z>scene.span[1] || scene.near && hypot(p.x-pins[2][0],p.y-pins[2][1])>R+scene.reach+.4)born(p,scene,p.z<=scene.span[1]);
  }
  // Strokes are grouped by colour and strength, so a frame costs a few dozen draws.
  let groups;
  function streak(x1,y1,x2,y2,color,alpha,width){
    const key=color+"|"+Math.round(alpha*10)+"|"+width;
    let g=groups.get(key);
    if(!g)groups.set(key,g={color,alpha:Math.round(alpha*10)/10,width,path:new Path2D()});
    g.path.moveTo(x1,y1);g.path.lineTo(x2,y2);
  }
  function paint(halo){
    pen.lineCap="butt";
    for(const g of groups.values()){
      if(!g.alpha)continue;
      if(halo){pen.globalAlpha=g.alpha*.55;pen.strokeStyle="white";pen.lineWidth=g.width+1.3;pen.stroke(g.path)}
      pen.globalAlpha=g.alpha;pen.strokeStyle=g.color;pen.lineWidth=g.width;pen.stroke(g.path);
    }
    pen.globalAlpha=1;
  }
  const steps=24;
  const tint=(T,[lo,hi])=>Slices.tint(lo+(hi-lo)*Math.round(steps*(T-lo)/max(1,hi-lo))/steps,[lo,hi]);
  // On the coloured liquid the tracers are light, or dark where the liquid itself is pale.
  const mark=(T,[lo,hi])=>(T-lo)/max(1,hi-lo)<.36?"#19191c":"#ffffff";
  const ends=(t,edge)=>min(1,t/edge,(1-t)/edge);

  function draw(scene,dt){
    const box=canvas.parentElement.querySelector(scene.surface),W=canvas.clientWidth,H=canvas.clientHeight,ratio=min(2,devicePixelRatio||1);
    if(canvas.width!==Math.round(W*ratio) || canvas.height!==Math.round(H*ratio)){canvas.width=Math.round(W*ratio);canvas.height=Math.round(H*ratio)}
    const [vx,vy,vw,vh]=box.getAttribute("viewBox").split(/[ ,]+/).map(Number),k=min(W/vw,H/vh);
    pen.setTransform(1,0,0,1,0,0);pen.clearRect(0,0,canvas.width,canvas.height);
    pen.setTransform(k*ratio,0,0,k*ratio,((W-vw*k)/2-vx*k)*ratio,((H-vh*k)/2-vy*k)*ratio);
    groups=new Map();
    const {frame,range}=scene;
    if(scene.runs)loop(scene,dt);
    else{
      const v=speed(frame)/SLOWER;
      if(kind!==scene.kind || particles.length!==scene.count){
        kind=scene.kind;particles=Array.from({length:scene.count},()=>{const p={};born(p,scene,true);return p});
      }
      for(const p of particles){
        move(p,dt,v,scene);
        if(scene.skip?.(p))continue;
        const T=temperature(frame,p.channel,p.z),color=scene.flat?mark(T,range):tint(T,range);
        const life=min(1,p.age/.3)*max(0,ends((p.z-scene.span[0])/(scene.span[1]-scene.span[0]),scene.soft));
        // The tail thins out and its last piece shrinks steadily, so nothing jumps.
        let head=p;
        p.trail.forEach((knot,i)=>{
          let tail=knot;
          if(i===KNOTS-1){const t=1-p.since/KNOT;tail={x:head.x+(knot.x-head.x)*t,y:head.y+(knot.y-head.y)*t,z:head.z+(knot.z-head.z)*t}}
          const thin=1-(i+p.since/KNOT)/KNOTS;
          scene.place(head,tail,(a,b,strength=1)=>streak(a[0],a[1],b[0],b[1],color,life*thin*strength,scene.width));
          head=knot;
        });
      }
    }
    paint(scene.halo);
  }
  // Tracers in the pipes keep an even spacing with a little variation.
  let travelled=0;
  function loop(scene,dt){
    travelled+=pipeSpeed(scene.frame)*FASTER*dt*scene.scale;
    for(const [j,run] of scene.runs.entries()){
      const at=[0];
      for(let i=1;i<run.points.length;i++)at.push(at[i-1]+run.lengths[i-1]);
      const total=at.at(-1),spot=s=>{
        let i=1;
        while(i<at.length-1 && s>at[i])i++;
        const t=(s-at[i-1])/(at[i]-at[i-1]),a=run.points[i-1],b=run.points[i];
        return [a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t];
      };
      const gap=4.2,parts=6,color=mark(run.T,scene.range);
      for(let n=floor(-travelled/gap);n*gap+travelled<total+gap*3;n++){
        const q=abs(sin(n*12.9898+j*4.1)*43758.5453)%1,head=n*gap+travelled+q*4,piece=(5+6*q)/parts;
        const side=((q*7.3)%1-.5)*2.1;
        for(let i=0;i<parts;i++){
          const from=max(0,head-(i+1)*piece),to=min(total,head-i*piece);
          if(to<=from)continue;
          const [x1,y1]=spot(from),[x2,y2]=spot(to),d=hypot(x2-x1,y2-y1)||1,ox=-(y2-y1)/d*side,oy=(x2-x1)/d*side;
          streak(x1+ox,y1+oy,x2+ox,y2+oy,color,.8*(1-i/parts)*max(0,ends((from+to)/2/total,.03)),.5);
        }
      }
    }
  }
  function tick(now){
    requestAnimationFrame(tick);
    const dt=min(.05,(now-last)/1000);
    last=now;
    const scene=Flow.scene?.();
    // Out at once when the view moves, back in once it rests.
    shown=scene?min(1,shown+dt*3.5):0;
    canvas.style.opacity=shown;
    if(scene)draw(scene,dt);
  }
  window.Flow={scene:null,sideways,speed,pipeSpeed,nearest,wallOf,temperature,APOTHEM,R,TOP,SLICE,SLOWER,FASTER};
  requestAnimationFrame(tick);
})();
