"""Checks of the closed-loop model against published NACIE-UP data. Run python test_model.py (about two minutes).

ADP07 is only used for its published inputs here. Its measured temperatures are
a blind test and must not be added to this file.
"""
import math
from concurrent.futures import ProcessPoolExecutor
import loop
from compare_tc import simulate, measured, rms
from nacie import CP

LIMITS={'ADP10':dict(on=5,peak=12,off=7),'ADP06':dict(on=13,peak=22,off=17)}  # RMS, C


def no_swirl(test):
    """Run without edge flow and report whether the constant was put back."""
    run=simulate(test,SWIRL=0.)
    return run['coolant'],loop.SWIRL


def check(name,ok,text):
    print('ok  ' if ok else 'FAIL',name,text)
    return ok


if __name__=='__main__':
    with ProcessPoolExecutor(4) as pool:
        still=pool.submit(no_swirl,'ADP07')
        runs=dict(zip(('ADP10','ADP06','ADP07'),pool.map(simulate,('ADP10','ADP06','ADP07'))))
    good=[]
    for test,limits in LIMITS.items():
        run=runs[test]
        for state,limit in limits.items():
            e=rms([run[state][tc]-v for tc,v in measured(test,state).items()])
            good.append(check(f'{test} {state}',e<limit,f'RMS {e:.1f} C, limit {limit}'))
        hot,real=max(run['peak'].values()),max(measured(test,'peak').values())
        good.append(check(f'{test} hottest thermocouple',abs(hot-real)<30,f'{hot:.0f} C, measured {real:.0f}'))
        late=[run['t_peak'][tc]-t for tc,t in measured(test,'t_peak').items() if 5<tc<16]
        good.append(check(f'{test} peak time',abs(sum(late)/len(late))<10,f'mean error {sum(late)/len(late):+.0f} s'))
    for test,flows,inlets in (('ADP10',(2.56,1.31),(231.4,219.3)),('ADP06',(2.66,1.33),(234.6,221.6)),('ADP07',(3.07,1.60),(243.5,230.1))):
        for state,m,t in zip(('on','off'),flows,inlets):
            f,i=runs[test]['flow'][state],runs[test]['inlet'][state]
            good.append(check(f'{test} {state} end state',abs(f-m)<.03 and abs(i-t)<1.5,f'{f:.2f} kg/s, inlet {i:.1f} C, published {m} and {t}'))
    # Nusselt number 5.0 is defined with the wire-wrapped hydraulic diameter, 3.836 mm.
    wall,cool=runs['ADP10']['pin1']
    k=3.284+.01617*(cool+273.15)-2.305e-6*(cool+273.15)**2
    nu=27100/19/.6/(math.pi*.00655)*.003836/k/(wall-cool)
    good.append(check('film coefficient',abs(nu-5)<.1,f'Nusselt number {nu:.2f}, published 5.0'))
    # The heated half of ADP07 is symmetric about pins 10 and 16, so only the edge flow can separate them.
    a,b=(runs['ADP07']['coolant'][p] for p in (10,16))
    good.append(check('edge flow direction',a-b>20,f'pin 10 is {a-b:.0f} C hotter than pin 16 (clockwise on the ENEA map)'))
    cool,swirl=still.result()
    good.append(check('no edge flow',abs(cool[10]-cool[16])<.1,f'pins 10 and 16 differ by {abs(cool[10]-cool[16]):.2f} C'))
    good.append(check('constants restored',swirl==loop.SWIRL>0,f'SWIRL {swirl} after an override run'))
    good.append(check('energy balance',max(r['residual'] for r in runs.values())<.001,f"{max(r['residual'] for r in runs.values()):.1e} W"))
    assert all(good),f'{good.count(False)} checks failed'
    print('Passed')
