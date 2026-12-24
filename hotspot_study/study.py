"""Run the transient study using only Python 3.9+ standard libraries."""
import csv, math, copy
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from loop import Loop, AxialBundle
from nacie import DEFAULT_ORDER, ETA, resistance
CELLS=12     # axial cells per pin
MIXING=.2    # neighbour exchange per 0.2 m, fitted to ADP06 pin 3
SIZE=19*CELLS
root=Path(__file__).resolve().parent
class Governor(AxialBundle):
    def circuit(self,state,opened,compensate):
        v,amps,r,s=super().circuit(state,opened,compensate)
        if self.limit and v:
            w=max(0,min(1,(self.flow-1.31)/1.25))
            for i,k in enumerate(self.starts):
                if not amps[i]: continue
                for j in range(k,k+self.cells):
                    b=state[j+self.size]
                    K=b+273.15
                    g=(4.4+.6*w)*(3.284+.01617*K-2.305e-6*K*K)*math.pi*.00655*self.dz/.00533
                    q=g*(state[j]-b)+self.wall_cap*(self.limit-5-state[j])/2
                    v=min(v,r[i]*math.sqrt(max(0,self.cells*q/(ETA*s[j]))))
            amps=[v/x if a else 0 for x,a in zip(r,amps)]
        return v,amps,r,s

def run(task):
    f,limit,n,pattern,mix=task
    key=(n,mix)
    if key not in warm:
        obj=Loop(mix,False,CELLS)
        assert 1/n<=obj.max_step(), 'Too few steps per second for this many cells'
        for it in range(-2500*n,-200*n): obj.step(it/n,1/n,set(),True)
        warm[key]=obj
    obj=copy.deepcopy(warm[key])
    b=obj.bundle=Governor(CELLS,mixing=mix)
    b.limit=limit
    order=DEFAULT_ORDER if pattern=='outer' else tuple(range(1,20))
    opened=set(order[:f])
    name=f'{pattern}_{f:02}_{limit}_{n}_{mix}'
    peak=-1
    energy=0
    over=0
    maxv=maxi=0
    with (root/'traces'/(name+'.csv')).open('w',newline='') as file:
        wr=csv.writer(file)
        wr.writerow('time_s,V,A,electric_kW,active_kW,to_LBE_kW,flow_kg_s,inlet_C,outlet_C,peak_C,pin,zone,R_hot_ohm'.split(','))
        for it in range(-200*n,4000*n+1):
            t=it/n
            b.flow=obj.m
            wall=obj.y[:SIZE]
            top=max(wall)
            idx=wall.index(top)
            if top>peak: peak,when,pin,zone=top,t,idx//CELLS+1,idx%CELLS*3//CELLS+1
            try: row=obj.step(t,1/n,opened,True)
            except ArithmeticError as err:
                if 'Temperature outside' not in str(err) or top<1200: raise
                break
            if it<4000*n:
                energy+=row[8]/n
                over+=int(top>500)
            maxv=max(maxv,row[6])
            maxi=max(maxi,row[7])
            if (it%n==0 if t<=200 else it%(10*n)==0):
                r=sum(map(resistance,wall[idx//CELLS*CELLS:idx//CELLS*CELLS+CELLS]))/CELLS
                wr.writerow([t,*[round(x,6) for x in (*row[6:10],row[9]-row[15],row[2],row[3],row[4],top)],idx//CELLS+1,idx%CELLS*3//CELLS+1,r])
    ok=t==4000
    if limit: assert ok and peak<=limit, (task,peak)
    return [*task,'complete' if ok else 'cutoff',t,*([peak,when,pin,zone,over/n,energy/4200,energy/3600,row[8],row[2],row[6],row[7],row[9]-row[15],top,maxv,maxi] if ok else ['']*15),obj.max_error]
warm={}
if __name__=='__main__':
    (root/'traces').mkdir(exist_ok=True)
    cases=[(i,500,20,'outer',MIXING) for i in range(20)]
    cases+=[(i,0,20,'outer',MIXING) for i in range(20)]
    cases+=[(i,L,20,'outer',MIXING) for L in (475,525) for i in (5,12,18)]
    cases+=[(i,L,20,'center',MIXING) for L in (0,500) for i in (5,12,18)]
    cases+=[(i,500,40,'outer',MIXING) for i in (5,12,18)]
    cases+=[(12,500,20,'outer',m) for m in (.1,.4)]
    with ProcessPoolExecutor(max_workers=10) as pool,(root/'results.csv').open('w',newline='') as file:
        writer=csv.writer(file)
        writer.writerow('failed,limit_C,steps_s,pattern,mix,status,end_s,peak_C,time_peak_s,pin,zone,above500_s,mean_kW,kWh,final_kW,flow_kg_s,V,A,to_LBE_kW,final_peak_C,max_V,max_A,balance_W'.split(','))
        for result in pool.map(run,cases):
            writer.writerow(result)
            file.flush()
            print(result[:8],flush=True)
