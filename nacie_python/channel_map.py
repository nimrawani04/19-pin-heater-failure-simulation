"""Write dashboard/channels.html with saved 54-channel results. Run python channel_map.py (about five minutes)."""
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import channels
from channels import CHANNELS, ChannelLoop
from nacie import XY

OUT=Path(__file__).resolve().parent.parent/'dashboard/channels.html'
CASES={'ADP10: all 19 pins, 30 kW':('ADP00',set(),-500),'ADP06: inner 7 pins, 30 kW':('ADP06',set(range(8,20)),-9999),
       'Pins 8-12 fail, 30 kW kept on the rest':('ADP00',{8,9,10,11,12},-200)}
TIMES=[-210,-1,*range(10,151,10),200,300,500,1000,2000,4000]


def case(name):
    test,off,trip=CASES[name]
    sim=ChannelLoop(None,test)
    frames=[]
    for it in range(-3000*20,4000*20+1):
        t=it/20
        if t in TIMES:
            frames.append(dict(t=t,flow=round(sim.m,2),liquid=[round(x) for x in sim.y[19*12:]],wall=[round(x) for x in sim.y[:19*12]]))
        sim.step(t,.05,off if t>=trip else set(),True)
    assert len(frames)==len(TIMES)
    return dict(name=name,off=sorted(off),trip=trip,frames=frames)


if __name__=='__main__':
    with ProcessPoolExecutor(3) as pool: runs=list(pool.map(case,CASES))
    data=dict(runs=runs,pins=XY,channels=[c[2] for c in CHANNELS])
    page=(Path(__file__).parent/'channels_template.html').read_text(encoding='utf8')
    assert page.count('DATA_HERE')==1
    OUT.write_text(page.replace('DATA_HERE',json.dumps(data,separators=(',',':'))),encoding='utf8')
    print('Wrote',OUT,round(OUT.stat().st_size/1024),'KB')
