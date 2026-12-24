"""54-channel NACIE-UP bundle with wire-driven sideways flow, in the loop of loop.py.

Channels follow ENEA's numbering S1-S54 (ADPFISS-LP2-108, Fig. 8). Each has its
own liquid temperature at every height. A pin slice has one metal temperature
and heats its six channels evenly around its surface. loop.py is unchanged
because the locked ADP07 prediction depends on it.
Run python channels.py to compare with the thermocouples.
"""
import csv
import math
from concurrent.futures import ProcessPoolExecutor
from unittest import mock
import compare_tc
import loop
from loop import (AMBIENT, BUOY, CP, DIAMETER, INERTIA, LENGTH, LOSS, MASS_COLD, MASS_HOT,
                  MASS_HX, MASS_TOP, OBS, POWER, SWIRL, WALL_GAP, WATER_IN, WATER_MASS, WATER_RATE, AxialBundle, Loop)
from nacie import XY

PITCH,PIN,WIRE,APOTHEM=8.4,6.55,1.75,19.674   # mm
CAPACITY=70.          # J/K per pin at 330 C, from its layers (research/PIN_DATA.md)
WRAPPER_OUT=60.       # mm, steel around the bundle, bored from solid (IAEA profile LFR-46, ENEA PAR2014/218)
STEEL=(7740.,518.,19.)   # kg/m3, J/(kg K), W/(m K) at 300 C (ANSELMUS D2.1, Table 16)
GAS_DECAY=40.         # s, gas-lift rundown, fitted to ADP06 and ADP10 peak times with the wrapper included
BETA=.018             # flow-driven mixing between channels, Cheng-Todreas
CONDUCTION=21.3       # W/(m K) between channels, fitted to ADP06 and ADP10
CROSS=.065            # sideways / upward speed between pins, fitted
ANGLE=201.            # wire direction at the sensor planes, degrees from +x, fitted
TURN=-1               # wires turn clockwise with height on the ENEA map
LEAD=.262             # m, height of one wire turn


def geometry():
    """Channel outlines: triangles between pins, and wedges from the outer pins to the wall."""
    near=lambda a,b:abs(math.dist(XY[a],XY[b])-PITCH)<.05
    shapes=[]   # pins touched, corner points
    for a in range(19):
        for b in range(a+1,19):
            for c in range(b+1,19):
                if near(a,b) and near(b,c) and near(a,c):
                    shapes.append(((a,b,c),[XY[a],XY[b],XY[c]]))
    side=2*APOTHEM/math.sqrt(3)
    for way in range(30,390,60):
        n=(math.cos(math.radians(way)),math.sin(math.radians(way)))
        t=(-n[1],n[0])
        wall=lambda s:(APOTHEM*n[0]+s*t[0],APOTHEM*n[1]+s*t[1])
        row=sorted((i for i in range(19) if XY[i][0]*n[0]+XY[i][1]*n[1]>14),key=lambda i:XY[i][0]*t[0]+XY[i][1]*t[1])
        a,b,c=row
        left,right=wall(-PITCH/2),wall(PITCH/2)
        shapes+=[((a,),[XY[a],wall(-side/2),left]),((a,b),[XY[a],XY[b],left]),((b,),[XY[b],left,right]),
                 ((b,c),[XY[b],XY[c],right]),((c,),[XY[c],right,wall(side/2)])]
    out=[]
    for pins,points in shapes:
        x,y=(sum(p[d] for p in points)/3 for d in (0,1))
        area=abs((points[1][0]-points[0][0])*(points[2][1]-points[0][1])-(points[2][0]-points[0][0])*(points[1][1]-points[0][1]))/2
        share={}
        for p in pins:
            u,v=([q[d]-XY[p][d] for d in (0,1)] for q in points if q!=XY[p])
            share[p]=math.acos((u[0]*v[0]+u[1]*v[1])/math.hypot(*u)/math.hypot(*v))/(2*math.pi)
        free=area-sum(share.values())*math.pi/4*(PIN**2+WIRE**2)   # wire area averaged over a turn
        rank=0 if 0 in pins else 1 if len(pins)==3 else 2
        out.append((rank,(270.01-math.degrees(math.atan2(y,x)))%360,points,(x,y),free*1e-6,share))
    return sorted(out,key=lambda c:c[:2])


CHANNELS=geometry()
AREA=[c[4] for c in CHANNELS]
# Equal speed everywhere. The published split (0.90 inside, 1.12 at the edge) fits ADP10 and ADP06 worse.
SHARE=[a/sum(AREA) for a in AREA]
TOUCH=[[(i,c[5][p]) for i,c in enumerate(CHANNELS) if p in c[5]] for p in range(19)]


