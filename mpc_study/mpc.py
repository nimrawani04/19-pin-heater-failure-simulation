"""Delay-aware, single-move nonlinear MPC benchmark. Python 3.9+, standard library."""
import copy, csv, math, sys
from collections import deque
from operator import add,sub
from concurrent.futures import ProcessPoolExecutor
from study import Governor, root, CELLS, MIXING, SIZE
from nacie import DEFAULT_ORDER
from loop import Loop, AxialBundle
warm={}
SETTLED=1e-6   # C per second below which MPC reuses its last command
class Actuator(AxialBundle):
    cap=100.
    def circuit(self,y,opened,regulated):
        v,a,r,s=super().circuit(y,opened,regulated)
        if v>self.cap:
            v=self.cap
            a=[v/x if i not in opened else 0. for i,x in enumerate(r,1)]
        return v,a,r,s

def forecast(plant,commands,k,n,opened,errors=None):
    # Loop.step replaces y, never modifies it in place. Isolate mutable actuator.
    model=copy.copy(plant)
    model.bundle=copy.copy(plant.bundle)
    model.bundle.mix=plant.bundle.predicted_mix
    peak=-math.inf
    for j,v in enumerate(commands):
        model.bundle.cap=v
        model.step((k+j)/n,1/n,opened,True)
        peak=max(peak,max(model.y[:SIZE]) if errors is None else max(map(add,model.y[:SIZE],errors[j])))
    return model,peak

def snapshot(plant):
    # Loop.step replaces y, so a shallow copy keeps the measured state.
    old=copy.copy(plant)
    old.bundle=copy.copy(plant.bundle)
    return old

def forecast_errors(old,caps,measured,k,n,opened,horizon):
    # Replay the predictor from an earlier measured state with the commands that
    # were applied. Entry j is measured minus predicted wall temperature after
    # j+1 steps. The last entry is held while the history is still short.
    model=snapshot(old)
    model.bundle.mix=old.bundle.predicted_mix
    errors=[]
    for j,(cap,walls) in enumerate(zip(caps,measured)):
        model.bundle.cap=cap
        model.step((k+j)/n,1/n,opened,True)
        errors.append(list(map(sub,walls,model.y[:SIZE])))
    return errors+errors[-1:]*(horizon-len(errors))

def optimize(plant,queue,k,n,opened,errors=None):
    # Forecast the irrevocable queue, then maximize constant requested V^2
    # over 2 s subject to every predicted wall sample <=495 C.
    future,_=forecast(plant,queue,k,n,opened)
    start=k+len(queue)
    ahead=errors and errors[len(queue):]
    def residual(x):
        return forecast(future,[math.sqrt(x)]*(2*n),start,n,opened,ahead)[1]-495
    hi=10000.
    fh=residual(hi)
    if fh<=0: return 100.,False
    lo=0.
    fl=residual(lo)
    if fl>0: return 0.,True
    # Bracketed secant with bisection safeguards. Always keep feasible side.
    for _ in range(18):
        if fl>=-.005 or hi-lo<.005: break
        x=lo+(hi-lo)*min(.95,max(.05,(-fl-.002)/(fh-fl)))
        fx=residual(x)
        if fx<=0: lo,fl=x,fx
        else: hi,fh=x,fx
    return math.sqrt(lo),False

