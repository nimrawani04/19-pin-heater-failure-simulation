"""Read the included OpenModelica Web binary, check conservation and export CSV files."""
import math,struct,csv
from pathlib import Path
d=Path('Coupled19_res.arrow').read_bytes()
assert len(d)==1048760 and b'GAGBHAHBIAIBKAKBOutAOutBPAPBQAQBRARBVBpinApinB' in d
cols='t BA BB MA MB TA TB dBA dBB dMA dMB dTA dTB GA GB HA HB IA IB KA KB OutA OutB PA PB QA QB RA RB VB pinA pinB'.split()
rows=[]
for start,n in [(9624,1024),(273880,1024),(538136,1024),(802392,950)]:
    assert struct.unpack_from('<q',d,start+88)[0]==n
    stride=(8*n+63)//64*64
    rows.extend(dict(zip(cols,r)) for r in zip(*(struct.unpack_from(f'<{n}d',d,start+1856+i*stride) for i in range(32))))
cp=27100/(2.56*72)
cell=math.sqrt(3)/2*(1.28*.00655)**2-math.pi*.00655**2/4
C=19*cell*.6*(11096-1.3236*549.15)*cp
err=[]
for r in rows:
    r['VA']=rows[0]['VB']
    r['failed']=19-round(r['IA']/r['pinA']) if r['pinA'] else 19
    for m in 'AB':
        def v(k):return r[k+m]
        assert math.isclose(v('V')*v('I'),1000*v('P'),abs_tol=1e-6)
        assert math.isclose(v('pin')**2*(19-r['failed'])*v('R'),1000*v('P'),abs_tol=1e-5)
        err.append(abs(900*v('P')-1000*v('Q')-19*80*v('dM')-C*v('dB')))
assert max(err)<1e-4
cases=[min(rows,key=lambda r:abs(r['t']-(40*f+39.8))) for f in range(20)]
for f,r in enumerate(cases):
    assert r['failed']==f
    if f in (0,1,5,12,16,17,18,19):
        print(f,*[round(r[k],4) for k in 'TA TB RA RB VA VB IA IB PA PB QA QB OutA OutB'.split()])
print('Maximum balance residual W',max(err),'max sampled end slope K/s',max(abs(r[k]) for r in cases for k in ['dTA','dTB','dBA','dBB']),'fluid J/K',C)
for name,values in [('trace',rows),('cases',cases)]:
    with open('coupled_'+name+'.csv','w',newline='') as out:
        w=csv.DictWriter(out,fieldnames=['failed','t','TA','TB','OutA','OutB','RA','RB','VA','VB','IA','IB','PA','PB','QA','QB','pinA','pinB','HA','HB','MA','MB','BA','BB','GA','GB','dTA','dTB','dMA','dMB','dBA','dBB'],extrasaction='ignore')
        w.writeheader()
        w.writerows(values)
