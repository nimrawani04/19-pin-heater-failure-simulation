"""Which way do the spacer wires turn on the ENEA sensor map? Run python wire_direction.py (about three minutes).

Uses only the open ADP10 and ADP06 steady states. Marches 42 subchannels up the
bundle with the wire position resolved, then fits wire angle and direction to
the thermocouples. Pin powers may vary (prior spread 2 %) so that uneven pins
are not mistaken for a wire effect. This is an analysis tool, not part of the
loop model: the interior cross flow is a uniform rotating velocity.
"""
import csv
import math
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT=Path(__file__).resolve().parent.parent/'nacie_python'
sys.path.insert(0,str(ROOT))
from nacie import XY, CP

GAP,WALL_GAP=1.85e-3,1.845e-3   # m, pin to pin and pin to wrapper
AREA={'t':12.5e-6,'e':24.96e-6,'c':9.12e-6}   # m2, interior, edge and corner channel
SPEED={'t':1.,'e':1.134,'c':.952}   # hydraulic-diameter estimate of the flow split
FILM=.003836
DEPTH=math.log(3.275/3.07)/(2*math.pi*19)
TC={int(r['tc']):r for r in csv.DictReader((ROOT/'reference/enea_thermocouples.csv').open())}
# flow kg/s, active inlet C, active heat W, heated pins, Nusselt number, mixing coefficient, weight C
CASES={('ADP10','on'):(2.56,231.3,27100,range(1,20),5.0,.0183,2.),('ADP10','off'):(1.31,219.4,27000,range(1,20),4.4,.017,2.5),
       ('ADP06','on'):(2.66,234.6,26800,range(1,8),5.0,.0183,5.),('ADP06','off'):(1.33,221.3,25400,range(1,8),4.4,.017,6.)}
DZ=.006
# conduction W/(m K), cross flow and edge flow relative to axial speed, wire angle: clockwise fit with
# the edge flow held at the published 0.135. Used with turn -1 for the second ADP07 prediction.
BEST=(25.,.06,.135,208.)

near=lambda a,b:abs(math.dist(XY[a],XY[b])-8.4)<.05
angle=lambda a,b:math.degrees(math.atan2(b[1]-a[1],b[0]-a[0]))%360
cosd=lambda a:math.cos(math.radians(a))


def channels():
    outer=[i for i in range(19) if math.hypot(*XY[i])>13]
    ch=[('t',(a,b,c)) for a in range(19) for b in range(a+1,19) for c in range(b+1,19) if near(a,b) and near(b,c) and near(a,c)]
    for side in range(30,390,60):
        u=(cosd(side),cosd(side-90))
        row=sorted((i for i in outer if XY[i][0]*u[0]+XY[i][1]*u[1]>14),key=lambda i:XY[i][1]*u[0]-XY[i][0]*u[1])
        ch+=[('e',(row[0],row[1],side)),('e',(row[1],row[2],side))]
    ch+=[('c',(i,)) for i in outer if math.hypot(*XY[i])>16.5]
    return ch


CH=channels()
assert [sum(k==t for k,_ in CH) for t in 'tec']==[24,12,6]


def middle(kind,v):
    if kind=='c':
        r=math.hypot(*XY[v[0]])
        return tuple(x*(1+4.7/r) for x in XY[v[0]])
    pins=v[:2] if kind=='e' else v
    x,y=(sum(XY[i][d] for i in pins)/len(pins) for d in (0,1))
    return (x+3.2*cosd(v[2]),y+3.2*cosd(v[2]-90)) if kind=='e' else (x,y)


def links():
    """(i, j, direction i to j, gap width, outward side of a wrapper gap or None)"""
    mid=[middle(*c) for c in CH]
    out=[]
    for i,(k,v) in enumerate(CH):
        for j,(l,w) in enumerate(CH):
            if j<=i: continue
            if k=='t' and l=='t' and len(set(v)&set(w))==2: out.append((i,j,angle(mid[i],mid[j]),GAP,None))
            if k=='t' and l=='e' and set(w[:2])<=set(v): out.append((i,j,w[2],GAP,None))
            if k=='e' and l=='e' and v[2]==w[2] and set(v[:2])&set(w[:2]): out.append((i,j,angle(mid[i],mid[j]),WALL_GAP,v[2]))
            if k=='e' and l=='c' and w[0] in v[:2]: out.append((i,j,angle(mid[i],XY[w[0]]),WALL_GAP,v[2]))
    return out


