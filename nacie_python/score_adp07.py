"""Score the locked ADP07 predictions against ENEA ADPFISS-LP2-153, Figs. 42-45. Run python score_adp07.py.

reference/adp07_measured.csv was read from the plots on 24 December 2026, after
both predictions were locked and the pass limits agreed. ENEA plots no S5 sensors.
"""
import csv
import math
from pathlib import Path

HERE=Path(__file__).resolve().parent
LIMITS=dict(on=15.,off=23.,hottest=30.)
read=lambda p:{int(r['tc']):r for r in csv.DictReader(p.open())}


def score(measured,predicted,prefix=''):
    out={}
    for s in ('on','peak','off'):
        out[s]={tc:float(predicted[tc][f'{prefix}{s}_C'])-float(r[f'{s}_C']) for tc,r in measured.items() if r[f'{s}_C']}
    top=max((tc for tc,r in measured.items() if r['peak_C']),key=lambda tc:float(measured[tc]['peak_C']))
    guess=max(out['peak'],key=lambda tc:float(predicted[tc][f'{prefix}peak_C']))
    hottest=float(predicted[guess][f'{prefix}peak_C'])-float(measured[top]['peak_C'])
    mean={s:sum(map(abs,d.values()))/len(d) for s,d in out.items()}
    return out,mean,hottest,guess,top,mean['on']<=LIMITS['on'] and mean['off']<=LIMITS['off'] and abs(hottest)<=LIMITS['hottest']


if __name__=='__main__':
    measured=read(HERE/'reference/adp07_measured.csv')
    first=read(HERE.parent/'research/ADP07_prediction.csv')
    second=read(HERE.parent/'research/ADP07_prediction_channels.csv')
    runs={}
    for name,p,prefix in (('19 cells',first,''),('54 channels',second,''),('19 cells, no edge flow',first,'no_edge_flow_'),
                          ('19 cells, reversed',first,'edge_flow_reversed_'),('54 channels, reversed',second,'anticlockwise_')):
        d,mean,hottest,guess,top,ok=runs[name]=score(measured,p,prefix)
        print(f"{name:24} mean error on {mean['on']:.1f}, peak {mean['peak']:.1f}, off {mean['off']:.1f}; largest on {max(map(abs,d['on'].values())):.0f}, off "
              f"{max(map(abs,d['off'].values())):.0f}; hottest sensor {hottest:+.0f} C (TC{guess}, measured TC{top}) {'PASS' if ok else 'FAIL'}")
    with (HERE/'loop_results/adp07_score.csv').open('w',newline='') as f:
        w=csv.writer(f)
        w.writerow('tc faces pin state measured_C cells_C channels_C'.split())
        for s in ('on','peak','off'):
            for tc,r in measured.items():
                if r[f'{s}_C']: w.writerow([tc,first[tc]['faces'],first[tc]['pin'],s,r[f'{s}_C'],first[tc][f'{s}_C'],second[tc][f'{s}_C']])
    for s in ('on','off'):
        print('Mean signed error, gas',s)
        for ch in ('S2','S1-2-3','S26','S33','S22'):
            tcs=[tc for tc in runs['19 cells'][0][s] if first[tc]['faces']==ch]
            print(f'  {ch:7}',*(f"{n} {sum(runs[n][0][s][tc] for tc in tcs)/len(tcs):+6.1f}" for n in ('19 cells','54 channels')),f'({len(tcs)} sensors)')
