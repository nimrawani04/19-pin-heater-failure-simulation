// The model's own geometry: 12 slices, 54 channels, 19 pins and the layers of a pin.
// x goes right, y down the page and z up, in mm, as in geometry.js.
(function(){
  "use strict";
  const {sin,cos,PI,abs,hypot,atan2,min,max}=Math;
  const ink="#19191c",N=12,R=3.275,APOTHEM=19.674,CORNER=APOTHEM/cos(PI/6);
  // Temperature runs through the grays and oranges of the other drawings.
  const stops=["#f3f3f4","#ffebe2","#ff9d52","#ff632e","#d64616","#822808"].map(c=>[1,3,5].map(i=>parseInt(c.slice(i,i+2),16)));
  const mix=(a,b,t)=>a+(b-a)*t;
  const clamp=t=>min(1,max(0,t));
  function tint(T,[lo,hi]){
    const u=clamp((T-lo)/max(1,hi-lo))*(stops.length-1),i=min(stops.length-2,Math.floor(u));
    return "rgb("+stops[i].map((a,k)=>Math.round(mix(a,stops[i+1][k],u-i)))+")";
  }
  // One colour easing into another, both as #rrggbb or rgb().
  const rgb=c=>c[0]==="#" ? [1,3,5].map(i=>parseInt(c.slice(i,i+2),16)) : c.match(/\d+/g).map(Number);
  function blend(a,b,t){
    if(t<=0)return a;
    if(t>=1)return b;
    const x=rgb(a),y=rgb(b);
    return "rgb("+x.map((v,i)=>Math.round(mix(v,y[i],t)))+")";
  }
  const pins=NACIE.pins.map(([x,y])=>[x,-y]);
  const near=(a,b)=>hypot(a[0]-b[0],a[1]-b[1])<1e-6;
  // Liquid outline: the triangle or wedge with the pins cut out as arcs.
  const channels=NACIE.channels.map((c,index)=>{
    const P=c.points.map(([x,y])=>[x,-y]),outline=[];
    P.forEach((p,i)=>{
      if(!pins.some(q=>near(p,q))){outline.push(p);return}
      const a=P[(i+2)%3],b=P[(i+1)%3];
      const from=atan2(a[1]-p[1],a[0]-p[0]);
      let sweep=atan2(b[1]-p[1],b[0]-p[0])-from;
      sweep-=2*PI*Math.round(sweep/(2*PI));
      for(let k=0;k<=6;k++)outline.push([p[0]+R*cos(from+sweep*k/6),p[1]+R*sin(from+sweep*k/6)]);
    });
    const centre=[0,1].map(d=>P.reduce((s,p)=>s+p[d],0)/3);
    const wall=P.filter(p=>!pins.some(q=>near(p,q)));
    return {id:index+1,outline,centre,wall:wall.length===2?wall:null,pins:c.pins};
  });
  const gaps=NACIE.gaps.map(g=>({x:g.x,y:-g.y,nx:g.nx,ny:-g.ny,flow:g.flow}));
  const wireAngle=k=>-(NACIE.model.angle-360*((k+.5)*50-38)/(NACIE.model.lead*1000))*PI/180;
  const n1=v=>Math.round(v*100)/100;
  const text=(x,y,value,anchor="middle",size=15,extra="")=>
    `<text x="${n1(x)}" y="${n1(y)}" font-size="${size}" text-anchor="${anchor}" fill="${ink}" ${extra}>${value}</text>`;

  function camera({azimuth,elevation,perspective}){
    const s=sin(elevation),c=cos(elevation),focal=perspective?2600:Infinity;
    // Centre of the drawing, world point in mm, px per mm, vertical px per mm.
    return (cx,cy,scale,rise)=>(x,y,z)=>{
      const u=(x*cos(azimuth)-y*sin(azimuth))*scale,d=(x*sin(azimuth)+y*cos(azimuth))*scale,h=z*rise;
      const k=1/(1-(d*c+h*s)/focal);
      return [cx+u*k,cy+(d*s-h*c)*k,d];
    };
  }
  const path=points=>"M"+points.map(p=>n1(p[0])+" "+n1(p[1])).join("L")+"Z";
  const shape=(points,fill,width=.7,extra="")=>`<path d="${path(points)}" fill="${fill}" stroke="${ink}" stroke-width="${width}" ${extra}/>`;
  const circle=(P,x,y,z,r)=>Array.from({length:22},(_,i)=>P(x+r*cos(i*PI/11),y+r*sin(i*PI/11),z));

  // One slice as a solid. detail draws the channels, apart moves them away from the centre.
  // dress: how far each part has taken on the look of the assembly, spreading from the centre.
  // reveal: how far each part has appeared, by its place.
  function slab(P,o,k,height,{detail,apart=0,interactive=false,label=0,width=.7,dress=0,reveal=null}){
    const worn=(x,y)=>dress && (t=>t*t*(3-2*t))(clamp(dress*1.9-hypot(x,y)/CORNER*.9));
    const there=(x,y)=>reveal ? n1(reveal(x,y)) : 1;
    const veil=a=>a<1 ? ` opacity="${a}"` : "";
    const {frame,range,azimuth,elevation,picked}=o,s=sin(elevation),up=s>=0,out=[];
    const face=up?height:0;
    const spread=1+apart*.55;
    const T=(c,n)=>Engine.liquid(frame,c,n);
    const order=channels.map(c=>({c,d:(c.centre[0]*sin(azimuth)+c.centre[1]*cos(azimuth))})).sort((a,b)=>(a.d-b.d));
    const facing=(a,b)=>{
      // Outward normal of an edge walked with the inside on one side.
      const mx=(a[0]+b[0])/2,my=(a[1]+b[1])/2;
      return mx*sin(azimuth)+my*cos(azimuth)>1e-6;
    };
    const sides=c=>{
      const move=[c.centre[0]*(spread-1),c.centre[1]*(spread-1)],pts=c.outline;
      let html="";
      pts.forEach((a,i)=>{
        const b=pts[(i+1)%pts.length];
        const nx=b[1]-a[1],ny=a[0]-b[0],sign=nx*((a[0]+b[0])/2-c.centre[0])+ny*((a[1]+b[1])/2-c.centre[1])>0?1:-1;
        if(sign*(nx*sin(azimuth)+ny*cos(azimuth))<=0)return;
        const q=[[a,0],[b,0],[b,height],[a,height]].map(([p,z])=>P(p[0]+move[0],p[1]+move[1],z));
        html+=`<path d="${path(q)}" fill="${tint(T(c.id,k),range)}" stroke="${tint(T(c.id,k),range)}" stroke-width=".8"/>`;
      });
      return html;
    };
    if(apart>.01){
      const items=order.map(({c})=>({d:(c.centre[0]*sin(azimuth)+c.centre[1]*cos(azimuth))*spread,html:()=>sides(c)+top(c)}));
      pins.forEach((p,i)=>items.push({d:(p[0]*sin(azimuth)+p[1]*cos(azimuth))*spread,html:()=>rod(i,p[0]*spread,p[1]*spread,apart*height*.7)}));
      items.sort((a,b)=>a.d-b.d).forEach(i=>out.push(i.html()));
      return out.join("");
    }
    for(const c of channels)if(c.wall && facing(...c.wall)){
      const [a,b]=c.wall,seen=there(...c.centre);
      if(seen)out.push(shape([P(...a,0),P(...b,0),P(...b,height),P(...a,height)],blend(tint(T(c.id,k),range),"#dedfe2",dress),width,veil(seen)));
    }
    if(!detail){
      const mean=channels.reduce((t,c)=>t+T(c.id,k)*NACIE.model.share[c.id-1],0);
      out.push(shape(Array.from({length:6},(_,i)=>P(CORNER*cos(i*PI/3),CORNER*sin(i*PI/3),face)),tint(mean,range),width));
      return out.join("");
    }
    if(dress){
      // The wrapper closes round the bundle.
      const hex=r=>Array.from({length:6},(_,i)=>P(r*cos(i*PI/3),r*sin(i*PI/3),face)),rim=worn(CORNER*.95,0);
      out.push(shape(hex(24.79),"#fff",1.6,`opacity="${n1(rim)}"`),shape(hex(23.55),"#47484e",1.3,`opacity="${n1(rim)}"`));
    }
    for(const c of channels)out.push(top(c));
    pins.forEach((p,i)=>out.push(rod(i,...p,0)));
    return out.join("");

    function top(c){
      const dx=c.centre[0]*(spread-1),dy=c.centre[1]*(spread-1);
      const on=interactive && picked?.channel===c.id;
      const d=worn(...c.centre),seen=there(...c.centre);
      if(!seen)return "";
      return shape(c.outline.map(p=>P(p[0]+dx,p[1]+dy,face)),blend(tint(T(c.id,k),range),"#47484e",d),on?2.6:width,
        (interactive?`data-channel="${c.id}"`:"")+(d?` stroke-opacity="${n1(1-d)}"`:"")+veil(seen));
    }
    function rod(i,x,y,lift){
      const id=i+1,wall=Engine.wall(frame,id,k),off=o.off.includes(id);
      const on=interactive && picked?.pin===id;
      const d=worn(x,y),seen=there(x,y);
      if(!seen)return "";
      if(d)return dressed(id,x,y,d,wall,off);
      let html=interactive?`<g data-cell="${id}">`:seen<1?`<g opacity="${seen}">`:"";
      if(lift && abs(s)<.999){
        const a=circle(P,x,y,face+(up?lift:-lift),R);
        const left=a.reduce((m,p)=>p[0]<m[0]?p:m),right=a.reduce((m,p)=>p[0]>m[0]?p:m);
        const low=P(x,y,up?0:height),high=P(x,y,face+(up?lift:-lift)),drop=low[1]-high[1];
        html+=shape([left,right,[right[0],right[1]+drop],[left[0],left[1]+drop]],"url(#stage-steel)",width);
      }
      html+=shape(circle(P,x,y,face+(up?lift:-lift),R),tint(wall,range),on?2.6:width*1.4,off?'stroke-dasharray="3 2"':"");
      if(label && abs(s)>.6){
        const [tx,ty]=P(x,y,face+(up?lift:-lift));
        html+=text(tx,ty+6,id,"middle",17,'stroke="white" stroke-width="3" paint-order="stroke" pointer-events="none" opacity="'+n1(label)+'"');
      }
      if(label){
        const w=wireAngle(k);
        html+=shape(circle(P,x+(R+.9)*cos(w),y+(R+.9)*sin(w),face,.875),"#cacbd0",.8,'pointer-events="none" opacity="'+n1(label)+'"');
      }
      return html+(interactive || seen<1?"</g>":"");
    }
    // A pin on its way from its temperature to the cap, wire and number of the assembly.
    function dressed(id,x,y,d,wall,off){
      const on=o.powered(id),warm=tint(wall,range),late=clamp(d*1.7-.7),[tx,ty]=P(x,y,face);
      let html=shape(circle(P,x,y,face,R),blend(warm,on?"#ff8f62":"#fafafa",d),mix(width*1.4,1.56,d),off?'stroke-dasharray="3 2"':"");
      if(off)html+=shape(circle(P,x,y,face,R),"none",1.56,`stroke-opacity="${n1(d)}"`);
      html+=shape(circle(P,x,y,face,R*.865),blend(warm,on?"#ff6733":"#dfdfe2",d),1.1,`stroke-opacity="${n1(d)}"`)
        +shape(circle(P,x+R+.875,y,face,.875),"#d6d6d8",1.3,`opacity="${n1(d)}"`);
      const ink_=late*clamp((abs(s)-.55)/.3);
      if(ink_>0 && !o.quiet)html+=text(tx,ty+7.5,id,"middle",22.1,`opacity="${n1(ink_)}"`);
      else if(ink_>0 && !on){
        const e=1.515,line=(a,b)=>`M${P(x-e,y+a*e,face).slice(0,2).map(n1)}L${P(x+e,y+b*e,face).slice(0,2).map(n1)}`;
        html+=`<path d="${line(-1,1)}${line(1,-1)}" stroke="${ink}" stroke-width="1.95" fill="none" opacity="${n1(ink_)}"/>`;
      }
      return html;
    }
  }
  // The open slice laid round one point of the drawing, for the move between a pin and its channels.
  function sheet(o,[x,y],scale,thick,reveal){
    const view=camera(o)(x,y,scale,1);
    return `<g font-family="Arial, sans-serif" stroke-linejoin="round">${defs}${slab((a,b,h)=>view(a,b,h-thick),o,o.slice,thick,{detail:true,label:o.quiet?0:1,width:1,reveal})}</g>`;
  }

  function key([lo,hi]){
    const cells=stops.map((c,i)=>`<rect x="${74+i*17}" y="497" width="17" height="9" fill="rgb(${c})" stroke="${ink}" stroke-width=".6"/>`).join("");
    return text(68,506,Math.round(lo),"end",14)+cells+text(182,506,Math.round(hi)+" °C","start",14);
  }
  const defs=`<defs><linearGradient id="stage-steel"><stop stop-color="#c5c6ca"/><stop offset=".3" stop-color="#fff"/><stop offset="1" stop-color="#aaaaaf"/></linearGradient></defs>`;

  // open: the chosen slice leaves the stack. focus: it fills the plate.
  function stack(o){
    const {slice,focus=0,open=1,near=0,dress=0,plate=9.8,quiet=false,exploded,annotated,frame,range}=o,view=camera(o),s=sin(o.elevation),c=cos(o.elevation),out=[];
    const column=mix(1,0,clamp(focus*1.7));
    const scale=mix(exploded?2.3:2.9,plate,near),height=exploded?9:29,gap=exploded?33:5;
    const total=N*height+(N-1)*gap,rise=1;
    // Where the tracers of flow.js go: up the sides of the stack and across the open slice.
    const seen=stack.view={slice,wire:wireAngle(slice),column:null,open:null,facing:n=>(n[0]*sin(o.azimuth)+n[1]*cos(o.azimuth))*c};
    if(column>0){
      const cx=mix(300,166,open),cy=262;
      out.push(`<g opacity="${n1(column)}">`);
      const base=view(cx,cy,scale,rise);
      seen.column=(x,y,z)=>base(x,y,min(total,z/50*(height+gap))-total/2);
      const order=[...Array(N).keys()];
      if(s<0)order.reverse();
      for(const k of order){
        const P0=view(cx,cy,scale,rise),z=k*(height+gap)-total/2;
        const P=(x,y,h)=>P0(x,y,z+h);
        if(k===slice && open>.02){
          out.push(shape(Array.from({length:6},(_,i)=>P(CORNER*cos(i*PI/3),CORNER*sin(i*PI/3),height/2)),"none",.8,'stroke-dasharray="4 4" stroke-opacity=".6"'));
        }else out.push(`<g data-slice="${k}"><title>Slice ${k+1}</title>`,slab(P,o,k,height,{detail:exploded || k===(s<0?0:N-1),width:.55,dress}),"</g>");
      }
      if(annotated && c>.3 && column>.5){
        const P0=view(cx,cy,scale,rise);
        for(const k of [0,N-1]){
          const y=P0(0,0,k*(height+gap)-total/2+(k?height:0))[1];
          out.push(text(56,y+5,k?"600 mm":"0 mm","end",14));
        }
        if(!exploded){const base=cy+total/2*c+20*scale*abs(s)+12;
        out.push(`<path d="M${cx} ${base+22}v-20m-5 7 5-7 5 7" fill="none" stroke="${ink}" stroke-width="1.2"/>`,text(cx+12,base+20,"Flow","start",14))}
      }
      out.push("</g>");
    }
    if(open>.02){
      const from=view(mix(300,166,open),262,scale,rise)(0,0,slice*(height+gap)-total/2+height/2);
      const full=mix(exploded && focus===1?7.6:10.9,plate,focus*near);
      const size=mix(mix(scale,5.7,open),full,focus);
      const cx=mix(mix(from[0],438,open),300,focus),cy=mix(mix(from[1],262,open),263,focus);
      const thick=mix(mix(height,30,open),exploded?38:58,focus);
      const base=view(cx,cy,size,1),P=(x,y,h)=>base(x,y,h-thick/2);
      seen.open=(x,y,share)=>P(x,y,share===undefined ? (s>=0?thick:0) : share*thick);
      if(column>.3 && cx-size*CORNER>from[0]+60)out.push(`<path d="M${n1(from[0]+60)} ${n1(from[1])}L${n1(cx-size*CORNER)} ${n1(cy)}" stroke="#95959b" stroke-dasharray="5 5" fill="none"/>`);
      out.push(`<g ${focus?"":`data-open-slice="true"`}>`,slab(P,o,slice,thick,{detail:true,label:quiet?0:clamp((focus-.7)/.3),apart:exploded && focus===1?1:0,interactive:focus===1,width:mix(.6,1,focus)}),"</g>");
      if(o.sideways && focus===1 && !exploded)out.push(sideways(P,slice,thick,s));
      if(annotated && focus<.5)out.push(text(cx,cy+size*APOTHEM*max(.35,abs(s))+thick/2*c+34,`Slice ${slice+1} · ${slice*50}–${slice*50+50} mm`,"middle",15));
    }
    if(annotated && focus===1){
      out.push(text(300,26,`Slice ${slice+1} · ${slice*50}–${slice*50+50} mm`,"middle",16));
      if(!exploded && abs(s)>.9){
        const P=view(300,263,10.9,1);
        for(const id of [2,5,22,26,33]){
          const [x,y]=P(...channels[id-1].centre,29);
          out.push(text(x,y+4,"S"+id,"middle",13,'stroke="white" stroke-width="2.6" paint-order="stroke" pointer-events="none"'));
        }
      }
    }
    return `<g font-family="Arial, sans-serif" stroke-linejoin="round">${defs}${out.join("")}<g opacity="${n1(1-dress)}">${key(range)}</g></g>`;
  }
  // Wire-driven flow through every gap. Length follows the calculated speed.
  function sideways(P,k,thick,s){
    const z=s>=0?thick:0;
    return `<g class="metal" fill="none" pointer-events="none">`+gaps.map(g=>{
      const f=g.flow[k],L=clamp(abs(f)/.2)*3.2;
      if(L<.25)return "";
      const q=Math.sign(f),a=P(g.x-q*g.nx*L/2,g.y-q*g.ny*L/2,z),b=P(g.x+q*g.nx*L/2,g.y+q*g.ny*L/2,z);
      const dx=b[0]-a[0],dy=b[1]-a[1],h=max(1,hypot(dx,dy)),e=min(6,h*.5);
      const head=[-1,1].map(t=>`M${n1(b[0])} ${n1(b[1])}l${n1((-dx-t*dy*.7)/h*e)} ${n1((-dy+t*dx*.7)/h*e)}`).join("");
      const d=`M${n1(a[0])} ${n1(a[1])}L${n1(b[0])} ${n1(b[1])}${head}`;
      return `<path d="${d}" stroke="white" stroke-width="4"/><path d="${d}" stroke="${ink}" stroke-width="1.7"/>`;
    }).join("")+"</g>";
  }

  // Pin layers, centre to outside. Diameters from research/PIN_DATA.md.
  const layers=[["Copper",0,2.31,"#aeafb4"],["Boron nitride",2.31,3.35,"#f6f6f7"],["Inconel heater",3.35,3.53,"#ff6733"],
    ["Boron nitride",3.53,5.08,"#f6f6f7"],["Steel cladding",5.08,6.55,"url(#stage-steel)"]];
  function pinLayers(o){
    const view=camera({...o,elevation:max(-1.25,min(1.25,o.elevation))}),s=sin(max(-1.25,min(1.25,o.elevation))),out=[],scale=23,length=330;
    const P=view(o.annotated?235:300,263,scale,1),c=cos(max(-1.25,min(1.25,o.elevation)));
    // The outer layers stop lower, so every layer keeps a visible collar.
    const up=s>=0?1:-1;
    layers.map((l,i)=>({l,i,z:length/2-i*62})).reverse().forEach(({l:[name,,outer,fill],i,z})=>{
      const r=outer/2;
      const a=circle(P,0,0,up*z,r),head=P(0,0,up*z);
      const stop=i===4?-length/2:length/2-(i+1)*62;   // each layer ends where the next, wider one begins
      const e=circle(P,0,0,up*stop,r);
      const L=t=>t.reduce((m,p)=>p[0]<m[0]?p:m),G=t=>t.reduce((m,p)=>p[0]>m[0]?p:m);
      out.push(shape(e,fill,1.1),`<path d="${path([L(a),G(a),G(e),L(e)])}" fill="${fill}" stroke="none"/>`,
        `<path d="M${L(a).slice(0,2).map(n1)}L${L(e).slice(0,2).map(n1)}M${G(a).slice(0,2).map(n1)}L${G(e).slice(0,2).map(n1)}" stroke="${ink}" stroke-width="1.1"/>`,
        shape(a,fill==="url(#stage-steel)"?"#e9e9eb":fill,1.1));
      if(o.annotated){
        const y=80+i*82,x=G(a);
        out.push(`<path d="M${n1((head[0]+x[0])/2)} ${n1(head[1]+up*12*c)}L385 ${y}H398" stroke="#76767a" fill="none"/>`,
          text(406,y+1,name,"start",15),text(406,y+19,`Ø ${outer} mm`,"start",13));
      }
    });
    return `<g font-family="Arial, sans-serif" stroke-linejoin="round">${defs}${out.join("")}</g>`;
  }
  window.Slices={stack,sheet,pinLayers,tint,key,channels,stops};
})();
