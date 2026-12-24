"""Rerun the sweep, hotspot and MPC studies on the 54-channel model. Run python control54.py (one to three hours).

The controllers are the ones in hotspot_study and mpc_study. Only the simulated
heater changes. Their "mixing" value now multiplies the fitted conduction between
channels, so 1 is the fitted model. Results go to control54_results.
"""
import csv
import sys
import math
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path[1:1]=[str(HERE.parent/'mpc_study'),str(HERE.parent/'hotspot_study')]   # after this folder, so loop.py is the current one
import channels
import loop
import study
from channels import CAPACITY, COOLING, ChannelLoop
from loop import AxialBundle, DIAMETER, OBS

OUT=HERE/'control54_results'
FITTED=channels.CONDUCTION
UNIT=AxialBundle(12,mixing=1.).mix
assert Path(loop.__file__).parent==HERE


class Heater(ChannelLoop):
    def __init__(self,mixing=1.,replay=False,cells=12):
        super().__init__(None,replay,cells)
        self.bundle.mix=mixing*UNIT

    def max_step(self): return math.inf   # ChannelLoop splits its own steps

    def step(self,*a):
        channels.CONDUCTION=FITTED*self.bundle.mix/UNIT
        return super().step(*a)


class Bundle70(AxialBundle):
    def __init__(self,cells=12,**kw): super().__init__(cells,capacity=CAPACITY,**kw)


class Governor(Bundle70):
    """The thermal voltage limit of study.py, reading each pin's six surrounding channels."""
    def circuit(self,state,opened,compensate):
        v,amps,r,s=super().circuit(state,opened,compensate)
        if self.limit and v:
            w=max(0,min(1,(self.flow-1.31)/1.25))
            eta=OBS['ADP00'][0][2]/30
            for i in range(19):
                if not amps[i]: continue
                for k in range(self.cells):
                    j,near=i*self.cells+k,COOLING[i]
                    b=sum(f*state[self.size+54*k+c] for c,f in zip(near[::2],near[1::2]))
                    K=b+273.15
                    g=(4.4+.6*w)*(3.284+.01617*K-2.305e-6*K*K)*math.pi*.00655*self.dz/DIAMETER
                    q=g*(state[j]-b)+self.wall_cap*(self.limit-5-state[j])/2
                    v=min(v,r[i]*math.sqrt(max(0,self.cells*q/(eta*s[j]))))
            amps=[v/x if a else 0 for x,a in zip(r,amps)]
        return v,amps,r,s


study.Loop,study.Governor,study.MIXING,study.root=Heater,Governor,1.,OUT
import delay
import mpc
import sweep
delay.Loop=mpc.Loop=sweep.Loop=Heater
sweep.MIXING=1.
mpc.SETTLED=1e-4


class Actuator(mpc.Actuator):
    def __init__(self,cells=12,**kw): super().__init__(cells,capacity=CAPACITY,**kw)


mpc.Actuator=Actuator
SWEEP='failed mode peak_C peak_s pin zone min_flow_kg_s above550_steps final_kW final_flow_kg_s final_peak_C status'.split()
HOT='failed limit_C steps_s pattern conduction status end_s peak_C time_peak_s pin zone above500_s mean_kW kWh final_kW flow_kg_s V A to_LBE_kW final_peak_C max_V max_A balance_W'.split()
MPC=('true_conduction assumed_conduction failed mode lag_s Hz status end_s initial_delay_peak_C infeasible_updates max_balance_error_W peak_C peak_s pin zone '
     'above500_s mean_kW kWh final_kW final_V final_A final_flow_kg_s final_peak_C').split()


def swept(f,mode):
    first,last=sweep.case((f,mode,OUT/'sweep',20))
    row=dict(zip(sweep.HEADER,last[10:]))
    return [f,mode,*last[3:9],row['electric_kW'],row['flow_kg_s'],row['peak_wall_C'],last[-2]]


def predicted(*task):
    pair=task[4:] or (1.,1.)
    return [*pair,*mpc.run((*task[:4],*pair))]


def study_run(*task): return study.run(task)
def delayed(*task): return delay.trial(task)


def tasks():
    some=(5,12,18)
    hot=[(f,500,20,'outer',1.) for f in range(20)]+[(f,L,20,'outer',1.) for L in (475,525) for f in some]
    hot+=[(f,L,20,'center',1.) for L in (0,500) for f in some]+[(f,500,40,'outer',1.) for f in some]+[(12,500,20,'outer',m) for m in (.5,2.)]
    plan=[(f,m,2,20) for f in range(19,-1,-1) for m in ('mpc','thermal')]
    plan+=[(f,m,2,20,1.,a) for f in (5,9,12,15,17,18) for m in ('mpc','mpc_corrected') for a in (.5,2.)]
    return {'mpc.csv':(predicted,MPC,plan),
            'sweep.csv':(swept,SWEEP,[(f,m) for f in range(20) for m in ('fixed','compensated')]),
            'hotspot.csv':(study_run,HOT,hot),
            'delay.csv':(delayed,'failed delay_s steps_s peak_C above500_s mean_kW'.split(),[(f,d,20) for f in some for d in (.2,.5,1,2)])}


if __name__=='__main__':
    for d in ('sweep','traces'): (OUT/d).mkdir(parents=True,exist_ok=True)
    files={}
    with ProcessPoolExecutor(18) as pool:
        jobs={}
        for name,(work,head,todo) in tasks().items():
            files[name]=[head]
            jobs.update({pool.submit(work,*t):(name,t) for t in todo})
        for n,job in enumerate(as_completed(jobs),1):
            name,t=jobs[job]
            try: files[name].append(job.result())
            except Exception as err:
                print('FAILED',name,t,err,flush=True)
                continue
            head,*rows=files[name]
            with (OUT/name).open('w',newline='') as f: csv.writer(f).writerows([head]+sorted(rows,key=str))
            print(f'{n}/{len(jobs)}',name,t,flush=True)
