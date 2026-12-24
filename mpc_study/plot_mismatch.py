"""Graph of MPC with a wrong mixing fraction. Run after mpc.py and mismatch.py."""
import csv
from pathlib import Path
root=Path(__file__).resolve().parent
ink,gray='#122f46','#506779'
colors={'0.1':'#1460b8','0.2':'#007c72','0.4':'#bd4c24'}
labels={'0.1':'MPC assumes 0.1','0.2':'MPC assumes 0.2 (correct)','0.4':'MPC assumes 0.4'}
def read(name):
    with (root/name).open() as fi: return list(csv.DictReader(fi))
rows={(int(r['failed']),r['assumed_mixing']):r for r in read('mismatch.csv') if r['mode']=='mpc' and r['true_mixing']=='0.2'}
rows.update({(int(r['failed']),'0.2'):r for r in read('summary.csv') if r['mode']=='mpc'})
s=['<svg xmlns="http://www.w3.org/2000/svg" width="1240" height="520" style="font-family:Segoe UI,Arial,sans-serif"><rect width="1240" height="520" fill="#fff"/>']
def txt(x,y,v,size=15,c=ink,b=400,a='start'):
    s.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{b}" fill="{c}" text-anchor="{a}">{v}</text>')
def line(x,y,X,Y,c,width=1,d='none'):
    s.append(f'<path d="M{x} {y} L{X} {Y}" fill="none" stroke="{c}" stroke-width="{width}" stroke-dasharray="{d}"/>')
txt(36,46,'What if MPC assumes the wrong mixing?',31,ink,700)
txt(38,78,'Simulated heater mixing 0.2   /   2 s command delay   /   30 kW electrical demand   /   Outer pins fail first',17,gray)
for x,k in zip((40,270,580),colors):
    line(x,109,x+33,109,colors[k],4)
    txt(x+45,115,labels[k],17,colors[k],650)
line(867,109,903,109,gray,1.8,'6 4')
txt(916,115,'500 °C study ceiling',17,gray)
def panel(x,y,title,key,ticks):
    w,h=495,230
    X=lambda f:x+w*(f-1)/17
    Y=lambda v:y+h*(ticks[-1]-v)/(ticks[-1]-ticks[0])
    txt(x-10,y-23,title,19,ink,650)
    for v in ticks:
        line(x,Y(v),x+w,Y(v),'#d9e2e6')
        txt(x-9,Y(v)+5,v,14,gray,400,'end')
    for f in [1,*range(2,19,2)]: txt(X(f),y+h+21,f,14,gray,400,'middle')
    txt(x+w/2,y+h+46,'Failed pins',15,gray,500,'middle')
    if key=='peak_C': line(x,Y(500),x+w,Y(500),gray,1.8,'5 4')
    for k in ('0.4','0.1','0.2'):
        pts=[(X(f),Y(float(rows[f,k][key]))) for f in range(1,19)]
        s.append(f'<polyline points="{" ".join(f"{a:.1f},{b:.1f}" for a,b in pts)}" fill="none" stroke="{colors[k]}" stroke-width="3"/>')
        s.extend(f'<circle cx="{a:.1f}" cy="{b:.1f}" r="4" fill="{colors[k]}"/>' for a,b in pts)
panel(85,184,'A    Peak wall temperature (°C)','peak_C',[440,460,480,500,520,540,560,580])
panel(686,184,'B    Mean electrical power (kW)','mean_kW',[0,5,10,15,20,25,30])
txt(37,495,'Each run covers 4,200 s after the fault. Assuming too much mixing overheats the pins. Assuming too little costs power.',15,gray)
(root/'mismatch.svg').write_text(''.join(s)+'</svg>',encoding='utf8')
