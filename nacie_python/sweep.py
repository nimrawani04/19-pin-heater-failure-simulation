"""Run the 40 matched cases using the existing loop.py equations, including all controls."""
import csv, math, sys, os
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from loop import Loop, HEADER, MIXING
from nacie import DEFAULT_ORDER

CELLS=12     # axial cells per pin
SIZE=19*CELLS

def case(task):
    f,mode,folder,n=task
    name=f'{f:02}_{mode}'
    sim=Loop(MIXING,False,CELLS)
    assert 1/n<=sim.max_step(), 'Too few steps per second for this many cells'
    opened=set(DEFAULT_ORDER[:f])
    peak=(-math.inf,None,None,None)
    minflow=math.inf
    above=0
    phases={}
    with (folder/(name+'.csv')).open('w',newline='') as file:
        w=csv.writer(file)
        w.writerow(HEADER+['active_to_coolant_kW'])
        for it in range(-2500*n,4000*n+1):
            t=it/n
            off=opened if t>=-200 else set()
            wall=sim.y[:SIZE]
            top=max(wall)
            if t>=-200:
                if top>peak[0]:
                    k=wall.index(top)
                    peak=(top,t,1+k//CELLS,1+k%CELLS*3//CELLS)
                above+=int(top>550)
                minflow=min(minflow,sim.m)
            if it%n==0 and t>=-500:
                extra=[sim.hot,sim.h2,sim.cold,sim.w1,top,1+wall.index(top)//CELLS,int(top>550),19-len(off)]
            try:
                row=sim.step(t,1/n,off,mode=='compensated' or t< -200)
            except ArithmeticError as err:
                if 'Temperature outside' not in str(err) or top<1200: raise
                print(f'{name} reached numerical temperature cutoff near {t:.2f} s',flush=True)
                break
            if it%n==0 and t>=-500:
                record=list(row)+extra+[row[9]-row[15]]
                w.writerow(record)
                if t in (-1,4000):
                    phases[t]=record
    meta=[f,mode,' '.join(map(str,DEFAULT_ORDER[:f])),*peak,minflow,above,sim.max_error]
    status='complete' if 4000 in phases else 'stopped_1300C'
    if status!='complete':
        meta[3:7]=[None]*4
    return [meta+phases.get(key,[key]+[None]*len(HEADER))+[status,t] for key in (-1,4000)]

if __name__=='__main__':
    folder=Path(sys.argv[1] if len(sys.argv)>1 else 'sweep')
    folder.mkdir(exist_ok=True)
    n=int(sys.argv[2]) if len(sys.argv)>2 else 20
    tasks=[(f,m,folder,n) for f in range(19,-1,-1) for m in ('fixed','compensated')]
    data=[]
    with ProcessPoolExecutor(max_workers=10) as pool:
        jobs=[pool.submit(case,t) for t in tasks]
        for t,j in zip(tasks,jobs):
            try:
                rows=j.result()
                data.extend(rows)
                print(t[:2],rows[-1][-2],flush=True)
            except Exception as e:
                print('FAILED',t[:2],e,flush=True)
    with (folder/'summary.csv').open('w',newline='') as file:
        w=csv.writer(file)
        w.writerow('failed mode open_ids transient_max_C transient_time_s transient_pin transient_zone min_flow_kg_s samples_above550 max_balance_error_W'.split()+HEADER+['active_to_coolant_kW','run_status','last_step_s'])
        w.writerows(sorted(data,key=lambda r:(r[0],r[10],r[1]=='compensated')))
    assert len(data)==80
