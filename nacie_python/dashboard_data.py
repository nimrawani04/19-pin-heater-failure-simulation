"""Write ../dashboard/src/coupled/data.js: channel tables, start state, sensor comparison and study results."""
import csv
import json
import math
from pathlib import Path
import channels as C
import loop
from channels import ChannelLoop

HERE=Path(__file__).resolve().parent
OUT=HERE.parent/'dashboard/src/coupled/data.js'
STUDIES={'sweep':38,'hotspot':36,'delay':12,'mpc':62}   # rows of a finished study. All 19 pins off stops the flow and gives no row
short=lambda x:float(f'{x:.9g}')
flat=lambda rows:[short(x) for r in rows for x in r]


def table(path):
    if not path.exists(): return []
    number=lambda v:float(v) if v.replace('.','',1).replace('-','',2).replace('e','',1).replace('+','',1).isdigit() else v
    with path.open() as f: return [{k:number(v) for k,v in r.items()} for r in csv.DictReader(f)]


def start():
    """Steady state with all pins on and gas lift active."""
    sim=ChannelLoop(cells=12)
    for _ in range(20*5000): sim.step(-1000,.05,set(),True)
    keep=('m','hot','top','h1','h2','cold','w1','w2')
    return dict(y=[round(x,4) for x in sim.y],wrapper=[round(x,4) for x in sim.wrapper],**{k:round(getattr(sim,k),6) for k in keep})


if __name__=='__main__':
    sim=ChannelLoop(cells=12)
    gaps=[]
    for (i,j,w,n,wall),*f in zip(C.LINKS,*C.wire_flows(12)):
        a,b=(p for p in C.CHANNELS[i][2] if any(math.dist(p,q)<1e-6 for q in C.CHANNELS[j][2]))
        # Middle of the open part: outside the pins that end the gap.
        solid=[3.275 if any(math.dist(p,q)<1e-6 for q in C.XY) else 0. for p in (a,b)]
        t=(math.dist(a,b)+solid[0]-solid[1])/2/math.dist(a,b)
        gaps.append(dict(x=short(a[0]+t*(b[0]-a[0])),y=short(a[1]+t*(b[1]-a[1])),nx=short(n[0]),ny=short(n[1]),flow=[short(x/w) for x in f]))
    steel=[C.STEEL_AREA*x/sum(C.WETTED)*.05*C.STEEL[0]*C.STEEL[1] or 1. for x in C.WETTED]
    wet=[x*.05/(C.DIAMETER/60+C.DEPTH/3/C.STEEL[2]) for x in C.WETTED]
    d,l,u,e=loop.calibrate()
    data=dict(
        pins=C.XY,channels=[dict(points=c[2],pins=[p+1 for p in c[5]]) for c in C.CHANNELS],gaps=gaps,
        model=dict(area=list(map(short,C.AREA)),share=list(map(short,C.SHARE)),taking=[flat(level) for level in sim.taking],
                   cooling=flat(C.COOLING),heating=flat(C.HEATING),steel=list(map(short,steel)),wet=list(map(short,wet)),
                   cp=C.CP,capacity=C.CAPACITY,conduction=C.CONDUCTION,gasDecay=C.GAS_DECAY,buoyancy=C.BUOY,inertia=C.INERTIA,loss=C.LOSS,
                   ambient=C.AMBIENT,mass=[C.MASS_HOT,C.MASS_TOP,C.MASS_HX,C.MASS_HX,C.MASS_COLD],waterRate=C.WATER_RATE,waterIn=C.WATER_IN,
                   waterHeat=C.WATER_MASS*4380,drag=d,lift=l,u=u,uExp=e,diameter=C.DIAMETER,ends=C.OBS['ADP00'],voltage=30.521852,angle=C.ANGLE,lead=C.LEAD),
        start=start(),check=table(HERE/'loop_results/channel_check.csv')+[dict(r,test='ADP07',kind='wall' if r['pin'] else 'coolant') for r in table(HERE/'loop_results/adp07_score.csv')],
        studies={n:rows if len(rows:=table(HERE/f'control54_results/{n}.csv'))>=full else [] for n,full in STUDIES.items()})
    OUT.parent.mkdir(parents=True,exist_ok=True)
    OUT.write_text('window.NACIE='+json.dumps(data,separators=(',',':'))+';\n',encoding='utf8',newline='\n')
    print(OUT,round(OUT.stat().st_size/1024),'KB',{n:len(v) for n,v in data['studies'].items()})
