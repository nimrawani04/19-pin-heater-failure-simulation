"""Build the summary graph and local interactive time-series explorer."""
from pathlib import Path
import csv,json,math
root=Path(__file__).resolve().parent
def read(path):
    with (root/path).open() as fi:return list(csv.DictReader(fi))
modes=['constant','thermal','mpc']
names=['Constant power','Thermal feedback','Delay-aware MPC']
colors=['#bd4c24','#7253b3','#007c72']
ink,gray='#122f46','#506779'
rows={(int(r['failed']),r['mode']):r for r in read('summary.csv')}
assert len(rows)==60
s=['<svg xmlns="http://www.w3.org/2000/svg" width="1240" height="904" style="font-family:Segoe UI,Arial,sans-serif"><rect width="1240" height="904" fill="#fff"/>']
def txt(x,y,v,size=15,c=ink,b=400,a='start'):
    s.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{b}" fill="{c}" text-anchor="{a}">{v}</text>')
def line(x,y,X,Y,c,width=1,d='none'):
    s.append(f'<path d="M{x} {y} L{X} {Y}" fill="none" stroke="{c}" stroke-width="{width}" stroke-dasharray="{d}"/>')
txt(36,46,'How much heat can the remaining pins deliver?',31,ink,700)
txt(38,78,'19-pin heater   /   2 s delay on thermal commands   /   30 kW electrical demand   /   Outer pins fail first',17,gray)
for i,x in enumerate([40,290,573]):
    line(x,109,x+33,109,colors[i],4)
    txt(x+45,115,names[i],17,colors[i],650)
line(867,109,903,109,gray,1.8,'6 4')
txt(916,115,'500 °C study ceiling',17,gray)
def panel(x,y,title,key,yticks,indices,methods,subtitle):
    w,h=495,217
    txt(x-10,y-23,title,19,ink,650)
    X=lambda u:x+w*(u-indices[0])/(indices[-1]-indices[0])
    Y=lambda v:y+h*(yticks[-1]-v)/(yticks[-1]-yticks[0])
    for v in yticks:
        line(x,Y(v),x+w,Y(v),'#d9e2e6')
        txt(x-9,Y(v)+5,v,14,gray,400,'end')
    for v in indices:
        if v%2==0 or v==indices[-1]:
            txt(X(v),y+h+21,v,14,gray,400,'middle')
    txt(x+w/2,y+h+46,subtitle,15,gray,500,'middle')
    if key=='peak_C': line(x,Y(500),x+w,Y(500),gray,1.8,'5 4')
    for mode in methods:
        idx=modes.index(mode)
        c=colors[idx]
        prior=None
        for f in indices:
            v=rows[f,mode][key]
            if not v:
                prior=None
                continue
            a,b=X(f),Y(float(v))
            if prior:line(*prior,a,b,c,3,'5 4' if mode=='constant' and key=='peak_C' and float(v)>550 else 'none')
            radius=[4.5,4.2,3][idx]
            s.append(f'<circle cx="{a}" cy="{b}" r="{radius}" fill="{c}"/>')
            prior=(a,b)
panel(85,184,'A    Peak wall temperature (°C)','peak_C',[300,450,600,750,900,1050],range(20),modes,'Failed pins')
panel(686,184,'B    Peak wall temperature, detail (°C)','peak_C',[460,470,480,490,500,510,520,530],range(19),modes[1:],'Failed pins with at least one heater remaining')
panel(85,527,'C    Mean electrical power (kW)','mean_kW',[0,5,10,15,20,25,30],range(20),modes,'Failed pins  •  MPC and feedback curves nearly overlap')
panel(686,527,'D    Time above 500 °C (s)','above500_s',[0,5,10,15,20,25,30],range(20),modes[1:],'Failed pins  •  Thermal controllers only')
txt(37,839,'Each run covers 4,200 s after the fault. The initial 2 s are identical for all three controllers. With 19 failures only stored heat remains.',15,gray)
txt(37,867,'Dashed orange segments exceed the 550 °C resistance data range. All runs completed.',15,gray)
(root/'comparison.svg').write_text(''.join(s)+'</svg>',encoding='utf8')
data=[]
for f in range(20):
    case=[]
    for m in modes:
        rr=read(f'traces/{m}_{f:02}_2s_20Hz.csv')
        case.append([[round(float(r[k]),4) for k in ['s','peak_C','kW','V','A','flow_kg_s','to_LBE_kW','in_C','out_C']] for r in rr if float(r['s'])<165 or float(r['s'])%10==0])
    data.append(case)
(root/'explore.html').write_text((root/'template.html').read_text(encoding='utf8').replace('DATA_HERE',json.dumps(data,separators=(',',':'))).replace('STATS_HERE',json.dumps([[rows[f,m] for m in modes] for f in range(20)])),encoding='utf8')
# Supplemental figure showing unobservable differences at the scale of the sweep.
s=s[:1]
txt(36,46,'When can the controller change the outcome?',31,ink,700)
txt(38,79,'17 failures   /   First 12 seconds after the fault   /   Identical initial wall and coolant states',17,gray)
series=[('thermal',2,colors[1],'Thermal feedback, 2 s'),('mpc',2,colors[2],'MPC, 2 s'),('mpc',1,'#1460b8','MPC, 1 s')]
for i,(mode,delay,c,label) in enumerate(series):
    x=[42,351,595][i]
    line(x,111,x+38,111,c,4)
    txt(x+48,117,label,17,c,600)
line(835,111,880,111,gray,2,'5 4')
txt(895,117,'500 °C study ceiling',17,gray)
def transient(y,title,key,low,high,step):
    X=lambda t:101+88*t
    Y=lambda v:y+223*(high-v)/(high-low)
    txt(50,y-22,title,19,ink,650)
    s.append(f'<rect x="101" y="{y}" width="176" height="223" fill="#eef2f5"/>')
    for q in range(low,high+1,step):
        line(101,Y(q),1157,Y(q),'#d9e2e6')
        txt(88,Y(q)+5,q,14,gray,400,'end')
    for t in range(13):
        txt(X(t),y+244,t,14,gray,400,'middle')
    if key=='peak_C':line(101,Y(500),1157,Y(500),gray,1.8,'5 4')
    for mode,delay,c,label in series:
        path=[]
        for r in read(f'traces/{mode}_17_{delay}s_20Hz.csv'):
            t=200+float(r['s'])
            if t>12:break
            x,v=X(t),Y(float(r[key]))
            if key=='kW' and path:path.append((x,path[-1][1]))
            path.append((x,v))
        pts=' '.join(f'{x:.2f},{v:.2f}' for x,v in path)
        s.append(f'<polyline points="{pts}" fill="none" stroke="{c}" stroke-width="3.5"/>')
transient(182,'A    Hottest wall cell (°C)','peak_C',300,550,50)
transient(508,'B    Electrical power (kW)','kW',0,30,5)
txt(630,785,'Seconds after 17 pins open',16,gray,500,'middle')
txt(38,834,'The shaded region marks the first 2 s. With a 2 s command delay, wall temperature reaches '+format(float(rows[17,'mpc']['initial_delay_peak_C']),'.1f')+' °C before the first corrective action.',15,gray)
txt(38,862,'The 1 s and 2 s MPC lines coincide. Feedback crosses the ceiling later, during the gas-lift rundown.',15,gray)
(root/'delay.svg').write_text(''.join(s)+'</svg>',encoding='utf8')
