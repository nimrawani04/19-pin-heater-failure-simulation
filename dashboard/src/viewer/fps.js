// Axial model coordinates, in mm relative to the start of heating.
// True proportions by default. The optional illustration shortens only the axis.
(function () {
  "use strict";
  const { dimensions, planes } = FPSGeometry;
  const scale = 61 / dimensions.pitch;
  function drawing(axialScale){
  const outlet = dimensions.heated + dimensions.discharge;
  const length = dimensions.total * axialScale;
  const depth = z => (outlet - z) * axialScale;
  const rodLength = depth(-dimensions.entrance);
  const turns = t => (planes.A - outlet + t*rodLength/axialScale)/dimensions.lead;

  // Draw the terminal stems first, behind the cutaway's hexagonal collar.
  function terminals({point,ordered, face, front, c, s, polygon, ellipse, line, xy}) {
    const shapes = [];
    const end = length;
    for (let i=0;i<6;i++) {
      if (!front(i)) shapes.push(polygon(face(i,166,length-102,length-36),"#96979c",1.6));
    }
    for (const pin of ordered) {
      if(point){
        const a=point(pin.u,rodLength-36,pin.depth), b=point(pin.u,end,pin.depth);
        const r=14*a.k,t=14*b.k;
        shapes.push(`<g data-terminal="${pin.id}">`,polygon([xy(a.x-r,a.y),xy(b.x-t,b.y),xy(b.x+t,b.y),xy(a.x+r,a.y)],"url(#steel)",1.8),ellipse(b.x,b.y,t,t*Math.abs(s),"#606167"),"</g>");
        continue;
      }
      const x = pin.x;
      const y = pin.y + (rodLength - 36) * c;
      const bottom = pin.y + end * c;
      const r = 14;
      const ry = r * Math.abs(s);
      const shaft = s < 0
        ? `M${xy(x-r,y)}a${r} ${ry} 0 0 1 ${2*r} 0V${bottom}H${x-r}Z`
        : `M${xy(x-r,y)}V${bottom}a${r} ${ry} 0 0 0 ${2*r} 0V${y}Z`;
      shapes.push(`<g data-terminal="${pin.id}">`);
      shapes.push(`<path d="${shaft}" fill="url(#steel)" stroke="#242429" stroke-width="1.8"/>`);
      shapes.push(line(xy(x-9,y)+" "+xy(x-9,bottom),"#929298",1));
      shapes.push(ellipse(x,bottom,r,ry,"#606167"));
      shapes.push("</g>");
    }
    // Each band follows the same six projected wrapper faces as the cutaway.
    for (let i=0;i<6;i++) {
      if (!front(i)) continue;
      const shade = ["#f3f3f4","#dbdbde","#a9aaaf"][i%3];
      shapes.push(polygon(face(i,174,rodLength-6,rodLength+74),shade,2));
      shapes.push(polygon(face(i,174,rodLength+54,rodLength+65),"#55565b",1.2));
      shapes.push(polygon(face(i,166,length-102,length-36),shade,2));
      shapes.push(polygon(face(i,166,length-90,length-82),"#55565b",1.2));
    }
    return shapes.join("");
  }

  function labels({projectPoint, selected, sensors, line, xy, ellipse}) {
    const shapes = [];
    const gray = "#48484d";
    const text = (x,y,label,anchor="middle") =>
      `<text x="${x}" y="${y}" font-size="15" text-anchor="${anchor}" fill="#19191c">${label}</text>`;
    const top = projectPoint(0,0).y;
    const bottom = projectPoint(0,length).y;
    if (bottom-top < 190) return "";
    const mid = (top + bottom)/2;
    shapes.push(line(xy(90,top)+" "+xy(90,mid-44),gray));
    shapes.push(line(xy(90,mid+44)+" "+xy(90,bottom),gray));
    for (const y of [top,bottom]) shapes.push(line(xy(82,y)+" "+xy(98,y),gray));
    shapes.push(`<g transform="translate(90 ${mid}) rotate(-90)">`,text(0,5,"2,000 mm"),"</g>");
    // Axial stations in millimetres measured from the heated inlet.
    const boundaries=[outlet,dimensions.heated,0,-dimensions.entrance,outlet-dimensions.total];
    for(let i=1;i<boundaries.length;i++){
      const y1=projectPoint(0,depth(boundaries[i-1])).y;
      const y2=projectPoint(0,depth(boundaries[i])).y;
      const color=i===2?"#dc501d":gray;
      shapes.push(line(xy(240,y1)+" "+xy(240,y2),color,i===2?2:1));
      for(const y of [y1,y2])shapes.push(line(xy(235,y)+" "+xy(245,y),gray));
      if(y2-y1>18)shapes.push(text(226,(y1+y2)/2+5,(boundaries[i-1]-boundaries[i])+" mm","end"));
    }
    const focused = sensors.find(tc=>tc.id===selected);
    for (const [plane,z] of Object.entries(planes)) {
      const {x,y}=projectPoint(0,depth(z));
      shapes.push(`<g data-plane="${plane}"><title>Inspect section ${plane}</title>`);
      shapes.push(`<rect x="425" y="${y-17}" width="155" height="34" fill="transparent"/>`);
      shapes.push(line(xy(x,y)+" "+xy(431,y),"white",3));
      shapes.push(line(xy(x,y)+" "+xy(431,y),gray));
      shapes.push(ellipse(445,y,12,12,focused?.plane===plane ? "#ff632e" : "white"));
      shapes.push(text(445,y+5,plane), text(468,y+5,z+" mm","start"),"</g>");
    }
    const tail = projectPoint(0,rodLength+(length-rodLength)*.55);
    shapes.push(line(xy(tail.x+18,tail.y)+" "+xy(378,tail.y),gray));
    shapes.push(text(388,tail.y+5,"Terminals*","start"));
    return shapes.join("");
  }

  return {scale, length, rodLength, depth, turns, labels, terminals};
  }
  // Interpolate the axial scale in object space. All probes, terminals and
  // turns use the same dimensions as the two stationary drawings.
  const compactScale = .615;
  window.FPSDrawing = {
    ...drawing(scale), compact:drawing(compactScale),
    intermediate: fraction => drawing(scale * (compactScale / scale) ** fraction)
  };
})();