COOLING=[[x for pair in row for x in pair] for row in TOUCH]   # channel, share, six times
HEATING=[[x for pair in [(p,f) for p,row in enumerate(TOUCH) for c,f in row if c==i]+[(0,0.)]*(3-len(ch[5])) for x in pair]
         for i,ch in enumerate(CHANNELS)]   # pin, share, three times


# Wrapper behind each wall channel: the share of the inner wall it covers, by corner wedge or straight piece.
WETTED=[0.]*24+[next((math.dist(p,q) for p in c[2] for q in c[2] if p!=q and p not in XY and q not in XY),0.)*1e-3 for c in CHANNELS[24:]]
STEEL_AREA=(math.pi/4*WRAPPER_OUT**2-2*math.sqrt(3)*APOTHEM**2)*1e-6
DEPTH=STEEL_AREA/sum(WETTED)   # m, mean wrapper thickness


def links():
    """Neighbouring channels: i, j, gap width m, unit direction i to j, True between two wall channels."""
    out=[]
    same=lambda p,q:math.dist(p,q)<1e-6
    for i,a in enumerate(CHANNELS):
        for j in range(i+1,54):
            b=CHANNELS[j]
            edge=[p for p in a[2] if any(same(p,q) for q in b[2])]
            if len(edge)!=2: continue
            solid=sum(any(same(p,q) for q in XY) for p in edge)
            d=(b[3][0]-a[3][0],b[3][1]-a[3][1])
            t=(edge[1][0]-edge[0][0],edge[1][1]-edge[0][1])
            n=(t[1]/math.hypot(*t),-t[0]/math.hypot(*t))
            if n[0]*d[0]+n[1]*d[1]<0: n=(-n[0],-n[1])
            out.append((i,j,(math.dist(*edge)-solid*PIN/2)*1e-3,n,solid==1))
    return out


LINKS=links()


def wire_flows(cells):
    """Sideways flow through every link per metre of height, for unit upward mass flux, m.

    Between pins the liquid follows the wires as one velocity that turns with
    height. Along the wall it closes the balance of every channel, which makes
    it weakest beside the wires, on top of a steady edge flow.
    """
    out=[]
    at={(i,j):k for k,(i,j,*_) in enumerate(LINKS)}
    for cell in range(cells):
        half=180*LENGTH/cells/LEAD
        wire=ANGLE+TURN*360*((cell+.5)*LENGTH/cells-.038)/LEAD
        mean=CROSS*math.sin(math.radians(half))/math.radians(half)   # average over the cell height
        way=math.radians(wire+90*TURN)
        flow=[0. if wall else mean*w*(math.cos(way)*n[0]+math.sin(way)*n[1]) for _,_,w,n,wall in LINKS]
        gain=[0.]*54
        for (i,j,*_),f in zip(LINKS,flow):
            gain[i]-=f
            gain[j]+=f
        run,around=0.,[]
        for k in range(24,54):   # channels are numbered clockwise
            run+=gain[k]
            around.append(run)   # clockwise flow leaving channel k
        level=-TURN*SWIRL*WALL_GAP-sum(around)/30
        for k,f in zip(range(24,54),around):
            n=k+1 if k<53 else 24
            if k<n: flow[at[k,n]]=f+level
            else: flow[at[n,k]]=-f-level
        out.append(flow)
    return out


