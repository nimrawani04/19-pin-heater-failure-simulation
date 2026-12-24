"""Write the blind ADP07 prediction of the 54-channel model. Run python predict_adp07_channels.py (about ten minutes).

Same rules as predict_adp07.py: published inputs, constants from ADP10 and ADP06
only, measured ADP07 temperatures not opened, and the file is never overwritten.
"""
import csv
import hashlib
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from unittest import mock
import channels
from compare_tc import TC, measured, rms

OUT=Path(__file__).resolve().parent.parent/'research/ADP07_prediction_channels.csv'
STATES=('on','peak','off')
# The best anticlockwise fit to ADP10 and ADP06, in case the wire direction is wrong.
OTHER=dict(TURN=1,CONDUCTION=24.2,CROSS=.055,ANGLE=185.)


def job(a):
    test,changes=a
    with mock.patch.multiple(channels,**changes) if changes else mock.MagicMock():
        return channels.simulate(test)


if __name__=='__main__':
    assert not OUT.exists(),f'{OUT} is locked'
    with ProcessPoolExecutor(3) as pool:
        run,other,known=pool.map(job,[('ADP07',{}),('ADP07',OTHER),('ADP06',{})])
    sd={s:rms([known[s][tc]-v for tc,v in measured('ADP06',s).items()]) for s in STATES}
    with OUT.open('w',newline='') as f:
        w=csv.writer(f)
        w.writerow('tc kind pin faces z_m'.split()+[f'{s}_C' for s in STATES]+['peak_time_s']+[f'anticlockwise_{s}_C' for s in STATES])
        w.writerows([tc,*(r[k] for k in ('kind','pin','faces','z_m')),*(round(run[s][tc],1) for s in STATES),round(run['t_peak'][tc]),
                     *(round(other[s][tc],1) for s in STATES)] for tc,r in TC.items())
    low=min(run['history'],key=lambda h:h[1])
    print('expected error (ADP06 RMS)',{s:round(v,1) for s,v in sd.items()},f'lowest flow {low[1]:.2f} kg/s at {low[0]:.0f} s')
    for name,r in (('main',run),('anticlockwise',other)):
        print(name,{s:(max(r[s],key=r[s].get),round(max(r[s].values()))) for s in STATES},'plane C off',{r2['faces']:round(r['off'][tc]) for tc,r2 in TC.items() if 10<tc<16})
    print('SHA-256',hashlib.sha256(OUT.read_bytes()).hexdigest())
