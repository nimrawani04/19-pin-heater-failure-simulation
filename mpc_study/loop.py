"""Closed-loop NACIE-UP reduced-order model. Requires nacie.py only.
Run python loop.py to reproduce ADP00/06 and the fixed/compensated fault runs.
"""
import math
import argparse
import csv
from pathlib import Path
from nacie import Bundle, CP, AREA, ETA, XY, resistance

WATER_IN = 170.0     # degC, prescribed pressurized-water boundary (16 bar)
WATER_RATE = 10/3600*900*4380   # W/K, assumed liquid density and cp
HEIGHT = 5.5          # Fig. 1
BUOY = 9.81*HEIGHT*1.3236  # Pa/K from linear LBE density
LOSS = 10.0          # assumed primary hot-leg loss coefficient W/K
AMBIENT = 25.
MASS_HOT, MASS_COLD, MASS_HX = 150., 150., 45.  # kg LBE, HX per stage
WATER_MASS = 8.       # kg per stage
INERTIA = 6500.       # effective loop length/section, 1/m
GAS_DECAY = 20.       # effective lift-head rundown in seconds
# Flow, active rise, active power, pre-active power, thermal flowmeter power.
# Marinari et al. Tables 2 and 3. Only ADP00 is used for calibration.
OBS = {'ADP00':[(2.56,72.,27.1,2236,1915),(1.31,140.6,27.,2339,1644)],
       'ADP06':[(2.66,68.4,26.8,2508,1933),(1.33,130.1,25.4,2675,1652)]}


LENGTH = 0.6          # active length, m
SECTIONS = (0.038, 0.300, 0.562)  # thermocouple planes A, B, C, m
MIXING = 0.05         # default for Loop(), as used by sweep.py and refine.py


class AxialBundle(Bundle):
    """Bundle with any number of axial cells. Three cells reproduce nacie.py.

    mixing stays defined per 0.2 m of length, so its value does not depend on
    the number of cells.
    """
    def __init__(self, cells=3, **kw):
        super().__init__(**kw)
        self.cells=cells
        self.size=19*cells
        self.dz=LENGTH/cells
        self.starts=range(0,self.size,cells)
        scale=3/cells
        self.wall_cap*=scale
        self.mix*=scale
        self.fluid_cap=[c*scale for c in self.fluid_cap]
        self.near=[[self.size+cells*j+z for j,p in enumerate(XY) if 0<math.dist(q,p)<8.41]
                   for q in XY for z in range(cells)]

    def circuit(self, state, opened, compensate):
        s=[resistance(t) for t in state[:self.size]]
        r=[sum(s[k:k+self.cells])/self.cells for k in self.starts]
        g=[0.0 if i in opened else 1/x for i,x in enumerate(r,1)]
        v=self.voltage
        if compensate:
            total,largest=sum(g),max(g)
            v=min(math.sqrt(self.target/total),100.,2900/total,
                  152/largest,math.sqrt(12350/largest)) if total else 0.
        return v,[v*x for x in g],r,s


def calibrate():
    # Infer a per-stage conductance for two equal mixed HX cells, counterflow.
    # Cold targets approximate TP106 from Fig. 5. One hot-leg tank loses heat.
    results=[]
    for (m,_,_,pre,meter),cold in zip(OBS['ADP00'],(220.,200.)):
        c=m*CP
        hot=(c*cold+30000*ETA+pre+meter+LOSS*AMBIENT)/(c+LOSS)
        q=c*(hot-cold)
        # Steady HX: final primary cell sees water entering at WATER_IN.
        lo,hi=0.,2000.
        for _ in range(60):
            u=(lo+hi)/2
            last=u*(cold-WATER_IN)/(1+u/WATER_RATE)
            mid=cold+last/c
            first=u*(mid-WATER_IN-q/WATER_RATE)
            if first+last>q: hi=u
            else: lo=u
        results.append((hot-cold,u))
    drag=BUOY*results[1][0]/1.31**2
    lift=drag*2.56**2-BUOY*results[0][0]
    exponent=math.log(results[0][1]/results[1][1])/math.log(2.56/1.31)
    return drag,lift,results[0][1],exponent


