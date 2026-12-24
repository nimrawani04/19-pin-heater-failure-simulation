"""Extract this specific OpenModelica web Arrow export and verify all plateaus."""
from pathlib import Path
import csv, math, struct
d=Path('NACIE19_res.arrow').read_bytes()
assert len(d)==148792 and b'timeEfixedElimitedder(Efixed)der(Elimited)IfixedIlimitedItargetPfixedPlimitedPtargetVfixedVlimitedVtargetpinFixedpinLimitedpinTarget' in d
assert d.find(struct.pack('<ddd',0,.02,.04))==8472
rows=list(zip(*(struct.unpack_from('<1022d',d,8472+8192*i) for i in range(17))))
names='time_s Efixed_kJ Elimited_kJ activeFixed_kW activeLimited_kW Ifixed_A Ilimited_A Itarget_A Pfixed_kW Plimited_kW Ptarget_kW Vfixed_V Vlimited_V Vtarget_V pinFixed_A pinLimited_A pinTarget_A'.split()
def write(name,header,records):
    with open(name+'.csv','w',newline='') as out:
        w=csv.writer(out)
        w.writerow(header)
        w.writerows(records)
write('NACIE19_timeseries',names,rows)
summary=[]
sensitivity=[]
for f in range(20):
    n=19-f
    r=min(rows,key=lambda row:abs(row[0]-f-.5))
    assert abs(r[0]-f-.5)<.011
    for j,p in enumerate([30*n/19,min(30,12.35*n),30 if n else 0]):
        assert math.isclose(r[8+j],p,abs_tol=1e-7)
        assert math.isclose(r[11+j]*r[5+j],1000*p,abs_tol=1e-7)
        assert math.isclose(r[14+j]**2*.590*n,1000*p,abs_tol=1e-7)
    summary.append([f,n,round(30-r[9],6),*r])
    if f in [0,1,5,12,17,18,19]: print(f,*[round(r[i],3) for i in (11,5,8,12,6,9,15)])
    for t,R in [(20,.535),(100,.545),(200,.565),(300,.590),(400,.615),(500,.632),(550,.635)]:
        v=math.sqrt(30000*R/19)
        u=math.sqrt(30000*R/n) if n else 0
        c=min(u,100,152*R,math.sqrt(12350*R),2900*R/max(n,1))
        sensitivity.append([t,R,f,v,n*v/R,c,n*c/R,n*c*c/R/1000])
write('NACIE19_cases',['failed','live','limited_shortfall_kW']+names,summary)
write('NACIE19_sensitivity','reference_C approximate_R_ohm failed fixed_V fixed_total_A limited_V limited_total_A limited_kW'.split(),sensitivity)
for i in [1,2]:
    assert math.isclose(rows[-1][i],sum(r[5+i] for r in summary),abs_tol=1e-5)
print('All 20 cases verified. Integrated kJ', rows[-1][1:3])
