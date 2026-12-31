"""Verify and summarize the two snapshots per failure count from the web export."""
from field_arrow import load
import csv,json
from pathlib import Path
d=load('PinField_res.arrow')
layout=list(csv.DictReader(open('layout.csv')))
assert abs(sum(float(p['kg_s']) for p in layout)-2.56)<1e-8
snapshots=[];rows=[];summary=[];residuals=[]
for k in range(40):
    f=k//2
    t=40*k+38
    a=d['time'].index(t)
    def val(name):return d[name][a]
    mode=['fixed','compensated'][k%2]
    pins=[];storage=0;power=0
    for i,p in enumerate(layout,1):
        def axial(name):return [val(f'{name}[{i},{j}]') for j in (1,2,3)]
        T=axial('T');B=axial('B')
        area=float(p['area_mm2'])*1e-6
        for j in (1,2,3):
            storage+=80/3*val(f'der(T[{i},{j}])')+10370*area*.2*147.02691*val(f'der(B[{i},{j}])')
        I=val(f'I[{i}]');P=val(f'P[{i}]');R=val(f'R[{i}]')
        assert abs(P-I**2*R)<1e-5
        failed=int(p['opens_at_count'])<=f
        assert (I==0)==failed
        power+=P
        pins.append(dict(i=i,x=float(p['x_mm']),y=float(p['y_mm']),flow=float(p['kg_s']),off=failed,T=T,B=B,I=I,P=P,R=R))
        rows.append([f,mode,t,i,int(failed),p['kg_s'],*T,*B,R,I,P])
    assert abs(power-1000*val('totalPower'))<1e-5
    residuals.append(abs(.9*power-1000*val('removal')-storage))
    peak=max(max(p['T']) for p in pins)
    assert abs(peak-val('peak'))<1e-6
    hot=[p['i'] for p in pins if peak-max(p['T'])<.05 and not p['off']]
    snapshots.append(dict(f=f,mode=mode,t=t,V=val('V'),power=power/1000,outlet=val('outlet'),peak=peak,pins=pins))
    summary.append([f,mode,t,val('V'),power/1000,val('removal'),val('outlet'),peak,' '.join(map(str,hot)),peak>550,storage])
    if f in (0,1,5,12,13,14,17):print(f,mode,round(peak,2),hot,round(power/1000,3),round(val('outlet'),2))
print('Max balance residual W',max(residuals),'max storage W',max(abs(s[-1]) for s in summary))
assert max(residuals)<.01
for name,head,data in [
 ('pins','failed mode time_s pin open flow_kg_s Tlower_C Tmiddle_C Tupper_C LBE_lower_C LBE_middle_C LBE_upper_C R_ohm I_A P_W',rows),
 ('bundle','failed mode time_s voltage_V power_kW removal_kW mixed_outlet_C peak_C hottest_pins above_curve stored_rate_W',summary)]:
    with open(name+'.csv','w',newline='') as out:
        w=csv.writer(out);w.writerow(head.split());w.writerows(data)
if Path('map_template.html').exists():
    Path('PinMaps.html').write_text(Path('map_template.html').read_text(encoding='utf8').replace('SNAPSHOTS',json.dumps(snapshots)),encoding='utf8')
