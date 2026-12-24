"""MPC with a wrong mixing fraction in its predictor. 2 s delay, 0.05 s steps.

assumed: the heater has the fitted mixing (0.2), MPC assumes 0.1 or 0.4.
actual:  MPC assumes the fitted 0.2, the heater really has 0.1 or 0.4.
Thermal feedback has no mixing value, so it is rerun only where the heater changes.
"python mismatch.py corrected" repeats the MPC cases with the prediction-error
correction, plus four matched cases and four 0.025 s step checks (corrected.csv).
"""
import csv, sys
from concurrent.futures import ProcessPoolExecutor, as_completed
from mpc import run, root, MIXING

COLS='failed,mode,lag_s,Hz,status,end_s,initial_delay_peak_C,infeasible_updates,max_balance_error_W,peak_C,peak_s,pin,zone,above500_s,mean_kW,kWh,final_kW,final_V,final_A,final_flow_kg_s,final_peak_C'
if __name__=='__main__':
    (root/'traces').mkdir(exist_ok=True)
    tasks=[]
    for f in (5,9,12,15,17,18):
        for true in (.1,.4):
            tasks+=[(f,'mpc',2,20,true,MIXING),(f,'mpc',2,20,true,true),(f,'thermal',2,20,true,true)]
    tasks+=[(f,'mpc',2,20,MIXING,a) for f in range(18,0,-1) for a in (.1,.4)]
    name='mismatch.csv'
    if 'corrected' in sys.argv:
        name='corrected.csv'
        tasks=[(f,'mpc_corrected',*t) for f,m,*t in tasks if m=='mpc' and t[2]!=t[3]]
        tasks+=[(f,'mpc_corrected',2,20,MIXING,MIXING) for f in (5,12,17,18)]
        tasks+=[(f,'mpc_corrected',2,40,*pair) for f,pair in ((12,(.2,.4)),(17,(.1,.2)),(18,(.1,.2)),(18,(.2,.1)))]
    with ProcessPoolExecutor(max_workers=14) as pool,open(root/name,'w',newline='') as file:
        w=csv.writer(file)
        w.writerow(['true_mixing','assumed_mixing']+COLS.split(','))
        jobs={pool.submit(run,t):t for t in tasks}
        for job in as_completed(jobs):
            t,r=jobs[job],job.result()
            w.writerow([*t[4:],*r])
            file.flush()
            print(*t,round(r[9],2) if r[9]!='' else r[4],r[13],flush=True)
