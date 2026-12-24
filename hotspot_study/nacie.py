"""NACIE 19-pin simulator. Python 3.9+, no external packages.
Run python nacie.py --help. SI units except temperatures (degC), coordinates
(mm), and explicitly labelled outputs. Mirrors PinField.mo, not CFD.
"""
import argparse
import csv
import json
import math
from pathlib import Path

# Position order from Marinari et al. Fig. 3. Three axial cells per pin.
XY = [(4.2*x, 4.2*math.sqrt(3)*y) for x,y in [
    (0,0),(-2,0),(-1,1),(1,1),(2,0),(1,-1),(-1,-1),(-3,-1),(-4,0),
    (-3,1),(-2,2),(0,2),(2,2),(3,1),(4,0),(3,-1),(2,-2),(0,-2),(-2,-2)]]
# Free areas in square metres, from the clipped Voronoi cells in PinField.mo.
AREA = [2.500592591e-5]*7 + [3.746704468e-5,4.242204848e-5]*6
DEFAULT_ORDER = tuple(range(8,20)) + tuple(range(2,8)) + (1,)
CP, DZ, ETA = 147.02691, 0.2, 0.90
G_FACTOR = 5 * 3.14159265 * 0.00655 * DZ / 0.00533
# Flat state vector has 57 wall temperatures followed by 57 coolant values.
NEIGHBORS = [[57+3*j+z for j,p in enumerate(XY) if 0 < math.dist(q,p) < 8.41]
             for q in XY for z in range(3)]
STARTS = range(0,57,3)


def resistance(t):
    """Full-length equivalent at local wall temperature, capped at 550 C."""
    if t < 100:
        return 0.535 + 0.010*(t-20)/80
    if t < 200:
        return 0.545 + 0.020*(t-100)/100
    if t < 400:
        return 0.565 + 0.00025*(t-200)
    if t < 500:
        return 0.615 + 0.00017*(t-400)
    return 0.632 + 0.00006*(min(550,t)-500)


class Bundle:
    def __init__(self, flow=2.56, inlet=240., mixing=0.05, capacity=80.,
                 voltage=30.521852, target=30000.):
        self.inlet, self.voltage, self.target = inlet, voltage, target
        self.mdot = [flow*a/sum(AREA) for a in AREA]
        self.adv = [m*CP for m in self.mdot]
        self.mix = mixing*CP*flow/19
        self.wall_cap = capacity/3
        self.fluid_cap = [10370*a*DZ*CP for a in AREA]

    def circuit(self, state, opened, compensate):
        s = [resistance(t) for t in state[:57]]
        r = [(s[k]+s[k+1]+s[k+2])/3 for k in STARTS]
        g = [0.0 if i in opened else 1/x for i,x in enumerate(r,1)]
        v = self.voltage
        if compensate:
            total, largest = sum(g), max(g)
            v = min(math.sqrt(self.target/total), 100., 2900/total,
                    152/largest, math.sqrt(12350/largest)) if total else 0.
        return v, [v*x for x in g], r, s

    def rate(self, state, opened, compensate):
        _, amps, _, s = self.circuit(state, opened, compensate)
        dy = [0.0]*114
        for i,k in enumerate(STARTS):
            heating = ETA*amps[i]**2/3
            upstream = self.inlet
            for j in range(k,k+3):
                b = state[j+57]
                kelvin = b+273.15
                conductivity = 3.284 + 0.01617*kelvin - 2.305e-6*kelvin**2
                wall_loss = G_FACTOR*conductivity*(state[j]-b)
                # Symmetric lateral transfer cancels across the whole bundle.
                cross = 0.
                for neighbor in NEIGHBORS[j]:
                    cross += state[neighbor]-b
                dy[j] = (heating*s[j]-wall_loss)/self.wall_cap
                dy[j+57] = (self.adv[i]*(upstream-b)+wall_loss+
                            self.mix*cross)/self.fluid_cap[i]
                upstream = b
        return dy

    def advance(self, y, h, opened, comp):
        """Fourth-order Runge-Kutta. Steps never cross switch events."""
        a = self.rate(y,opened,comp)
        b = self.rate([v+h*x/2 for v,x in zip(y,a)],opened,comp)
        c = self.rate([v+h*x/2 for v,x in zip(y,b)],opened,comp)
        d = self.rate([v+h*x for v,x in zip(y,c)],opened,comp)
        return [v+h*(w+2*x+2*z+u)/6 for v,w,x,z,u in zip(y,a,b,c,d)]

    def snapshot(self, y, opened, comp, time):
        v, amps, r, _ = self.circuit(y,opened,comp)
        pins = [dict(i=i+1,x=XY[i][0],y=XY[i][1],flow=self.mdot[i],
                     off=i+1 in opened,T=y[k:k+3],B=y[k+57:k+60],
                     I=amps[i],P=v*amps[i],R=r[i]) for i,k in enumerate(STARTS)]
        power = v*sum(amps)
        outlet = sum(p['B'][2]*p['flow'] for p in pins)/sum(self.mdot)
        removal = CP*sum(self.mdot)*(outlet-self.inlet)
        rates = self.rate(y,opened,comp)
        storage = self.wall_cap*sum(rates[:57])+sum(
            self.fluid_cap[i]*sum(rates[k+57:k+60]) for i,k in enumerate(STARTS))
        if not (math.isclose(power,sum(p['I']**2*p['R'] for p in pins),abs_tol=1e-6)
                and abs(ETA*power-removal-storage)<1e-5):
            raise ArithmeticError('Power balance failed. Check inputs and reduce the step.')
        hottest = max(range(57), key=y.__getitem__)
        return dict(f=len(opened),mode='compensated' if comp else 'fixed',t=time,
                    V=v,current=sum(amps),power=power/1000,removal=removal/1000,
                    outlet=outlet,peak=y[hottest],hot_pin=hottest//3+1 if any(amps) else None,
                    zone=hottest%3+1 if any(amps) else None,above_curve=y[hottest]>550,
                    stored_W=storage,pins=pins)


