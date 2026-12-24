"""Compare the loop model with the thermocouples plotted in ENEA ADPFISS-LP2-153.

reference/enea_thermocouples.csv holds readings of the ADP10 and ADP06 time
histories, about 1 C accurate. ENEA corrects wall readings for thermocouple
depth with one value for all pins, so the same is done to the model here.
Neighbour conduction and gas-lift decay in loop.py were fitted to these data.
"""
import csv
import math
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import loop
from loop import Loop, LENGTH

TC={int(r['tc']):r for r in csv.DictReader((Path(__file__).parent/'reference/enea_thermocouples.csv').open())}
HEATED={'ADP10':set(range(1,20)),'ADP06':set(range(1,8)),'ADP07':{1,2,6,7,8,9,17,18,19}}
AROUND={'S2':(1,2,7),'S5':(1,4,5),'S22':(5,6,16),'S26':(18,19),'S33':(9,),'S1-2-3':(1,2,3),'S5-14-15':(5,14,15)}
DEPTH=math.log(3.275/3.07)/(2*math.pi*19)  # K per W/m from sensor to pin surface, steel 19 W/(m K)


def measured(test,column):
    return {tc:float(r[f'{test}_{column}']) for tc,r in TC.items() if r[f'{test}_{column}']}


def readings(sim,heat,heated):
    """All 67 thermocouples as ENEA would plot them, for a total active heat in W."""
    out={}
    for tc,r in TC.items():
        z=float(r['z_m'])
        out[tc]=sum(sim.at(p-1,z)[1] for p in AROUND[r['faces']])/len(AROUND[r['faces']])
        if r['pin']:
            wall,fluid=sim.at(int(r['pin'])-1,z)
            own=heat/len(heated) if int(r['pin']) in heated else 0.
            out[tc]+=wall-fluid+(own-heat/19)/LENGTH*DEPTH
    return out


def simulate(test,cells=12,**constants):
    """Gas on, shutdown at t=0, gas off. Keyword arguments replace constants of loop.py for this run."""
    before={k:getattr(loop,k) for k in constants}
    for k,v in constants.items():
        setattr(loop,k,v)
    try:
        return history(test,cells)
    finally:
        for k,v in before.items():
            setattr(loop,k,v)


def history(test,cells):
    sim=Loop(loop.MIXING,'ADP00' if test=='ADP10' else test,cells)
    heated=HEATED[test]
    opened=set(range(1,20))-heated
    h=.05
    run=dict(peak={},t_peak={},flow={},inlet={},history=[])
    for it in range(-round(4000/h),round(5000/h)+1):
        t=it*h
        if it%round(1/h)==0 and t>=-1:
            heat=1000*row[9]
            now=readings(sim,heat,heated) if t<500 or t==5000 else {}
            if t<500:
                run['history'].append((t,sim.m,max(sim.y[:sim.bundle.size])))
            for tc,v in now.items():
                if 0<=t<500 and v>run['peak'].get(tc,0):
                    run['peak'][tc],run['t_peak'][tc]=v,t
            if t in (-1,5000):
                state='on' if t<0 else 'off'
                run[state],run['flow'][state],run['inlet'][state]=now,sim.m,sim.inlet
                if t<0:
                    run['pin1']=sim.at(0,.3)
                    run['coolant']={p:sim.at(p-1,.562)[1] for p in range(1,20)}
        row=sim.step(t,h,opened,True)
    run['residual']=sim.max_error
    return run


def rms(d):
    return math.sqrt(sum(x*x for x in d)/len(d))


if __name__=='__main__':
    with ProcessPoolExecutor(2) as pool:
        runs=dict(zip(('ADP10','ADP06'),pool.map(simulate,('ADP10','ADP06'))))
    with open('loop_results/tc_check.csv','w',newline='') as f:
        w=csv.writer(f)
        w.writerow('test state tc kind pin faces z_m model_C measured_C difference_C'.split())
        for test,run in runs.items():
            for state in ('on','peak','off'):
                groups={}
                for tc,v in measured(test,state).items():
                    r,m=TC[tc],run[state][tc]
                    w.writerow([test,state,tc,r['kind'],r['pin'],r['faces'],r['z_m'],round(m,1),v,round(m-v,1)])
                    groups.setdefault('pin 3' if tc>54 else r['faces'],[]).append(m-v)
                every=[d for g in groups.values() for d in g]
                print(f'{test} gas {state}: RMS {rms(every):.1f} C, largest {max(every,key=abs):+.1f};',
                      ', '.join(f'{g} {rms(d):.1f} (mean {sum(d)/len(d):+.1f})' for g,d in groups.items()))
