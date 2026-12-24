"""Rebuild comparison charts and time explorer from sweep.py CSV outputs."""
from pathlib import Path
import csv,json,sys,math
root=Path(sys.argv[1] if len(sys.argv)>1 else 'sweep_final')
def read(file):
    with (root/file).open() as f: return list(csv.DictReader(f))
summary=read('summary.csv')
assert len(summary)==80
modes=['fixed','compensated']
stopped=sorted({int(d['failed']) for d in summary if d['run_status']!='complete'})
data={(int(d['failed']),d['mode'],int(float(d['time_s']))):d for d in summary}
metrics=[('V','DC bus voltage','V'),('A','Total heater current','A'),
         ('electric_kW','Joule heating','kW'),('active_to_coolant_kW','Heat transferred to LBE in the bundle','kW'),
         ('flow_kg_s','Coolant mass flow','kg/s'),('peak_wall_C','Hottest wall section','°C')]
blue,orange,ink,grey='#136594','#bd491d','#122f43','#486275'
def label(x,y,s,size=18,c=ink,b=400,anchor='start'):
    return f'<text x="{x}" y="{y}" font-family="Segoe UI, sans-serif" font-size="{size}" fill="{c}" font-weight="{b}" text-anchor="{anchor}">{s}</text>'
def line(x1,y1,x2,y2,col,w=1,dash=''):
    return f'<path d="M{x1} {y1} L{x2} {y2}" stroke="{col}" stroke-width="{w}" stroke-dasharray="{dash or "none"}"/>'
def figure(time):
    final=time==4000
    s='<svg xmlns="http://www.w3.org/2000/svg" width="1520" height="1290" viewBox="0 0 1520 1290"><rect width="100%" height="100%" fill="white"/>'
    s+=label(55,44,'NACIE-UP    /    PYTHON CLOSED-LOOP SIMULATION',20,'#00665d',700)
    s+=label(1460,44,'NATURAL CIRCULATION   ·   +4,000 s' if final else 'GAS LIFT ACTIVE   ·   −1 s',20,grey,600,'end')
    s+=label(53,101,'Pin failures under natural circulation' if final else 'Pin failures with gas lift active',43,ink,700)
    s+=line(58,148,115,148,blue,5)+label(132,155,'Before compensation  ·  30.52 V fixed',23,blue,600)
    s+=line(640,148,705,148,orange,5,'12 6')+label(720,155,'After compensation  ·  30 kW target with electrical limits',23,orange,600)
    for i,(key,title,unit) in enumerate(metrics):
        x=127+735*(i%2);y=237+312*(i//2)
        xfn=lambda k:x+k*602/19
        low,high=[(0,100),(0,1000),(0,32),(0,32),((0,1.6) if final else (2.36,2.64)),(150,950)][i]
        yfn=lambda v:y+198*(high-v)/(high-low)
        s+=label(x-44,y-21,title+'  ('+unit+')',25,ink,600)
        if final:
            for k in stopped: s+=f'<rect x="{xfn(k-.5)}" y="{y}" width="{602/19}" height="198" fill="#f1f2f4"/>'
        if i==5:
            s+=f'<rect x="{x}" y="{y}" width="602" height="{yfn(550)-y}" fill="#fff1df"/>'
        for j in range(5):
            v=low+(high-low)*j/4
            s+=line(x,yfn(v),x+602,yfn(v),'#d3dee3',1.5)
            s+=label(x-14,yfn(v)+7,f'{v:.3f}'.rstrip('0').rstrip('.'),19,grey,400,'end')
        if i==5:
            s+=line(x,yfn(550),x+602,yfn(550),'#9a5917',1.5,'5 3')
            s+=label(x+7,y+27,'Above resistance data',18,'#8b4817',600)
        for k in range(20):
            s+=line(xfn(k),y+198,xfn(k),y+204,'#7390a3')
            if k in (0,3,6,9,12,15,17,19):
                s+=label(xfn(k),y+227,str(k),19,grey,400,'middle')
        for mode,col in zip(modes,[blue,orange]):
            prev=None
            marks=''
            for k in range(20):
                point=data[k,mode,time][key]
                if point=='':
                    prev=None
                    continue
                v=float(point)
                assert low-.01<=v<=high+.01,(time,key,k,v)
                px,py=xfn(k),yfn(v)
                if prev:s+=line(*prev,px,py,col,3.6,'8 4' if mode=='compensated' else '')
                if mode=='fixed':marks+=f'<circle cx="{px}" cy="{py}" r="4.7" fill="{col}"/>'
                else:marks+=f'<rect x="{px-4}" y="{py-4}" width="8" height="8" stroke="{col}" fill="white" stroke-width="2.6"/>'
                prev=(px,py)
            s+=marks
    s+=label(760,1134,'Number of failed pins',25,ink,600,'middle')
    note=('Gaps indicate stopped compensated runs. ' if stopped else 'All 40 runs completed. ')+'The 19-failure case ran independently.' if final else 'Each failure set opens at −200 s. The two lines compare the same pins at the same time.'
    s+=label(55,1191,note,23,ink,600)
    s+=label(55,1230,'Above 550 °C, resistance is held at its last curve value. Those wall temperatures are out-of-range estimates.',21,grey)
    s+=label(55,1263,'The hottest wall section includes unpowered pins. The flowmeter continues heating the loop even when all pins are open.',20,grey)
    return s+'</svg>'

for t,name in [(-1,'forced'),(4000,'natural')]:
    chart=figure(t)
    (root/(name+'.svg')).write_text(chart,encoding='utf8')
    (root/(name+'.html')).write_text('<!doctype html><meta charset=utf-8><style>body{margin:0}svg{display:block;width:100%;height:auto}</style>'+chart,encoding='utf8')
    with (root/(name+'.csv')).open('w',newline='') as out:
        w=csv.writer(out)
        fields=[k for k,_,_ in metrics]+['active_input_kW','hx_kW','water_removed_kW','active_out_C','peak_pin','over550']
        w.writerow(['failed','open_ids']+[m+'_'+k for k in fields for m in modes]+['compensated_run_status'])
        for f in range(20):
            w.writerow([f,data[f,'fixed',t]['open_ids']]+[data[f,m,t][k] for k in fields for m in modes]+[data[f,'compensated',t]['run_status']])
series=[]
for f in range(20):
    pair=[]
    for m in modes:
        d=read(f'{f:02}_{m}.csv')
        assert 0 <= float(data[f,m,4000]['last_step_s'])-float(d[-1]['time_s']) <= 1
        assert all(abs(float(r['V'])*float(r['A'])-1000*float(r['electric_kW']))<.0001 and abs(float(r['residual_W']))<.001 for r in d)
        pair.append([[int(float(r['time_s']))]+[round(float(r[k]),5) for k,_,_ in metrics] for r in d if -205<=float(r['time_s'])<=180 or float(r['time_s'])%20==0 or r is d[-1]])
    series.append(pair)
if Path('explorer_template.html').exists():
    (root/'explorer.html').write_text(Path('explorer_template.html').read_text(encoding='utf8').replace('SERIES_DATA',json.dumps(series)).replace('METRIC_DATA',json.dumps(metrics)),encoding='utf8')