def simulate(model, order=DEFAULT_ORDER, failures=19, step=.04):
    """Yield one snapshot per second. Both phases carry forward thermal states."""
    y = [270.]*57 + [250.]*57
    count = math.ceil(1/step)
    for f in range(failures+1):
        opened = set(order[:f])
        for comp in (False, True):
            t0 = 80*f+40*int(comp)
            yield model.snapshot(y,opened,comp,t0)
            for sec in range(1,41):
                for _ in range(count):
                    y = model.advance(y,1/count,opened,comp)
                if not all(math.isfinite(x) and 199.99 <= x < 2000 for x in y):
                    raise ArithmeticError('State outside numerical bounds. Reduce --step.')
                yield model.snapshot(y,opened,comp,t0+sec)


def export(out, stream):
    out.mkdir(exist_ok=True,parents=True)
    samples = []
    header = 'failed mode time_s voltage_V current_A power_kW removal_kW outlet_C peak_C hottest_pin zone above_curve stored_W'.split()
    keys = 'f mode t V current power removal outlet peak hot_pin zone above_curve stored_W'.split()
    with (out/'trace.csv').open('w',newline='') as file:
        writer=csv.writer(file)
        writer.writerow(header)
        for d in stream:
            writer.writerow([d[k] for k in keys])
            if d['t']%40==38:
                samples.append(d)
                print(f"{d['f']:2} open  {d['mode']:11}  {d['power']:6.2f} kW  {d['peak']:6.1f} C",flush=True)
    with (out/'bundle.csv').open('w',newline='') as file:
        writer=csv.writer(file)
        writer.writerow(header)
        writer.writerows([d[k] for k in keys] for d in samples)
    with (out/'pins.csv').open('w',newline='') as file:
        writer=csv.writer(file)
        writer.writerow('failed mode time_s pin open flow_kg_s Tlower_C Tmiddle_C Tupper_C LBE_lower_C LBE_middle_C LBE_upper_C R_ohm I_A P_W'.split())
        for d in samples:
            for p in d['pins']:
                writer.writerow([d['f'],d['mode'],d['t'],p['i'],int(p['off']),p['flow'],
                                 *p['T'],*p['B'],p['R'],p['I'],p['P']])
    (out/'viewer.html').write_text(VIEWER.replace('SNAPSHOTS',json.dumps(samples,allow_nan=False)),encoding='utf8')
    print('Results:',out.resolve())


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--order',default='',help='First pins to open, e.g. 1,5,7. Remaining pins follow default order.')
    parser.add_argument('--failures',type=int,default=19,choices=range(20))
    parser.add_argument('--flow',type=float,default=2.56,help='Total coolant flow in kg/s')
    parser.add_argument('--inlet',type=float,default=240.,help='Inlet temperature in degC')
    parser.add_argument('--mixing',type=float,default=.05,help='Neighbour exchange fraction')
    parser.add_argument('--capacity',type=float,default=80.,help='J/K per pin')
    parser.add_argument('--step',type=float,default=.04,help='Maximum RK4 step in seconds')
    parser.add_argument('--out',type=Path,default=Path('results'))
    args=parser.parse_args()
    try:
        first=tuple(int(i) for i in args.order.split(',')) if args.order else ()
    except ValueError:
        parser.error('Use comma-separated integer pin IDs.')
    if len(set(first))!=len(first) or not set(first)<=set(DEFAULT_ORDER):
        parser.error('Pin IDs must be unique and in 1..19.')
    if not (0<args.flow<math.inf and 200<=args.inlet<=550 and 0<=args.mixing<math.inf
            and 0<args.capacity<math.inf and 0<args.step<=.05):
        parser.error('Use positive flow and capacity, nonnegative mixing, 200-550 C inlet and 0 < step <= 0.05 s.')
    order=first+tuple(i for i in DEFAULT_ORDER if i not in first)
    model=Bundle(args.flow,args.inlet,args.mixing,args.capacity)
    export(args.out,simulate(model,order,args.failures,args.step))