LINK=links()
HEAT=[[(i,1/6) for i in v] if k!='e' else [(i,.25) for i in v[:2]] for k,v in CH]
assert all(abs(sum(f for h in HEAT for i,f in h if i==p)-1)<1e-9 for p in range(19))
find=lambda *pins:next(i for i,(k,v) in enumerate(CH) if set(v[:2] if k=='e' else v)=={p-1 for p in pins})
FACES={'S2':[find(1,2,7)],'S5':[find(1,4,5)],'S22':[find(5,6,16)],'S26':[find(18,19)],'S33':[find(9,10),find(9)],
       'S1-2-3':[find(1,2,3)],'S5-14-15':[find(5,14,15)]}


def march(m,inlet,heat,heated,beta,par,turn):
    """Channel temperatures up the heated length. turn is +1 for anticlockwise with height, -1 for clockwise."""
    conduction,cross,swirl,start=par
    flux=m/sum(AREA[k] for k,_ in CH)
    share=[AREA[k]*SPEED[k] for k,_ in CH]
    G=[m*s/sum(share) for s in share]
    q=[sum(f*heat/len(heated)/.6 for i,f in h if i+1 in heated) for h in HEAT]
    T=[inlet]*len(CH)
    out=[]
    for n in range(round(.6/DZ)+1):
        out.append(T)
        wire=start+turn*(n*DZ-.038)/.262*360
        dT=q[:]   # shortcut: channel flows held constant, revisit if cross flow exceeds 0.1
        for i,j,way,width,side in LINK:
            if side is None:
                flow=cross*flux*width*cosd(wire+turn*90-way)
            else:   # weakest where the wire touches the wrapper, strongest opposite
                flow=(1 if (way-side)%360<180 else -1)*turn*swirl*flux*width*(1-.75*cosd(side-wire))
            ex=beta*flux*width*CP+conduction*(1 if side is None else .6)
            dT[i]+=(ex+max(0.,-flow)*CP)*(T[j]-T[i])
            dT[j]+=(ex+max(0.,flow)*CP)*(T[i]-T[j])
        T=[t+DZ*d/(g*CP) for t,d,g in zip(T,dT,G)]
    return out


def solve(A,b):
    n=len(b)
    M=[row[:]+[x] for row,x in zip(A,b)]
    for i in range(n):
        p=max(range(i,n),key=lambda r:abs(M[r][i]))
        M[i],M[p]=M[p],M[i]
        for r in range(n):
            if r!=i:
                f=M[r][i]/M[i][i]
                M[r]=[a-f*c for a,c in zip(M[r],M[i])]
    return [M[i][n]/M[i][i] for i in range(n)]


def read(T,r):
    """Channel temperature at a thermocouple."""
    x=float(r['z_m'])/DZ
    n=min(int(x),len(T)-2)
    return sum(T[n][c]*(1-x+n)+T[n+1][c]*(x-n) for c in FACES[r['faces']])/len(FACES[r['faces']])


def film(r,fluid,heat,heated,nu):
    """Rise from channel to thermocouple caused by the heat of its own pin."""
    if not r['pin'] or int(r['pin']) not in heated: return 0.
    K=fluid+273.15
    return heat/len(heated)/.6*(FILM/(math.pi*.00655*nu*(3.284+.01617*K-2.305e-6*K*K))+DEPTH)


def plotted(m,inlet,heat,heated,nu,beta,par=BEST,turn=-1):
    """All thermocouples as ENEA would plot them."""
    T=march(m,inlet,heat,heated,beta,par,turn)
    return {tc:read(T,r)+film(r,read(T,r),heat,heated,nu)-(heat/19/.6*DEPTH if r['pin'] else 0.) for tc,r in TC.items()}