DRAG,LIFT,U_FORCED,U_EXP=calibrate()


class Loop:
    def __init__(self,mixing=MIXING,replay=False,cells=3):
        self.replay=replay
        self.bundle=AxialBundle(cells,mixing=mixing)
        self.y=[290.]*self.bundle.size+[275.]*self.bundle.size
        self.inlet=240.
        self.m=2.56
        self.hot,self.h1,self.h2,self.cold=298.,250.,220.,220.
        self.w1,self.w2=172.5,171.
        self.max_error=0.

    def max_step(self,flow=2.8):
        """Largest stable explicit step (s) with a 20% margin."""
        b=self.bundle
        ratio=flow/2.56
        return .8/max(ratio*(a+6*b.mix)/c for a,c in zip(b.adv,b.fluid_cap))

    def at(self,pin,z):
        """Wall and coolant temperature of a pin (0-18) at height z in metres.

        An upwind cell holds the coolant temperature at its downstream face,
        so values are interpolated between cell exits, starting at the inlet.
        """
        b=self.bundle
        k=pin*b.cells
        fluid=[self.inlet]+self.y[b.size+k:b.size+k+b.cells]
        excess=[w-f for w,f in zip(self.y[k:k+b.cells],fluid[1:])]
        excess=[excess[0]]+excess
        x=z/b.dz
        j=min(int(x),b.cells-1)
        x-=j
        f=fluid[j]+x*(fluid[j+1]-fluid[j])
        return f+excess[j]+x*(excess[j+1]-excess[j]),f

    def step(self,t,h,opened,regulate):
        m,y,b=self.m,self.y,self.bundle
        v,amps,_,s=b.circuit(y,opened,regulate)
        watts=v*sum(amps)
        # Preheating scales with actual electrical power. The flowmeter
        # duty and preheating fraction use only ADP00 endpoint estimates.
        w=max(0.,min(1.,(m-1.31)/(2.56-1.31)))
        pre=(2339-103*w)*watts/30000
        meter=1644+271*w
        c=m*CP
        eta=ETA
        if self.replay:
            # Use measured ADP06 endpoint heat duties only in the labelled replay.
            u=max(0.,min(1.,(m-1.33)/(2.66-1.33)))
            eta=(25.4+1.4*u)/30
            pre=(2675-167*u)*watts/30000
            meter=1652+281*u
        tin=self.cold+(pre+meter)/c
        self.inlet=tin
        size,cells=b.size,b.cells
        ratio=m/2.56
        mix=b.mix*ratio
        nu_scale=0.88+0.12*w  # Table 4/5 section B, 5.0 to 4.4
        updated=[0.]*(2*size)
        outlet=0.
        cm=b.wall_cap
        stored=0.
        for i,k in enumerate(b.starts):
            adv=b.adv[i]*ratio
            upstream=tin
            cf=b.fluid_cap[i]
            heat=eta*amps[i]**2/cells
            for j in range(k,k+cells):
                wall,fluid=y[j],y[j+size]
                K=fluid+273.15
                g=nu_scale*5*(3.284+.01617*K-2.305e-6*K*K)*math.pi*.00655*b.dz/.00533
                cross=0.
                for nb in b.near[j]:
                    cross+=y[nb]-fluid
                # Conservative IMEX update: local metal/fluid exchange
                # implicit, upstream advection and lateral mixing explicit.
                a=wall+h*heat*s[j]/cm
                z=fluid+h*(adv*(upstream-fluid)+mix*cross)/cf
                q=g*(a-z)/(1+h*g*(1/cm+1/cf))
                updated[j]=a-h*q/cm
                updated[j+size]=z+h*q/cf
                stored+=cm*(updated[j]-wall)+cf*(updated[j+size]-fluid)
                upstream=fluid
            outlet+=adv*upstream/c

        # Primary: bundle -> hot riser -> HX 1 -> HX 2 -> return leg.
        # Secondary: 170 C feed -> HX 2 -> HX 1 -> regulated boundary.
        ua=U_FORCED*ratio**U_EXP
        q1=ua*(self.h1-self.w1)
        q2=ua*(self.h2-self.w2)
        loss=LOSS*(self.hot-AMBIENT)
        rejected=WATER_RATE*(self.w1-WATER_IN)
        rates=(c*(outlet-self.hot)-loss,c*(self.hot-self.h1)-q1,
               c*(self.h1-self.h2)-q2,c*(self.h2-self.cold),
               q1+WATER_RATE*(self.w2-self.w1),q2+WATER_RATE*(WATER_IN-self.w2))
        error=stored/h+sum(rates)-(eta*watts+pre+meter-loss-rejected)
        self.max_error=max(self.max_error,abs(error))
        if not abs(error)<.001:
            raise ArithmeticError('Energy balance failed. Check time step and inputs.')
        # Positive pressure head and quadratic drag. Implicit drag integration.
        gas=10*max(0.,min(1.,1-t))
        head=LIFT*max(0.,min(1.,1-t/GAS_DECAY))
        drive=BUOY*(self.hot-self.cold)+head
        pred=m+h*drive/INERTIA
        if min(updated)<135 or max(updated)>1300:
            raise ArithmeticError("Temperature outside supported numerical domain. Reduce step or review case.")
        if pred<=0:
            raise ArithmeticError('Flow reversal outside model scope')
        next_m=2*pred/(1+math.sqrt(1+4*h*DRAG*pred/INERTIA))
        self.hot+=h*rates[0]/(MASS_HOT*CP)
        self.h1+=h*rates[1]/(MASS_HX*CP)
        self.h2+=h*rates[2]/(MASS_HX*CP)
        self.cold+=h*rates[3]/(MASS_COLD*CP)
        self.w1+=h*rates[4]/(WATER_MASS*4380)
        self.w2+=h*rates[5]/(WATER_MASS*4380)
        self.y=updated
        self.m=next_m
        return (t,gas,m,tin,outlet,outlet-tin,v,sum(amps),watts/1000,
                eta*watts/1000,pre/1000,meter/1000,(q1+q2)/1000,rejected/1000,
                loss/1000,stored/h/1000,error)


