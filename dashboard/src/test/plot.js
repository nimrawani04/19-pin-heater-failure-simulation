// One chart style for histories, studies and the sensor comparison.
(function(){
  "use strict";
  const ink="#19191c";
  const n2=v=>Math.round(v*100)/100;
  const line=(x1,y1,x2,y2,stroke,width=1,dash="none")=>`<line x1="${n2(x1)}" y1="${n2(y1)}" x2="${n2(x2)}" y2="${n2(y2)}" stroke="${stroke}" stroke-width="${width}" stroke-dasharray="${dash||"none"}"/>`;
  const text=(x,y,v,anchor="middle",extra="")=>`<text x="${n2(x)}" y="${n2(y)}" text-anchor="${anchor}" ${extra}>${v}</text>`;
  function ticks(lo,hi,count){
    const raw=Math.max(1e-9,hi-lo)/count,decade=10**Math.floor(Math.log10(raw));
    const step=decade*[1,2,2.5,5,10].find(v=>v*decade>=raw),out=[];
    for(let i=Math.ceil(lo/step-1e-9);i*step<=hi+1e-9;i++)out.push(Number((i*step).toPrecision(8)));
    return {out,step};
  }
  // series: {label,color,dash,points:[[x,y]],dots,line}
  function draw(svg,{series,x,y,xRange,equal,whole},size){
    const W=size?.[0]||svg.clientWidth,H=size?.[1]||svg.clientHeight;
    if(!W || !H)return null;
    const left=W<420?58:70,right=W-24,top=W<420 && series.length>2?52:30,bottom=H-46;
    const shown=series.map(s=>s.points.filter(p=>p[1]!=null && Number.isFinite(p[1]) && (!xRange || p[0]>=xRange[0] && p[0]<=xRange[1])));
    const all=shown.flat();
    if(!all.length){svg.innerHTML="";return null}
    let [x0,x1]=xRange||[Math.min(...all.map(p=>p[0])),Math.max(...all.map(p=>p[0]))];
    let lo=Infinity,hi=-Infinity;
    for(const p of all){lo=Math.min(lo,p[1]);hi=Math.max(hi,p[1])}
    if(equal){lo=x0=Math.min(lo,x0);hi=x1=Math.max(hi,x1)}
    const span=Math.max(hi-lo,.5),{step}=ticks(lo,lo+span,5);
    const min=Math.floor((lo-span*.04)/step)*step,max=Math.ceil((hi+span*.04)/step)*step;
    if(equal){x0=min;x1=max}else if(x1===x0)x1=x0+1;
    const X=v=>left+(right-left)*(v-x0)/(x1-x0),Y=v=>bottom-(bottom-top)*(v-min)/(max-min);
    const parts=[`<rect width="100%" height="100%" fill="white"/><g fill="${ink}" font-size="${W<420?12:14}" font-family="Arial, sans-serif">`];
    for(const v of ticks(min,max,Math.max(3,Math.min(6,(bottom-top)/36))).out)parts.push(line(left,Y(v),right,Y(v),"#dedfe2"),text(left-8,Y(v)+5,v,"end"));
    for(const v of ticks(x0,x1,W<420?4:6).out)if(!whole || Number.isInteger(v))parts.push(line(X(v),bottom,X(v),bottom+4,ink),text(X(v),bottom+19,v));
    parts.push(line(left,top,left,bottom,ink),line(left,bottom,right,bottom,ink),text((left+right)/2,bottom+39,x),
      text(-(top+bottom)/2,14,y,"middle",'transform="rotate(-90)"'));
    if(equal)parts.push(line(X(min),Y(min),X(max),Y(max),"#8a8b90",1,"3 4"));
    series.forEach((s,i)=>{
      const pts=shown[i].map(p=>[X(p[0]),Y(p[1]),p[2]]);
      if(s.line!==false)parts.push(`<polyline points="${pts.map(p=>n2(p[0])+","+n2(p[1])).join(" ")}" fill="none" stroke="${s.color}" stroke-width="2.2" stroke-dasharray="${s.dash||"none"}" stroke-linejoin="round"/>`);
      if(s.dots)for(const p of pts)parts.push(`<circle cx="${n2(p[0])}" cy="${n2(p[1])}" r="3.6" fill="${s.hollow?"white":s.color}" stroke="${s.hollow?s.color:"white"}" stroke-width="1.2">${p[2]?`<title>${p[2]}</title>`:""}</circle>`);
    });
    parts.push('<g class="cursor"></g></g>');
    svg.setAttribute("viewBox",`0 0 ${W} ${H}`);
    svg.innerHTML=parts.join("");
    return {
      value:clientX=>x0+(x1-x0)*Math.min(1,Math.max(0,(clientX-svg.getBoundingClientRect().left-left)/(right-left))),
      mark(v,values){
        const inside=v>=x0 && v<=x1;
        svg.querySelector(".cursor").innerHTML=!inside?"":line(X(v),top,X(v),bottom,"#6e6f76",1,"3 3")+
          values.map((y,i)=>y==null?"":`<circle cx="${n2(X(v))}" cy="${n2(Y(y))}" r="4.2" fill="${series[i].color}" stroke="white" stroke-width="1.2"/>`).join("");
      }
    };
  }
  const legend=(series,values)=>series.map((s,i)=>`<span><svg aria-hidden="true">${s.line===false
    ? `<circle cx="12" cy="6" r="3.6" fill="${s.hollow?"white":s.color}" stroke="${s.color}"/>` : line(0,6,24,6,s.color,2.4,s.dash)}</svg>${s.label}${values?.[i]!=null?` <b>${values[i]}</b>`:""}</span>`).join("");
  window.Plot={draw,legend};
})();