def misfit(par,turn,skip,prior=.02):
    """Weighted squared error after the best pin powers, which enter linearly."""
    if min(par[:3])<0 or par[1]>.25 or par[2]>.4: return 1e9
    X,Y=[],[]
    for (test,state),(m,inlet,heat,heated,nu,beta,weight) in CASES.items():
        heated=set(heated)
        base=march(m,inlet,heat,heated,beta,par,turn)
        one={p:march(m,0.,heat/len(heated),{p},beta,par,turn) for p in heated}
        for tc,r in TC.items():
            if not r[f'{test}_{state}'] or skip(test,state,tc): continue
            fluid=read(base,r)
            rise=film(r,fluid,heat,heated,nu)
            row=[0.]*19
            for p,T in one.items(): row[p-1]=read(T,r)
            if rise: row[int(r['pin'])-1]+=rise
            uniform=heat/19/.6*DEPTH if r['pin'] else 0.
            X.append([a/weight for a in row])
            Y.append((float(r[f'{test}_{state}'])-fluid-rise+uniform)/weight)
    A=[[sum(x[a]*x[b] for x in X)+(a==b)/prior**2 for b in range(19)] for a in range(19)]
    d=solve(A,[sum(x[a]*y for x,y in zip(X,Y)) for a in range(19)])
    return sum((y-sum(a*b for a,b in zip(x,d)))**2 for x,y in zip(X,Y))+sum((a/prior)**2 for a in d)


def minimise(f,x0,step,rounds=55):
    """Nelder-Mead simplex search."""
    S=[(f(x),x) for x in [x0]+[[a+(s if i==j else 0) for j,a in enumerate(x0)] for i,s in enumerate(step)]]
    for _ in range(rounds):
        S.sort(key=lambda t:t[0])
        worst=S[-1][1]
        c=[sum(s[1][i] for s in S[:-1])/len(worst) for i in range(len(worst))]
        move=lambda k:[a+k*(a-z) for a,z in zip(c,worst)]
        new=min(((f(move(k)),move(k)) for k in (1.,2.,-.5)),key=lambda t:t[0])
        if new[0]<S[-1][0]: S[-1]=new
        else: S=S[:1]+[(f(y),y) for y in ([(a+b)/2 for a,b in zip(S[0][1],s[1])] for s in S[1:])]
    return min(S,key=lambda t:t[0])


SUBSETS={'all sensors':lambda t,s,n:False,'only ADP06':lambda t,s,n:t!='ADP06','only ADP10':lambda t,s,n:t!='ADP10',
         'gas on only':lambda t,s,n:s!='on','gas off only':lambda t,s,n:s!='off','without pin 3':lambda t,s,n:n>54,
         'only pin 3':lambda t,s,n:n<55,'coolant only':lambda t,s,n:n>15,'only planes B and C':lambda t,s,n:n<6 or 15<n<29}


def job(a):
    name,turn=a
    return min((minimise(lambda x:misfit(x,turn,SUBSETS[name]),[27.,.05,.05,p],[8.,.03,.04,25.]) for p in (160.,220.)),key=lambda t:t[0])


if __name__=='__main__':
    tasks=[(n,t) for n in SUBSETS for t in (1,-1)]
    with ProcessPoolExecutor(10) as pool: best=dict(zip(tasks,pool.map(job,tasks)))
    print(f"{'data used':22}{'anticlockwise':>14}{'clockwise':>11}   wire angle at the sensor planes (0 = right, 180 = left)")
    for n in SUBSETS:
        a,c=best[n,1],best[n,-1]
        print(f'{n:22}{a[0]:14.0f}{c[0]:11.0f}   {a[1][3]%360:.0f} / {c[1][3]%360:.0f}')
    assert best['all sensors',-1][0]<best['all sensors',1][0]
    print('Lower is better. Clockwise with height fits better on the ENEA sensor map.')
