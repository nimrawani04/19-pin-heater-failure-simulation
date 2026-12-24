"""Write the blind ADP07 prediction. Run python predict_adp07.py (about three minutes).

ADP07 heats pins 1, 2, 6-9 and 17-19. Uses its published flows, inlets and power
(loop.py) with constants fitted to ADP10 and ADP06 only. The measured ADP07
temperatures were not opened. Do not rerun over the locked file after they are.
"""
import csv
import hashlib
import math
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import loop
from compare_tc import HEATED, TC, measured, rms, simulate

OUT=Path(__file__).resolve().parent.parent/'research/ADP07_prediction.csv'
sys.path.insert(0,str(OUT.parent))
import wire_direction  # second model with the wire position resolved, steady states only
STATES=('on','peak','off')
more_heat={**loop.OBS,'ADP07':[(m,rise,1.05*heat,pre,meter) for m,rise,heat,pre,meter in loop.OBS['ADP07']]}
CASES={'main':{},'no_edge_flow':dict(SWIRL=0.),'edge_flow_reversed':dict(RING=loop.RING[::-1])}
# One standard deviation each way. Heat and flow measurements are about 5 % uncertain together.
SPREAD=[[dict(CONDUCTION=9.),dict(CONDUCTION=17.)],[dict(SWIRL=.7*loop.SWIRL),dict(SWIRL=1.3*loop.SWIRL)],
        [dict(OBS=more_heat)],[dict(GAS_DECAY=45.),dict(GAS_DECAY=65.)]]


if __name__=='__main__':
    assert not OUT.exists(),f'{OUT} is locked'
    with ProcessPoolExecutor(10) as pool:
        start=lambda test,k:pool.submit(simulate,test,**k)
        cases={n:start('ADP07',k) for n,k in CASES.items()}
        spread=[[start('ADP07',k) for k in pair] for pair in SPREAD]
        known=start('ADP06',{}).result()
        cases={n:j.result() for n,j in cases.items()}
        spread=[[j.result() for j in pair] for pair in spread]
    # ADP06 has similar steep gradients, so its error stands for the model error here.
    model={s:rms([known[s][tc]-v for tc,v in measured('ADP06',s).items()]) for s in STATES}
    main_run=cases['main']
    assert set(main_run['on'])==set(main_run['peak'])==set(main_run['off'])==set(TC) and len(TC)==67
    second={s:wire_direction.plotted(main_run['flow'][s],main_run['inlet'][s],33935.,HEATED['ADP07'],nu,beta)
            for s,nu,beta in (('on',5.,.0183),('off',4.4,.017))}
    with OUT.open('w',newline='') as f:
        w=csv.writer(f)
        w.writerow('tc kind pin faces z_m pin_heated'.split()+[f'{s}_{x}' for s in STATES for x in ('C','sd_C')]+['peak_time_s']
                   +[f'{n}_{s}_C' for n in list(CASES)[1:] for s in STATES]+['wire_model_on_C','wire_model_off_C'])
        for tc,r in TC.items():
            row=[tc,r['kind'],r['pin'],r['faces'],r['z_m'],int(int(r['pin'] or 0) in HEATED['ADP07'])]
            for s in STATES:
                parts=[max(abs(run[s][tc]-main_run[s][tc]) for run in pair) for pair in spread]
                row+=[round(main_run[s][tc],1),round(math.hypot(model[s],*parts),1)]
            row.append(round(main_run['t_peak'][tc]))
            w.writerow(row+[round(cases[n][s][tc],1) for n in list(CASES)[1:] for s in STATES]+[round(second[s][tc],1) for s in second])
    for n,run in cases.items():
        low=min(run['history'],key=lambda h:h[1])
        print(n,f"flow on {run['flow']['on']:.2f}, lowest {low[1]:.2f} at {low[0]:.0f} s, off {run['flow']['off']:.2f} kg/s;",
              ', '.join(f"hottest {s} TC{max(run[s],key=run[s].get)} {max(run[s].values()):.0f} C" for s in STATES))
    print('SHA-256',hashlib.sha256(OUT.read_bytes()).hexdigest())
