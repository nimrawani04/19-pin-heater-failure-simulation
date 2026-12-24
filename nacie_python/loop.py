"""Closed-loop NACIE-UP reduced-order model. Requires nacie.py only.
Run python loop.py to reproduce ADP00/06 and the fixed/compensated fault runs.
"""
import math
import argparse
import csv
from pathlib import Path
from nacie import Bundle, CP, AREA, XY, resistance

WATER_IN = 170.0     # degC, prescribed pressurized-water boundary (16 bar)
WATER_RATE = 10/3600*900*4380   # W/K, assumed liquid density and cp
HEIGHT = 5.5          # Fig. 1
BUOY = 9.81*HEIGHT*1.293  # Pa/K, NEA handbook 2015 density slope
LOSS = 10.0          # assumed primary hot-leg loss coefficient W/K
AMBIENT = 10.         # hall temperature, IAEA FR26-509
# kg LBE from the INL model dimensions: vertical riser, rest of the hot leg,
# return leg, exchanger with plena (per stage). Only the riser adds buoyancy.
MASS_HOT, MASS_TOP, MASS_COLD, MASS_HX = 190., 220., 200., 450.
WATER_MASS = 8.       # kg per stage
INERTIA = 11240.      # loop length/section from the INL model, 1/m
GAS_DECAY = 55.       # lift-head rundown in seconds, fitted to ADP06/ADP10 peak times
# Flow, active rise, active power, pre-active power, thermal flowmeter power
# with gas on and gas off. ADP00 and ADP06: Marinari et al. Tables 2 and 3.
# ADP07: benchmark inputs, IAEA FR26-521 Table 2; flowmeter power extrapolated
# from ADP00 and the measured rise left out because the test is blind.
OBS = {'ADP00':[(2.56,72.,27.1,2236,1915),(1.31,140.6,27.,2339,1644)],
       'ADP06':[(2.66,68.4,26.8,2508,1933),(1.33,130.1,25.4,2675,1652)],
       'ADP07':[(3.07,None,33.935,2873,2026),(1.60,None,33.935,2873,1707)]}
POWER = {'ADP00':30000.,'ADP06':30000.,'ADP07':37996.}  # W, bundle electrical
INLET = {'ADP00':(225.4,207.5),'ADP06':(228.2,207.9),'ADP07':(237.16,217.90)}  # C, before preheating, FR26-521 Table 2


LENGTH = 0.6          # active length, m
SECTIONS = (0.038, 0.300, 0.562)  # thermocouple planes A, B, C, m
DIAMETER = .003836    # m, hydraulic diameter with wires, as used in the published Nusselt numbers
MIXING = 0.0655       # flow-driven exchange with each neighbour per 0.2 m, Cheng-Todreas
CONDUCTION = 13.      # W/(m K) between neighbours at any flow, fitted to ADP06 and ADP10
SWIRL = 0.135         # edge flow around the wrapper / axial flow, Cheng-Todreas
WALL_GAP = .001845    # m, outer pins to wrapper
# Order in which the edge flow passes the outer pins. Clockwise on the ENEA
# sensor map, from the wire ripple in ADP06 and ADP10 (research/ADP07_prediction.md).
RING = [11,12,13,14,15,16,17,18,19,8,9,10]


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
        # Outer cells receive edge flow from the pin before them, inner cells from themselves.
        before=dict(zip(RING,RING[-1:]+RING[:-1]))
        self.behind=[self.size+cells*(before.get(i,i)-1)+z for i in range(1,20) for z in range(cells)]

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


def calibrate(test='ADP00'):
    """Drag, gas lift and exchanger conductance that give a test's published flows and inlets."""
    # Infer a per-stage conductance for two equal mixed HX cells, counterflow.
    # One hot-leg tank loses heat.
    results=[]
    for (m,_,heat,pre,meter),inlet in zip(OBS[test],INLET[test]):
        c=m*CP
        cold=inlet-meter/c
        hot=(c*cold+1000*heat+pre+meter+LOSS*AMBIENT)/(c+LOSS)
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
    on,off=(row[0] for row in OBS[test])
    drag=BUOY*results[1][0]/off**2
    lift=drag*on**2-BUOY*results[0][0]
    exponent=math.log(results[0][1]/results[1][1])/math.log(on/off)
    return drag,lift,results[0][1]*(2.56/on)**exponent,exponent


