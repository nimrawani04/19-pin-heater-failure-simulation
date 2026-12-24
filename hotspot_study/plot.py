from pathlib import Path
import csv
root=Path(__file__).resolve().parent
def read(p):
    with (root/p).open() as f: return list(csv.DictReader(f))
rows=read('results.csv')[:40]
ink,blue,red,gray='#143046','#00786e','#c24b25','#516678'
s=['<svg xmlns="http://www.w3.org/2000/svg" width="1220" height="850" style="background:white;font-family:Segoe UI,Arial,sans-serif"><rect width="1220" height="850" fill="white"/>']
def txt(x,y,v,size=15,c=ink,b=400,a='start'):
    s.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{b}" fill="{c}" text-anchor="{a}">{v}</text>')
def line(x,y,X,Y,c,width=1,d='none'):
    s.append(f'<path d="M{x} {y} L{X} {Y}" fill="none" stroke="{c}" stroke-width="{width}" stroke-dasharray="{d}"/>')
txt(38,45,'Hotspot control during loss of gas lift',31,ink,700)
txt(40,76,'19 parallel heaters   /   Outer pins fail first   /   500 °C study ceiling   /   No feedback delay',17,gray)
for x,c,label in [(43,red,'30 kW demand with electrical limits'),(440,blue,'Local temperature constraint')]:
    line(x,106,x+35,106,c,4)
    txt(x+45,112,label,17,c,600)
line(820,106,860,106,gray,2,'5 4')
txt(870,112,'500 °C ceiling',17,gray)
def panel(x,y,title,key,yticks,timed=False):
    w,h=485,215
    txt(x-10,y-22,title,19,ink,650)
    X=lambda u:x+w*((u+20)/220 if timed else u/19)
    Y=lambda v:y+h*(yticks[-1]-v)/(yticks[-1]-yticks[0])
    for v in yticks:
        line(x,Y(v),x+w,Y(v),'#d9e2e6')
        txt(x-9,Y(v)+5,v,14,gray,400,'end')
    for v in ([0,40,80,120,160,200] if timed else [0,2,4,6,8,10,12,14,16,18,19]):
        txt(X(v),y+h+21,v,14,gray,400,'middle')
    txt(x+w/2,y+h+45,'Seconds from gas shutdown' if timed else 'Failed pins',15,gray,500,'middle')
    if 'peak' in key: line(x,Y(500),x+w,Y(500),gray,1.8,'5 4')
    if timed: line(X(0),y,X(0),y+h,'#93a2af',1.3)
    for lim,c in [(0,red),(500,blue)]:
        data=read(f'traces/outer_05_{lim}_20_0.2.csv') if timed else [r for r in rows if int(r['limit_C'])==lim]
        prior=None
        for r in data:
            t=float(r['time_s' if timed else 'failed'])
            if timed and not -20<=t<=200:continue
            if not r[key]:
                prior=None
                continue
            a,b=X(t),Y(float(r[key]))
            if prior:line(*prior,a,b,c,3,'6 4' if not timed and key=='peak_C' and not lim and float(r[key])>550 else 'none')
            if not timed:s.append(f'<circle cx="{a}" cy="{b}" r="3.6" fill="{c}"/>')
            prior=(a,b)
panel(85,176,'A    Peak wall temperature (°C)','peak_C',[300,450,600,750,900,1050])
panel(680,176,'B    Mean electrical power (kW)','mean_kW',[0,5,10,15,20,25,30])
panel(85,500,'C    Five failures  /  Hottest wall cell (°C)','peak_C',[350,400,450,500,550,600],True)
panel(680,500,'D    Five failures  /  Electrical power (kW)','electric_kW',[20,22,24,26,28,30,32],True)
txt(40,802,'Dashed orange segments extend beyond the 550 °C resistance data. All runs completed.',15,gray)
txt(40,827,'Panels A–B cover 4,200 seconds after the fault. Panels C–D zoom in on the coolant transition. Temperatures are simulated cell averages.',15,gray)
(root/'comparison.svg').write_text(''.join(s)+'</svg>',encoding='utf8')