VIEWER = r"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>NACIE-UP | Pin temperature maps</title>
<style>
*{box-sizing:border-box}body{font:16px/1.4 'Segoe UI',sans-serif;color:#142e40;background:#f3f6f7;margin:0}main{max-width:1240px;margin:auto;padding:24px 32px}
header,.controls,.key,.line{display:flex;align-items:center;gap:18px;flex-wrap:wrap;justify-content:space-between}
small{font-weight:700;letter-spacing:1.7px;color:#146064}h1{font-size:30px;margin:4px 0 12px}h2{margin:0;font-size:21px}
.controls{background:#e4ecee;padding:12px 18px;border-radius:10px;margin-bottom:14px}select{padding:6px 9px;border:1px solid #94aeb9;background:white;border-radius:6px;font:inherit;color:inherit}label{display:flex;gap:10px;align-items:center;font-weight:600}
input{accent-color:#126a73;width:clamp(110px,18vw,290px)}.pair{display:grid;grid-template-columns:1fr 1fr;gap:16px}article{background:white;padding:15px 20px 10px;border-radius:14px;border:1px solid #dce5e8}
svg{display:block;width:100%;max-height:410px;margin:auto}g{cursor:pointer}g:hover circle,g:focus circle{stroke:#000;stroke-width:3}
.line{gap:6px}strong{font-size:19px}footer,.key{margin-top:12px}.key{font-size:14px}.bar{width:clamp(200px,36vw,490px);height:11px;border-radius:5px}.nums{display:flex;justify-content:space-between}#detail{margin-top:14px;font-size:16px}#warn{font-weight:700;color:#963415}p{margin:4px 0}#caption{font-size:14px;color:#405767}
@media(max-width:780px){main{padding:12px}.pair{grid-template-columns:1fr}article{padding:12px}.controls{gap:8px}h1{font-size:24px}}
</style>
<main><header><div><small>NACIE-UP &nbsp; / &nbsp; PYTHON</small><h1>Pin temperatures before and after compensation</h1></div><small>19 PINS &nbsp; · &nbsp; LBE COOLING</small></header>
<div class="controls"><label><span id="axis">Open pins</span> <output id="count"></output><input id="fail" type="range" min="0" max="19" value="5"></label>
<label>Section<select id="level"><option>Lower third</option><option>Middle third</option><option selected>Upper third</option></select></label>
<label>Temperature<select id="kind"><option value="T">Pin wall</option><option value="B">Local coolant</option></select></label></div>
<div class="controls"><label>View<select id="view"><option>Section map</option><option>3D bundle</option></select></label><label>Rotation<input type="range" id="angle" min="-180" max="180" value="25"></label><label>Elevation<input type="range" id="elev" min="10" max="90" value="35"></label></div><div class="pair"><article id="before"></article><article id="after"></article></div>
<div class="key"><div><div class="bar" id="scale"></div><div class="nums" id="ticks"></div></div><span>Dashed rim = open circuit</span><span>Double rim = hottest cell in view</span></div>
<div id="detail" aria-live="polite"></div><div id="warn"></div>
<p id="caption">Cells show pin ID and temperature in °C. Flow is apportioned by local free area. Values are section averages, not peak surface measurements.</p>
</main>
<script>
const data=SNAPSHOTS;
const el=id=>document.getElementById(id),fail=el('fail'),level=el('level'),kind=el('kind')
let chosen=1;
const loop=data[0].t<0;
fail.max=data.length/2-1;fail.value=Math.min(5,+fail.max)
if(loop){el('axis').textContent='Time';el('caption').textContent='Seconds relative to gas shutdown. Time steps are nonuniform. Flow and temperatures are estimates. The two paths are identical before pin failure.'}
function bundle(d,k,max){
 const a=el('angle').value*Math.PI/180,e=el('elev').value*Math.PI/180
 const items=d.pins.map(p=>({p,x:7*(p.x*Math.cos(a)-p.y*Math.sin(a)),z:7*(p.x*Math.sin(a)+p.y*Math.cos(a))})).sort((l,r)=>r.z-l.z)
 const h=72*Math.cos(e),r=23,q=r*Math.sin(e)
 return items.map(({p,x,z})=>{
   let s='<g tabindex="0" role="button" data-pin="'+p.i+'" transform="translate('+x+','+(-z*Math.sin(e)+1.5*h)+')">'
   for(let i=0;i<3;i++){
     const y=-h*(i+1),v=p[k][i],c=paint(v,max),id='g'+d.mode+p.i+'_'+i
     s+='<defs><linearGradient id="'+id+'">'+[.62,1,.78,.48].map((f,m)=>'<stop offset="'+[0,.35,.78,1][m]+'" stop-color="'+rgb(c.map(t=>Math.round(t*f)))+'"/>').join('')+'</linearGradient></defs>'
     s+='<path fill="url(#'+id+')" d="M -23 '+y+' v '+h+' a 23 '+q+' 0 0 0 46 0 v '+(-h)+' Z"/>'
     s+='<ellipse cy="'+y+'" rx="23" ry="'+q+'" fill="'+rgb(c)+'" stroke="#17334e" stroke-width=".8" '+(p.off?'stroke-dasharray="4 3"':'')+'/>'
   }
   return s+'<text y="'+(-3*h+4)+'" text-anchor="middle" font-weight="bold" font-size="13" fill="white" stroke="#162d45" stroke-width="3" paint-order="stroke">'+p.i+(p.off?' ×':'')+'</text></g>'
 }).join('')
}
function paint(v,max){
 const z=Math.max(0,Math.min(4,(v-240)*4/(max-240))),b=Math.min(3,Math.floor(z))
 return colors[b].map((a,u)=>Math.round(a+(z-b)*(colors[b+1][u]-a)))
}
const colors=[[47,90,150],[112,185,207],[255,227,148],[241,143,66],[175,41,43]]
function rgb(v){return 'rgb('+v.join(',')+')'}
function draw(){
 const n=+fail.value,j=level.selectedIndex,k=kind.value,pair=data.slice(2*n,2*n+2)
 el('count').value=loop?pair[0].t+' s':n+' / 19'
 const three=el('view').selectedIndex===1
 level.disabled=three
 el('angle').disabled=el('elev').disabled=!three
 document.querySelector('.key > span:last-child').textContent=three?'× = open · length compressed for display':'Double rim = hottest cell in view'
 const max=Math.max(...pair.map(d=>d.peak))>400?560:400
 el('scale').style.background='linear-gradient(to right,'+colors.map(rgb).join(',')+')'
 el('ticks').innerHTML=colors.map((c,i)=>'<span>'+(240+(max-240)*i/4)+(i==4?' °C':'')+'</span>').join('')
 el('warn').textContent=pair.some(d=>d.peak>550)?'A case exceeds 550 °C. Resistance is clamped and colours saturate at 560 °C. Treat values as out of range.':''
 pair.forEach((d,m)=>{
 const vals=d.pins.map(p=>p[k][j]),hi=three?Math.max(...d.pins.flatMap(p=>p[k])):Math.max(...vals)
 const svg=three?bundle(d,k,max):d.pins.map((p,i)=>{
 const v=vals[i],z=Math.max(0,Math.min(4,(v-240)*4/(max-240))),b=Math.min(3,Math.floor(z)),c=colors[b].map((a,u)=>Math.round(a+(z-b)*(colors[b+1][u]-a)))
 const ink=c[1]<125?'white':'#112839'
 return `<g tabindex="0" role="button" data-pin="${p.i}" aria-label="Pin ${p.i} at ${v.toFixed(1)} degrees" transform="translate(${p.x*10},${-p.y*10})">
 ${hi-v<.05&&d.f<19?'<circle r="40" stroke="#152f40" stroke-width="2.5" fill="none"/>':''}
 <circle r="35" fill="${rgb(c)}" stroke="${p.off?'#142e40':rgb(c)}" stroke-width="${p.off?2.5:1}" stroke-dasharray="${p.off?'5 4':'none'}"/>
 <text y="-6" font-size="14" fill="${ink}" text-anchor="middle">P${p.i}</text><text y="16" font-size="18" font-weight="700" fill="${ink}" text-anchor="middle">${v.toFixed(1)}</text></g>`
 }).join('')
 el(m?'after':'before').innerHTML=`<div class="line"><h2>${m?'Compensated case':'Fixed-voltage case'}</h2><strong>${d.power.toFixed(2)} kW</strong></div>
 <svg viewBox="-233 -202 466 404"><path d="M-227 0L-113.5 -196.7H113.5L227 0L113.5 196.7H-113.5Z" fill="#f4f7f8" stroke="#aec0c9" stroke-width="2"/>${svg}</svg>
 <div class="line"><b>Highest shown &nbsp; ${hi.toFixed(1)} °C</b><span>Outlet &nbsp; ${d.outlet.toFixed(1)} °C</span><span>${d.V.toFixed(2)} V</span></div>`
 })
 function inspect(i){chosen=i;const [p,q]=pair.map(d=>d.pins[i-1]);el('detail').innerHTML=`<b>Pin ${i} · ${p.off?'open':'active'}</b> &nbsp; | &nbsp; Estimated flow ${p.flow.toFixed(3)} → ${q.flow.toFixed(3)} kg/s &nbsp; | &nbsp; Wall ${(three?Math.max(...p.T):p.T[j]).toFixed(1)} → ${(three?Math.max(...q.T):q.T[j]).toFixed(1)} °C &nbsp; | &nbsp; Current ${p.I.toFixed(2)} → ${q.I.toFixed(2)} A`}
 document.querySelectorAll('g[data-pin]').forEach(g=>{g.onclick=g.onfocus=()=>inspect(+g.dataset.pin);g.onkeydown=e=>{if(e.key==='Enter')g.onclick()}})
 inspect(chosen)
}
el('view').onchange=el('angle').oninput=el('elev').oninput=fail.oninput=kind.onchange=level.onchange=draw;draw()
</script></html>
"""
if __name__=='__main__':
    main()