class Loop:
    """replay names a test in OBS whose own flows, inlets and heat are used. Default ADP00."""
    def __init__(self,mixing=MIXING,replay=False,cells=3):
        self.test=replay or 'ADP00'
        self.drag,self.lift,self.u,self.u_exp=calibrate(self.test)
        self.bundle=AxialBundle(cells,mixing=mixing,target=POWER[self.test])
        self.y=[290.]*self.bundle.size+[275.]*self.bundle.size
        self.inlet=240.
        self.m=2.56
        self.hot=self.top=298.
        self.h1,self.h2,self.cold=250.,220.,220.
        self.w1,self.w2=172.5,171.
        self.max_error=0.

    def exchange(self,m):
        """Exchange with each neighbour and edge flow into an outer cell, W/K per cell at flow m."""
        b=self.bundle
        return b.mix*m/2.56+CONDUCTION*b.dz, SWIRL*WALL_GAP*m/sum(AREA)*CP*b.dz

    def max_step(self,flow=2.8):
        """Largest stable explicit step (s) with a 20% margin."""
        b=self.bundle
        mix,sweep=self.exchange(flow)
        return .8/max((flow/2.56*a+6*mix+sweep)/c for a,c in zip(b.adv,b.fluid_cap))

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
        # Heat duties between the two published end states of the test.
        # Active heat and preheating scale with actual electrical power.
        on,off=OBS[self.test]
        w=max(0.,min(1.,(m-off[0])/(on[0]-off[0])))
        heat,pre,meter=(b+w*(a-b) for a,b in zip(on[2:],off[2:]))
        eta=1000*heat/POWER[self.test]
        pre*=watts/POWER[self.test]
        c=m*CP
        tin=self.cold+(pre+meter)/c
        self.inlet=tin
        size,cells=b.size,b.cells
        ratio=m/2.56
        mix,sweep=self.exchange(m)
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
                g=nu_scale*5*(3.284+.01617*K-2.305e-6*K*K)*math.pi*.00655*b.dz/DIAMETER
                cross=0.
                for nb in b.near[j]:
                    cross+=y[nb]-fluid
                # Conservative IMEX update: local metal/fluid exchange
                # implicit, upstream advection and lateral mixing explicit.
                a=wall+h*heat*s[j]/cm
                z=fluid+h*(adv*(upstream-fluid)+mix*cross+sweep*(y[b.behind[j]]-fluid))/cf
                q=g*(a-z)/(1+h*g*(1/cm+1/cf))
                updated[j]=a-h*q/cm
                updated[j+size]=z+h*q/cf
                stored+=cm*(updated[j]-wall)+cf*(updated[j+size]-fluid)
                upstream=fluid
            outlet+=adv*upstream/c

        # Primary: bundle -> hot riser -> rest of hot leg -> HX 1 -> HX 2 -> return leg.
        # Secondary: 170 C feed -> HX 2 -> HX 1 -> regulated boundary.
        ua=self.u*ratio**self.u_exp
        q1=ua*(self.h1-self.w1)
        q2=ua*(self.h2-self.w2)
        loss=LOSS*(self.hot-AMBIENT)
        rejected=WATER_RATE*(self.w1-WATER_IN)
        rates=(c*(outlet-self.hot)-loss,c*(self.hot-self.top),c*(self.top-self.h1)-q1,
               c*(self.h1-self.h2)-q2,c*(self.h2-self.cold),
               q1+WATER_RATE*(self.w2-self.w1),q2+WATER_RATE*(WATER_IN-self.w2))
        error=stored/h+sum(rates)-(eta*watts+pre+meter-loss-rejected)
        self.max_error=max(self.max_error,abs(error))
        if not abs(error)<.001:
            raise ArithmeticError('Energy balance failed. Check time step and inputs.')
        # Positive pressure head and quadratic drag. Implicit drag integration.
        gas=10*max(0.,min(1.,1-t))
        head=self.lift*max(0.,min(1.,1-t/GAS_DECAY))
        drive=BUOY*(self.hot-self.cold)+head
        pred=m+h*drive/INERTIA
        if min(updated)<135 or max(updated)>1300:
            raise ArithmeticError("Temperature outside supported numerical domain. Reduce step or review case.")
        if pred<=0:
            raise ArithmeticError('Flow reversal outside model scope')
        next_m=2*pred/(1+math.sqrt(1+4*h*self.drag*pred/INERTIA))
        self.hot+=h*rates[0]/(MASS_HOT*CP)
        self.top+=h*rates[1]/(MASS_TOP*CP)
        self.h1+=h*rates[2]/(MASS_HX*CP)
        self.h2+=h*rates[3]/(MASS_HX*CP)
        self.cold+=h*rates[4]/(MASS_COLD*CP)
        self.w1+=h*rates[5]/(WATER_MASS*4380)
        self.w2+=h*rates[6]/(WATER_MASS*4380)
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
    loop=Loop(mixing,name=="ADP06_replay" and "ADP06",cells)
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
    p.add_argument('--mixing',type=float,default=MIXING,help='Flow-driven neighbour exchange per 0.2 m')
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