class ChannelLoop(Loop):
    """The loop of loop.py around the 54-channel bundle."""
    def __init__(self,mixing=None,replay=False,cells=12):
        super().__init__(loop.MIXING,replay,cells)
        self.bundle=AxialBundle(cells,capacity=CAPACITY,target=POWER[self.test])
        self.y=[290.]*(19*cells)+[275.]*(54*cells)
        self.wrapper=[275.]*(54*cells)
        # Per level and channel, for unit upward flux: neighbour and flow received from it, three times.
        self.taking=[]
        for flows in wire_flows(cells):
            take=[[] for _ in range(54)]
            for (i,j,w,_,_),f in zip(LINKS,flows):
                take[i].append((j,BETA*w+max(0.,-f)))
                take[j].append((i,BETA*w+max(0.,f)))
            self.taking.append([[x for pair in row+[(i,0.)]*(3-len(row)) for x in pair] for i,row in enumerate(take)])

    def at(self,pin,z):
        """Wall and mean surrounding coolant temperature of a pin (0-18) at height z in metres."""
        fluid=sum(f*self.channel(c,z) for c,f in TOUCH[pin])
        return fluid+self.film(pin,z),fluid

    def channel(self,c,z):
        """Liquid temperature of channel c (0-53). Cells hold the value at their upper face."""
        cells=self.bundle.cells
        x=z/self.bundle.dz
        k=min(int(x),cells-1)
        level=lambda k:self.inlet if k<0 else self.y[19*cells+54*k+c]
        return level(k-1)+(x-k)*(level(k)-level(k-1))

    def film(self,pin,z):
        """Pin surface minus surrounding liquid, C."""
        cells=self.bundle.cells
        gap=[self.y[pin*cells+k]-sum(f*self.y[19*cells+54*k+c] for c,f in TOUCH[pin]) for k in range(cells)]
        x=z/self.bundle.dz-1
        if x<=0: return gap[0]
        k=min(int(x),cells-2)
        return gap[k]+(x-k)*(gap[k+1]-gap[k])

    def step(self,t,h,opened,regulate):
        # shortcut: the loop part repeats loop.Loop.step, merge them once ADP07 is scored and loop.py may change
        m,y,b,cells=self.m,self.y,self.bundle,self.bundle.cells
        v,amps,_,s=b.circuit(y,opened,regulate)
        watts=v*sum(amps)
        on,off=OBS[self.test]
        w=max(0.,min(1.,(m-off[0])/(on[0]-off[0])))
        heat,pre,meter=(lo+w*(hi-lo) for hi,lo in zip(on[2:],off[2:]))
        eta=1000*heat/POWER[self.test]
        pre*=watts/POWER[self.test]
        c=m*CP
        tin=self.cold+(pre+meter)/c
        self.inlet=tin
        size=19*cells
        flux=m/sum(AREA)*CP*b.dz
        conduct=CONDUCTION*b.dz
        cap=[10370*a*b.dz*CP for a in AREA]
        adv=[c*g for g in SHARE]
        film=(.88+.12*w)*5*math.pi*.00655*b.dz/DIAMETER
        wet=[x*b.dz/(DIAMETER/(5*12.)+DEPTH/3/STEEL[2]) for x in WETTED]
        fastest=max((adv[i]+flux*(row[1]+row[3]+row[5])+3*conduct+film*7.5+wet[i])/cap[i] for level in self.taking for i,row in enumerate(level))
        n=max(1,math.ceil(h*fastest/.95))
        d=h/n
        # The wrapper follows its channel through the liquid film and a third of its own thickness.
        # shortcut: no conduction around or along the wrapper, revisit for one-sided heating if ADP07 fails
        steel=[STEEL_AREA*x/sum(WETTED)*b.dz*STEEL[0]*STEEL[1] or 1. for x in WETTED]
        wrapper=self.wrapper
        channels=[(adv[i],d/cap[i],*HEATING[i]) for i in range(54)]
        joule=[eta*amp**2/cells for amp in amps]
        warm=d/b.wall_cap
        out=0.
        start=y
        for _ in range(n):
            walls,liquid=[0.]*size,[]
            below=[tin]*54
            for k,level in enumerate(self.taking):
                here=y[size+54*k:size+54*k+54]
                q=[]
                for p,(i1,f1,i2,f2,i3,f3,i4,f4,i5,f5,i6,f6) in enumerate(COOLING):
                    fluid=f1*here[i1]+f2*here[i2]+f3*here[i3]+f4*here[i4]+f5*here[i5]+f6*here[i6]
                    K=fluid+273.15
                    j=p*cells+k
                    q.append(film*(3.284+.01617*K-2.305e-6*K*K)*(y[j]-fluid))
                    walls[j]=y[j]+warm*(joule[p]*s[j]-q[p])
                skin=wrapper[54*k:54*k+54]
                soak=[a*(T-u) for a,T,u in zip(wet,here,skin)]
                wrapper=wrapper[:54*k]+[u+d*x/m for u,x,m in zip(skin,soak,steel)]+wrapper[54*k+54:]
                liquid+=[T+r*(a*(u-T)+flux*(g1*(here[j1]-T)+g2*(here[j2]-T)+g3*(here[j3]-T))
                              +conduct*(here[j1]+here[j2]+here[j3]-3*T)+q[p1]*e1+q[p2]*e2+q[p3]*e3-lost)
                         for T,u,(a,r,p1,e1,p2,e2,p3,e3),(j1,g1,j2,g2,j3,g3),lost in zip(here,below,channels,level,soak)]
                below=here
            out+=sum(g*T for g,T in zip(SHARE,below))/n
            y=walls+liquid
        gained=b.wall_cap*(sum(y[:size])-sum(start[:size]))+sum(
            cap[i]*(sum(y[size+i::54])-sum(start[size+i::54])) for i in range(54))+sum(
            x*(sum(wrapper[i::54])-sum(self.wrapper[i::54])) for i,x in enumerate(steel))
        self.wrapper=wrapper
        ua=self.u*(m/2.56)**self.u_exp
        q1,q2=ua*(self.h1-self.w1),ua*(self.h2-self.w2)
        loss=LOSS*(self.hot-AMBIENT)
        rejected=WATER_RATE*(self.w1-WATER_IN)
        rates=(c*(out-self.hot)-loss,c*(self.hot-self.top),c*(self.top-self.h1)-q1,c*(self.h1-self.h2)-q2,
               c*(self.h2-self.cold),q1+WATER_RATE*(self.w2-self.w1),q2+WATER_RATE*(WATER_IN-self.w2))
        error=gained/h+sum(rates)-(eta*watts+pre+meter-loss-rejected)
        self.max_error=max(self.max_error,abs(error))
        if not abs(error)<.001: raise ArithmeticError('Energy balance failed. Check time step and inputs.')
        if min(y)<135 or max(y)>1300: raise ArithmeticError('Temperature outside supported numerical domain.')
        head=self.lift*max(0.,min(1.,1-t/GAS_DECAY))
        pred=m+h*(BUOY*(self.hot-self.cold)+head)/INERTIA
        if pred<=0: raise ArithmeticError('Flow reversal outside model scope')
        self.m=2*pred/(1+math.sqrt(1+4*h*self.drag*pred/INERTIA))
        for name,q,mass in zip(('hot','top','h1','h2','cold'),rates,(MASS_HOT,MASS_TOP,MASS_HX,MASS_HX,MASS_COLD)):
            setattr(self,name,getattr(self,name)+h*q/(mass*CP))
        self.w1+=h*rates[5]/(WATER_MASS*4380)
        self.w2+=h*rates[6]/(WATER_MASS*4380)
        self.y=y
        return (t,10*max(0.,min(1.,1-t)),m,tin,out,out-tin,v,sum(amps),watts/1000,eta*watts/1000,pre/1000,meter/1000,
                (q1+q2)/1000,rejected/1000,loss/1000,gained/h/1000,error)


