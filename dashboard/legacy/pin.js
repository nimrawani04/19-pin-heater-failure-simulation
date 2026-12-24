(() => {
  const $=id=>document.getElementById(id);
  const {drive,temperature,initial,capacity,seconds}=SinglePin;
  const fields=["voltage","current","power"];
  let power;
  const format=n=>Number(n.toPrecision(7)).toString();
  function update(key,value) {
    let values;
    try { values=drive(key,value); }
    catch {
      $("pin-"+key).setAttribute("aria-invalid","true");
      return;
    }
    power=values.power;
    for(const name of fields){
      const field=$("pin-"+name);
      field.removeAttribute("aria-invalid");
      if(document.activeElement!==field || name!==key) field.value=format(values[name]);
    }
    const end=temperature(power);
    for(const name of ["A","B","C"]) $("pin-"+name).textContent=end.toFixed(2)+" °C";
    $("pin-equation").textContent=initial+" + "+format(power)+" × "+seconds+" / "+capacity+" = "+end.toFixed(2)+" °C";
    const span=Math.max(5,Math.ceil((end-initial)/5)*5);
    const y=t=>158-130*(t-initial)/span;
    let chart='<g font-family="Arial" font-size="13" fill="#49494e">';
    for(let i=0;i<=4;i++){
      const temp=initial+i*span/4, row=y(temp), x=64+102*i;
      chart+='<path d="M64 '+row+'H472" stroke="#dedee1"/><text x="55" y="'+(row+4)+'" text-anchor="end">'+format(temp)+'</text>'+
        '<text x="'+x+'" y="179" text-anchor="middle">'+i/4+'</text>';
    }
    $("pin-chart").innerHTML=chart+'<text x="32" y="15">°C</text><text x="486" y="179">s</text>'+
      '<path d="M64 158L472 '+y(end)+'" fill="none" stroke="#ee5724" stroke-width="2.5"/>'+
      '<circle cx="472" cy="'+y(end)+'" r="4" fill="#ee5724"/></g>';
    if(!$("pin-grid").hidden) show("pin",pinRows());
    window.refreshPin();
  }
  for(const key of fields){
    const field=$("pin-"+key);
    field.oninput=()=>update(key,field.valueAsNumber);
    field.onblur=()=>{if(field.hasAttribute("aria-invalid")) update("power",power)};
  }
  function download(name,data,type="text/csv"){
    const link=document.createElement("a");
    link.href=URL.createObjectURL(new Blob([data],{type}));
    link.download=name;
    link.click();
    setTimeout(()=>URL.revokeObjectURL(link.href),30000);
  }
  const csv=rows=>rows.map(row=>row.join(",")).join("\r\n")+"\r\n";
  function history(labels,watts){
    const rows=[["Time_s",...labels]];
    for(let i=0;i<=100;i++){
      const t=i/100;
      rows.push([t.toFixed(2),...watts.map(w=>temperature(w,t).toFixed(2))]);
    }
    return rows;
  }
  const pinRows=()=>history(["A_38mm_C","B_300mm_C","C_562mm_C"],[power,power,power]);
  const bundleRows=kw=>history(kw.map((_,i)=>"Pin_"+(i+1)+"_C"),kw.map(p=>p*1000));
  function show(key,rows){
    const grid=$(key+"-grid");
    const row=(cells,tag)=>"<tr>"+cells.map(v=>"<"+tag+">"+v+"</"+tag+">").join("")+"</tr>";
    grid.innerHTML="<table><thead>"+row(rows[0].map(v=>v.replace("Time_s","Time (s)").replace(/_C$/,"").replaceAll("_"," ")),"th")+
      "</thead><tbody>"+rows.slice(1).map(cells=>row(cells,"td")).join("")+"</tbody></table>";
  }
  function toggle(key,table){
    $(key+"-grid").hidden=!table;

    $(key==="pin"?"pin-chart":"chart-svg").style.display=table?"none":"block";
    $(key+"-switch").querySelectorAll("button").forEach((b,i)=>b.setAttribute("aria-pressed",String(i===Number(table))));
    if(key==="pin" && table)show(key,pinRows());
  }
  $("pin-switch").querySelectorAll("button").forEach((b,i)=>b.onclick=()=>toggle("pin",i===1));
  let previous;
  window.PinStudy={
    get enabled(){return power>0},
    reset(){toggle("pin",false);update("power",1600)},
    toggle,
    updateBundle(kw,index){
      const grid=$("bundle-grid");
      if(grid.hidden)return;
      if(previous!==kw){
        show("bundle",bundleRows(kw));
        previous=kw;
      }
      const row=grid.querySelector("tbody").rows[index];
      if(row.classList.contains("current"))return;
      grid.querySelector(".current")?.classList.remove("current");
      row.classList.add("current");
      grid.scrollTop=row.offsetTop-grid.clientHeight/2;
    },
    downloadBundle(kw){
      download("pin-temperatures.csv",csv(bundleRows(kw)));
    },
    save(kind){
      if(kind==="rod"){
        const copy=$("pin-rod").cloneNode(true);
        copy.setAttribute("width",600);
        copy.setAttribute("height",525);
        download("pin3.svg",new XMLSerializer().serializeToString(copy),"image/svg+xml");
      }else{
        download("pin3.csv",csv(pinRows()));
      }
    }
  };
  PinStudy.reset();
})();