def run(task):
    # Optional extra entries: true mixing and the value MPC assumes.
    f,mode,lag,n,*pair=task
    true,assumed=pair or (MIXING,MIXING)
    if (n,true) not in warm:
        obj=Loop(true,False,CELLS)
        assert 1/n<=obj.max_step(), 'Too few steps per second for this many cells'
        for k in range(-2500*n,-200*n):obj.step(k/n,1/n,set(),True)
        warm[n,true]=obj
    obj=copy.deepcopy(warm[n,true])
    obj.bundle=Actuator(CELLS,mixing=true)
    obj.bundle.predicted_mix=obj.bundle.mix if assumed==true else obj.bundle.mix*assumed/true
    gov=Governor(CELLS,mixing=true)
    gov.limit=500
    off=set(DEFAULT_ORDER[:f])
    queue=deque([100.]*(lag*n))
    peak=energy=above=blocked=0
    prepeak=0
    status='complete'
    cmd=100.
    # History for mode mpc_corrected, one look-ahead long (delay plus 2 s).
    horizon=(lag+2)*n
    states,caps,measured=deque(maxlen=lag+2),deque(maxlen=horizon),deque(maxlen=horizon)
    quiet=0
    last=None
    path=root/'traces'/(f'{mode}_{f:02}_{lag}s_{n}Hz'+(f'_true{true}_assumed{assumed}' if pair else '')+'.csv')
    with path.open('w',newline='') as fi:
        w=csv.writer(fi)
        w.writerow('s,peak_C,pin,zone,kW,V,A,flow_kg_s,active_kW,to_LBE_kW,in_C,out_C,command_V,applied_cap_V'.split(','))
        for k in range(-200*n,4000*n+1):
            t=k/n
            walls=obj.y[:SIZE]
            p=max(walls)
            j=walls.index(p)
            if p>peak:peak,when,pin,zone=p,t,j//CELLS+1,j%CELLS*3//CELLS+1
            if t<=-200+lag: prepeak=max(prepeak,p)
            if mode=='thermal' or (mode=='thermal1Hz' and k%n==0):
                gov.flow=obj.m
                cmd=gov.circuit(obj.y,off,True)[0]
            elif mode=='mpc' and k%n==0 and f<19:
                # Update every second. Reuse solution at a stationary equilibrium.
                if k==-200*n or -1<=t<=25 or max(abs(x-y) for x,y in zip(last,obj.y))>SETTLED or abs(obj.m-lastm)>1e-9:
                    cmd,infeasible=optimize(obj,queue,k,n,off)
                    blocked+=int(infeasible)
                    last,lastm=obj.y,obj.m
            elif mode=='mpc_corrected' and k%n==0 and f<19:
                # Stop solving only after a full look-ahead without a state change.
                if last is None or -1<=t<=25 or max(abs(x-y) for x,y in zip(last,obj.y))>SETTLED or abs(obj.m-lastm)>1e-9:
                    quiet=0
                    last,lastm=obj.y,obj.m
                else: quiet+=1
                if quiet<=lag+3:
                    errors=forecast_errors(states[0][1],caps,measured,states[0][0],n,off,horizon) if states else None
                    cmd,infeasible=optimize(obj,queue,k,n,off,errors)
                    blocked+=int(infeasible)
                states.append((k,snapshot(obj)))
            queue.append(cmd)
            obj.bundle.cap=queue.popleft()
            caps.append(obj.bundle.cap)
            try: row=obj.step(t,1/n,off,True)
            except ArithmeticError as err:
                if 'Temperature outside' not in str(err) or p<1200: raise
                status='cutoff'
                break
            measured.append(obj.y[:SIZE])
            if k<4000*n:
                energy+=row[8]/n
                above+=int(p>500)
            if t<=-185 or -5<=t<=160 or k%n==0:
                w.writerow([t,round(p,6),j//CELLS+1,j%CELLS*3//CELLS+1,*[round(x,6) for x in (row[8],row[6],row[7],row[2],row[9],row[9]-row[15],row[3],row[4],cmd,obj.bundle.cap)]])
    return [f,mode,lag,n,status,t,prepeak,blocked,obj.max_error,*([peak,when,pin,zone,above/n,energy/4200,energy/3600,row[8],row[6],row[7],row[2],p] if status=='complete' else ['']*12)]
if __name__=='__main__':
    (root/'traces').mkdir(exist_ok=True)
    tasks=[(f,m,2,20) for f in range(19,-1,-1) for m in ('mpc','thermal','constant')]
    if 'checks' in sys.argv:
        tasks=[(f,m,1,20) for f in (5,12,16,17,18) for m in ('mpc','thermal')]+[(f,'mpc',2,40) for f in (5,12,17,18)]
    if 'matched' in sys.argv:
        tasks=[(f,'thermal1Hz',2,20) for f in range(20)]
    filename='matched.csv' if 'matched' in sys.argv else ('checks.csv' if 'checks' in sys.argv else 'summary.csv')
    with ProcessPoolExecutor(max_workers=12) as pool,open(root/filename,'w',newline='') as file:
        w=csv.writer(file)
        w.writerow('failed,mode,lag_s,Hz,status,end_s,initial_delay_peak_C,infeasible_updates,max_balance_error_W,peak_C,peak_s,pin,zone,above500_s,mean_kW,kWh,final_kW,final_V,final_A,final_flow_kg_s,final_peak_C'.split(','))
        jobs=[pool.submit(run,t) for t in tasks]
        from concurrent.futures import as_completed
        for job in as_completed(jobs):
            r=job.result()
            w.writerow(r)
            file.flush()
            print(r[:2],r[9],flush=True)
