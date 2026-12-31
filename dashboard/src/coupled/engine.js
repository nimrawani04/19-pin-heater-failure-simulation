// The 54-channel model of nacie_python/channels.py, step for step. SI units, degrees Celsius.
(function(){
  "use strict";
  const N=12,PINS=19,CH=54,WALLS=PINS*N,DZ=.6/N,H=.05;
  const M=NACIE.model,CP=M.cp;
  const area=M.area.reduce((a,b)=>a+b,0);
  const mix=(lo,hi,w)=>lo+w*(hi-lo);
  const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));
  const taking=M.taking.map(l=>Float64Array.from(l));
  const cooling=Float64Array.from(M.cooling),heating=Float64Array.from(M.heating);

  function resistance(t){
    if(t<100)return .535+.01*(t-20)/80;
    if(t<200)return .545+.02*(t-100)/100;
    if(t<400)return .565+.00025*(t-200);
    if(t<500)return .615+.00017*(t-400);
    return .632+.00006*(Math.min(550,t)-500);
  }

  // options: off (pin numbers), fail (s), gas (bool), hold (bool), realistic (bool), limit (C or 0), end (s)
  function create(options){
    const s=NACIE.start,off=new Set(options.off);
    let y=Float64Array.from(s.y),wrapper=Float64Array.from(s.wrapper);
    let next=new Float64Array(y.length),nextWrapper=new Float64Array(wrapper.length);
    let {m,hot,top,h1,h2,cold,w1,w2}=s,inlet=0,outlet=0,V=0,amps=0,watts=0,heat=0,water=0;
    let before=null,residual=0,feed=0;
    const cells=new Float64Array(WALLS),R=new Float64Array(PINS),I=new Float64Array(PINS),q=new Float64Array(PINS);
    const cap=M.area.map(a=>10370*a*DZ*CP),wallCap=M.capacity/N;

    function circuit(t,w,eta){
      const failed=t>=options.fail;
      let sum=0,most=0;
      for(let p=0,j=0;p<PINS;p++){
        let r=0;
        for(let k=0;k<N;k++,j++)r+=cells[j]=resistance(y[j]);
        R[p]=r/N;
        I[p]=failed && off.has(p+1) ? 0 : 1/R[p];
        sum+=I[p];most=Math.max(most,I[p]);
      }
      V=0;
      if(sum)V=failed && !options.hold ? M.voltage : Math.min(Math.sqrt(30000/sum),100,2900/sum,152/most,Math.sqrt(12350/most));
      // Realistic response: V squared, so power per pin, grows by at most 10% of its old value per minute.
      if(!failed)before=V;
      else if(options.realistic)V=Math.min(V,before*Math.sqrt(1+.1*(t-options.fail)/60));
      if(options.limit && V){
        for(let p=0;p<PINS;p++)if(I[p])for(let k=0;k<N;k++){
          const j=p*N+k;
          let b=0;
          for(let n=0;n<12;n+=2)b+=cooling[12*p+n+1]*y[WALLS+CH*k+cooling[12*p+n]];
          const K=b+273.15;
          const g=(4.4+.6*w)*(3.284+.01617*K-2.305e-6*K*K)*Math.PI*.00655*DZ/M.diameter;
          const Q=g*(y[j]-b)+wallCap*(options.limit-5-y[j])/2;
          V=Math.min(V,R[p]*Math.sqrt(Math.max(0,N*Q/(eta*cells[j]))));
        }
      }
      amps=0;
      for(let p=0;p<PINS;p++){I[p]*=V;amps+=I[p]}
      watts=V*amps;
    }

    function step(t){
      const [on,offEnd]=M.ends;
      const w=clamp((m-offEnd[0])/(on[0]-offEnd[0]));
      const eta=mix(offEnd[2],on[2],w)/30;
      circuit(t,w,eta);
      const pre=mix(offEnd[3],on[3],w)*watts/30000,meter=mix(offEnd[4],on[4],w);
      const c=m*CP;
      inlet=cold+(pre+meter)/c;feed=cold+meter/c;
      heat=eta*watts;
      const flux=m/area*CP*DZ,conduct=M.conduction*DZ;
      const film=(.88+.12*w)*5*Math.PI*.00655*DZ/M.diameter;
      let fastest=0;
      for(const L of taking)for(let i=0;i<CH;i++)
        fastest=Math.max(fastest,(c*M.share[i]+flux*(L[6*i+1]+L[6*i+3]+L[6*i+5])+3*conduct+film*7.5+M.wet[i])/cap[i]);
      const n=Math.max(1,Math.ceil(H*fastest/.95)),d=H/n;
      let stored=0;
      outlet=0;
      for(let sub=0;sub<n;sub++){
        for(let k=0;k<N;k++){
          const base=WALLS+CH*k,L=taking[k];
          for(let p=0;p<PINS;p++){
            let b=0;
            for(let i=12*p;i<12*p+12;i+=2)b+=cooling[i+1]*y[base+cooling[i]];
            const K=b+273.15,j=p*N+k;
            q[p]=film*(3.284+.01617*K-2.305e-6*K*K)*(y[j]-b);
            const change=d*(eta*I[p]*I[p]/N*cells[j]-q[p]);
            next[j]=y[j]+change/wallCap;
            stored+=change;
          }
          for(let i=0;i<CH;i++){
            const T=y[base+i],under=k?y[base+i-CH]:inlet,skin=wrapper[CH*k+i],a=6*i;
            const A=y[base+L[a]],B=y[base+L[a+2]],D=y[base+L[a+4]];
            const lost=M.wet[i]*(T-skin);
            nextWrapper[CH*k+i]=skin+d*lost/M.steel[i];
            const gain=c*M.share[i]*(under-T)+flux*(L[a+1]*(A-T)+L[a+3]*(B-T)+L[a+5]*(D-T))+conduct*(A+B+D-3*T)
              +q[heating[a]]*heating[a+1]+q[heating[a+2]]*heating[a+3]+q[heating[a+4]]*heating[a+5]-lost;
            next[base+i]=T+d*gain/cap[i];
            stored+=d*(gain+lost);
          }
        }
        const last=WALLS+CH*(N-1);
        for(let i=0;i<CH;i++)outlet+=M.share[i]*y[last+i]/n;
        [y,next]=[next,y];[wrapper,nextWrapper]=[nextWrapper,wrapper];
      }
      const ua=M.u*(m/2.56)**M.uExp,q1=ua*(h1-w1),q2=ua*(h2-w2),loss=M.loss*(hot-M.ambient);
      const rates=[c*(outlet-hot)-loss,c*(hot-top),c*(top-h1)-q1,c*(h1-h2)-q2,c*(h2-cold)];
      const r1=q1+M.waterRate*(w2-w1),r2=q2+M.waterRate*(M.waterIn-w2);
      water=M.waterRate*(w1-M.waterIn);
      residual=Math.max(residual,Math.abs(stored/H+rates.reduce((a,b)=>a+b)+r1+r2-(heat+pre+meter-loss-water)));
      const head=M.lift*(options.gas?1:clamp(1-t/M.gasDecay));
      const pred=m+H*(M.buoyancy*(hot-cold)+head)/M.inertia;
      if(!(pred>0))throw new Error("The flow stops. The model does not cover this case.");
      if(!(outlet<1300))throw new Error("Too hot for the model.");
      m=2*pred/(1+Math.sqrt(1+4*H*M.drag*pred/M.inertia));
      hot+=H*rates[0]/(M.mass[0]*CP);top+=H*rates[1]/(M.mass[1]*CP);h1+=H*rates[2]/(M.mass[2]*CP);
      h2+=H*rates[3]/(M.mass[3]*CP);cold+=H*rates[4]/(M.mass[4]*CP);
      w1+=H*r1/M.waterHeat;w2+=H*r2/M.waterHeat;
    }
    // State before the step, power and voltage of the step, as in loop.py.
    function frame(t){
      const T=Float32Array.from(y),flow=m,loop={hot,top,h1,h2,cold};
      step(t);
      let peak=0;
      for(let j=1;j<WALLS;j++)if(T[j]>T[peak])peak=j;
      return {t,T,flow,...loop,feed,inlet,outlet,V,amps,power:watts/1000,heat:heat/1000,water:water/1000,
        peak:T[peak],pin:Math.floor(peak/N)+1,slice:peak%N+1};
    }
    return {frame,step,check:()=>residual};
  }

  // Every second around the events, every 10 s later. Yields to the page between blocks.
  async function run(options,progress,cancelled=()=>false){
    const sim=create(options),first=Math.min(options.fail,0)-20,frames=[];
    const steps=Math.round((options.end-first)/H);
    let pause=performance.now();
    for(let i=0;i<=steps;i++){
      const t=first+i*H,whole=Math.abs(t-Math.round(t))<1e-6;
      const near=t-options.fail<60 && t>=options.fail || t<300 && t>-20;
      if(whole && (near || Math.round(t)%10===0) || i===steps)frames.push(sim.frame(Math.round(t*20)/20));
      else sim.step(t);
      if(i%400===0 && performance.now()-pause>40){
        progress(i/steps);
        await new Promise(r=>setTimeout(r));
        if(cancelled())return null;
        pause=performance.now();
      }
    }
    return {options,frames,residual:sim.check()};
  }
  // What a wall thermocouple would read, as readings() in channels.py: the channel it faces, the film
  // on its pin, and the way from the sensor to the surface. off holds the pins that are dead now.
  const DEPTH=Math.log(3.275/3.07)/(2*Math.PI*19);   // K per W/m, steel 19 W/(m K)
  function sensor(f,pin,ch,mm,off){
    const x=mm/1000/DZ,k=Math.min(Math.floor(x),N-1),liquid=k=>k<0 ? f.inlet : f.T[WALLS+CH*k+ch-1];
    const gap=k=>{
      let b=0;
      for(let i=12*(pin-1);i<12*pin;i+=2)b+=cooling[i+1]*f.T[WALLS+CH*k+cooling[i]];
      return f.T[(pin-1)*N+k]-b;
    };
    const u=Math.max(0,x-1),j=Math.min(Math.floor(u),N-2),film=gap(j)+(u-j)*(gap(j+1)-gap(j));
    const own=off.includes(pin) ? 0 : f.heat*1000/(PINS-off.length);
    return liquid(k-1)+(x-k)*(liquid(k)-liquid(k-1))+film+(own-f.heat*1000/PINS)/.6*DEPTH;
  }
  window.Engine={run,sensor,N,PINS,CH,WALLS,
    wall:(f,pin,k)=>f.T[(pin-1)*N+k],liquid:(f,ch,k)=>f.T[WALLS+CH*k+ch-1]};
})();
