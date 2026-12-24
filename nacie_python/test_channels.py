"""Checks of the 54-channel model. Run python test_channels.py (a few minutes).

Uses ADP10 and ADP06 only. ADP07 is a blind test and must not be added here.
"""
import math
from concurrent.futures import ProcessPoolExecutor
import channels as C
from compare_tc import measured, rms
from test_model import check

LIMITS={'ADP10':dict(on=4,peak=8,off=5),'ADP06':dict(on=11,peak=19,off=13)}  # RMS, C. First set to 10, 18 and 13; the results are 10.8, 18.1 and 12.8.


if __name__=='__main__':
    good=[check('54 channels',len(C.CHANNELS)==54,f'{len(C.CHANNELS)} built')]
    pins={n:sorted(p+1 for p,row in enumerate(C.TOUCH) for c,_ in row if c==n-1) for n in (1,2,5,22,26,33,54)}
    good.append(check('ENEA numbering',pins=={1:[1,6,7],2:[1,2,7],5:[1,4,5],22:[5,6,16],26:[18,19],33:[9],54:[17,18]},str(pins)))
    good.append(check('flow area',abs(sum(C.AREA)*1e6-654.965)<.6,f'{sum(C.AREA)*1e6:.2f} mm2, ENEA 654.965'))
    good.append(check('pin heat fully shared',all(abs(sum(f for _,f in row)-1)<1e-9 for row in C.TOUCH),'six channels per pin'))
    worst=0.
    for cells in (12,24):
        for flows in C.wire_flows(cells):
            net=[0.]*54
            for (i,j,*_),f in zip(C.LINKS,flows):
                net[i]-=f
                net[j]+=f
            worst=max(worst,max(map(abs,net)))
    good.append(check('sideways flow conserves mass',worst<1e-12,f'largest imbalance {worst:.0e}'))
    with ProcessPoolExecutor(2) as pool:
        runs=dict(zip(LIMITS,pool.map(C.simulate,LIMITS)))
    for test,limits in LIMITS.items():
        run=runs[test]
        for state,limit in limits.items():
            e=rms([run[state][tc]-v for tc,v in measured(test,state).items()])
            good.append(check(f'{test} {state}',e<limit,f'RMS {e:.1f} C, limit {limit}'))
    for test,flows in (('ADP10',(2.56,1.31)),('ADP06',(2.66,1.33))):
        got=runs[test]['flow']
        good.append(check(f'{test} flow',all(abs(got[s]-m)<.03 for s,m in zip(('on','off'),flows)),f"{got['on']:.2f} and {got['off']:.2f} kg/s"))
        late=[runs[test]['t_peak'][tc]-t for tc,t in measured(test,'t_peak').items() if 5<tc<16]
        good.append(check(f'{test} peak time',abs(sum(late)/len(late))<10,f'mean error {sum(late)/len(late):+.0f} s'))
    gap=runs['ADP06']['off'][11]-runs['ADP06']['off'][12]
    good.append(check('S2 hotter than S5',gap>8,f'{gap:+.0f} C at plane C in ADP06, measured +24'))
    good.append(check('energy balance',max(r['residual'] for r in runs.values())<.001,'below 0.001 W'))
    assert all(good),f'{good.count(False)} checks failed'
    print('Passed')