HEADER=('time_s gas_NL_min flow_kg_s active_in_C active_out_C rise_C V A '
        'electric_kW active_input_kW pre_kW meter_kW hx_kW water_removed_kW '
        'hot_loss_kW bundle_storage_kW residual_W riser_C hx_exit_C return_C '
        'water_out_C peak_wall_C peak_pin over550 live').split()


def run(name,failed,comp,out,dt,mixing,trip,cells):
    loop=Loop(mixing,name=="ADP06_replay",cells)
    if dt>loop.max_step():
        raise ValueError(f'Use --step {loop.max_step():.3f} s or less for {cells} cells')
    n=round(1/dt)
    results=[]
    states=[]
    screens=[]
    fault=name in ("fixed","compensated")
    with (out/(name+'.csv')).open('w',newline='') as f:
        writer=csv.writer(f)
        writer.writerow(HEADER)
        for it in range(-2500*n,4000*n+1):
            t=it/n
            opened=failed if not fault or t>=trip else set()
            # Paper tests maintain 30 kW. Fault cases share a healthy prehistory.
            regulate=not fault or t<trip or comp
            if it%n==0 and t>=-500:
                wall=loop.y[:19*cells]
                hot=max(range(19*cells),key=wall.__getitem__)
                extra=[loop.hot,loop.h2,loop.cold,loop.w1,wall[hot],1+hot//cells,
                       int(wall[hot]>550),19-len(opened)]
                if t in (-500,-1,0,10,20,25,30,35,40,45,50,60,80,100,200,500,1000,2000,4000,trip,trip+38):
                    v,amps,res,_=loop.bundle.circuit(loop.y,opened,regulate)
                    planes=[list(zip(*(loop.at(i,z) for z in SECTIONS))) for i in range(19)]
                    pins=[dict(i=i+1,x=XY[i][0],y=XY[i][1],off=i+1 in opened,
                               flow=loop.m*AREA[i]/sum(AREA),T=list(planes[i][0]),B=list(planes[i][1]),
                               I=amps[i],P=v*amps[i],R=res[i]) for i in range(19)]
                    screens.append(dict(f=len(opened),mode=name,t=t,V=v,power=v*sum(amps)/1000,
                                        peak=max(wall),pins=pins,outlet=sum(p['flow']*loop.y[19*cells+(i+1)*cells-1] for i,p in enumerate(pins))/loop.m))
                    states.extend([[t,i+1,int(i+1 in opened),loop.m*AREA[i]/sum(AREA),
                                    *planes[i][0],*planes[i][1]] for i in range(19)])
            row=loop.step(t,dt,opened,regulate)
            if it%n==0 and t>=-500:
                record=list(row)+extra
                writer.writerow(record)
                results.append(record)
    with (out/(name+'_pins.csv')).open('w',newline='') as f:
        writer=csv.writer(f)
        writer.writerow('time_s pin open flow_kg_s wall_A_C wall_B_C wall_C_C coolant_A_C coolant_B_C coolant_C_C'.split())
        writer.writerows(states)
    print(name,'flow, rise, active outlet, wall max at -1 s and 4000 s:',
          [[round(r[j],2) for j in (2,5,4,21)] for r in [results[499],results[-1]]],
          'max active outlet',round(max(r[4] for r in results),2),
          'max residual W',loop.max_error,flush=True)
    return results,screens


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out',type=Path,default=Path('loop_results'))
    p.add_argument('--pins',default='8,9,10,11,12',help='Additional experimental fault scenarios only')
    p.add_argument('--trip',type=int,default=-200,help='Time of simultaneous pin opens relative to gas shutdown')
    p.add_argument('--step',type=float,choices=[.2,.1,.05,.025],default=.05)
    p.add_argument('--cells',type=int,default=12,help='Axial cells per pin')
    p.add_argument('--mixing',type=float,default=.2,help='Neighbour exchange fraction per 0.2 m, fitted to ADP06 pin 3')
    args=p.parse_args()
    try:
        opened=set(map(int,args.pins.split(',')))
    except ValueError:
        p.error('Use comma-separated pin IDs')
    if not opened<=set(range(1,20)) or not -500<=args.trip<=3962 or not 0<=args.mixing<=.5 or not 1<=args.cells<=30:
        p.error('Pins 1..19, trip -500..3962 and mixing 0..0.5, cells 1..30 required')
    out=args.out
    out.mkdir(exist_ok=True,parents=True)
    runs={}
    views={}
    for name,failed,comp in [('ADP00',set(),True),('ADP06',set(range(8,20)),True),
                             ('ADP06_replay',set(range(8,20)),True),('fixed',opened,False),('compensated',opened,True)]:
        runs[name],views[name]=run(name,failed,comp,out,args.step,args.mixing,args.trip,args.cells)
    with (out/'paper_check.csv').open('w',newline='') as f:
        w=csv.writer(f)
        w.writerow(['test','time_s','measure','paper','model','model_minus_paper'])
        for name in ('ADP00','ADP06','ADP06_replay'):
            for obs,j in zip(OBS[name.split("_")[0]],[499,-1]):
                r=runs[name][j]
                for ref,k in zip(obs[:3],(2,5,9)):
                    w.writerow([name,r[0],HEADER[k],ref,r[k],r[k]-ref])
    from loop_plots import plot
    plot(out,runs,opened,args.trip,views)


if __name__=='__main__':
    main()