SENSOR={'S2':1,'S5':4,'S22':21,'S26':25,'S33':32,'S1-2-3':2,'S5-14-15':19}


def readings(sim,heat,heated):
    """All 67 thermocouples as ENEA would plot them. Sensors sit in, or face, a real channel."""
    out={}
    for tc,r in compare_tc.TC.items():
        z=float(r['z_m'])
        out[tc]=sim.channel(SENSOR[r['faces']],z)
        if r['pin']:
            p=int(r['pin'])
            out[tc]+=sim.film(p-1,z)+((heat/len(heated) if p in heated else 0.)-heat/19)/LENGTH*compare_tc.DEPTH
    return out


def simulate(test,cells=12):
    """The same test sequence as compare_tc.simulate, with this model."""
    with mock.patch.multiple(compare_tc,Loop=ChannelLoop,readings=readings):
        return compare_tc.history(test,cells)


if __name__=='__main__':
    from pathlib import Path
    from compare_tc import TC, measured, rms
    with ProcessPoolExecutor(4) as pool:
        both={m:dict(zip(('ADP10','ADP06'),pool.map(f,('ADP10','ADP06')))) for m,f in (('54 channels',simulate),('19 cells',compare_tc.simulate))}
    with (Path(__file__).parent/'loop_results/channel_check.csv').open('w',newline='') as f:
        w=csv.writer(f)
        w.writerow('test state tc kind pin faces z_m measured_C channels_C cells_C'.split())
        for test in ('ADP10','ADP06'):
            for state in ('on','peak','off'):
                real=measured(test,state)
                w.writerows([test,state,tc,*(TC[tc][k] for k in ('kind','pin','faces','z_m')),v,
                             *(round(both[m][test][state][tc],1) for m in both)] for tc,v in real.items())
                print(test,state,'; '.join(f"{m}: RMS {rms(d):.1f}, mean {sum(map(abs,d))/len(d):.1f}, largest {max(map(abs,d)):.0f} C"
                      for m in both for d in [[both[m][test][state][tc]-v for tc,v in real.items()]]))
            print(test,'hottest sensor',{m:round(max(both[m][test]['peak'].values())) for m in both},'measured',max(measured(test,'peak').values()))
