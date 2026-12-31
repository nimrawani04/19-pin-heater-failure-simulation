"""Read this OpenModelica Web export's three Arrow batches and validate its plateaus."""
from pathlib import Path
import struct, csv, math
d=Path('NACIEthermal_res.arrow').read_bytes()
assert len(d)==400632 and b'IfixedIlimitedItargetPfixedPlimitedPtargetRTVfixedVlimitedVtargetphasepinFixedpinLimitedpinTarget' in d
names='seconds fixed_kJ capped_kJ active_before active_after I_before I_after I_ideal P_before P_after P_ideal R T V_before V_after V_ideal phase pin_before pin_after pin_ideal'.split()
rows=[]
for start,n in [(7640,1024),(173016,1024),(338392,374)]:
    assert struct.unpack_from('<q',d,start+88)[0]==n
    stride=(8*n+63)//64*64
    rows.extend(zip(*(struct.unpack_from(f'<{n}d',d,start+1280+i*stride) for i in range(20))))
def write(file,keys,values):
    with open(file+'.csv','w',newline='') as out:
        w=csv.writer(out)
        w.writerow(keys)
        w.writerows(values)
write('thermal_trace',names,rows)
grid=[]
knots=[(20,.535),(100,.545),(200,.565),(300,.590),(400,.615),(500,.632),(550,.635)]
for f in range(20):
    n=19-f
    for T in range(20,551,5):
        t=550*f+T-10+(-5 if T==20 else 5 if T==550 else 0)
        r=min(rows,key=lambda x:abs(x[0]-t))
        R=next(a+(b-a)*(T-x)/(y-x) for (x,a),(y,b) in zip(knots,knots[1:]) if x<=T<=y)
        def check(x,y):
            assert math.isclose(x,y,abs_tol=1e-6),(f,T,x,y)
        check(t,r[0]);check(T,r[12]);check(R,r[11])
        check(r[13],math.sqrt(30000*.59/19))
        check(r[8],30*n/19*.59/R)
        check(r[9],min(30,12.35*n,.001*n*152**2*R))
        for j in [0,1]:
            check(r[13+j]*r[5+j],1000*r[8+j])
            check(n*R*r[17+j]**2,1000*r[8+j])
            check(r[3+j],.9*r[8+j])
        grid.append([f,n,*r[3:]])
        if T in [20,300,550] and f in [1,5,17]:print(f,T,*[round(r[k],3) for k in [13,14,5,6,8,9]])
write('thermal_cases',['failed','live']+names[3:],grid)
print(len(grid),'checked')
