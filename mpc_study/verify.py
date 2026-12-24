"""Check completed runs and produce one comparison row per failure count."""
import csv, math
from pathlib import Path
root=Path(__file__).resolve().parent
def read(p):
    with (root/p).open() as fi:return list(csv.DictReader(fi))
modes=['constant','thermal','mpc']
summary={(int(r['failed']),r['mode']):r for r in read('summary.csv')}
checks=read('checks.csv')
assert len(summary)==60 and len(checks)==14
for r in [*summary.values(),*checks]:
    f=int(r['failed'])
    assert float(r['max_balance_error_W'])<.001
    if r['status']!='complete':
        assert f in (16,17,18) and r['mode']=='constant' and not r['peak_C']
        continue
    assert float(r['end_s'])==4000 and 0<=float(r['mean_kW'])<=30.00001
    assert abs(float(r['mean_kW'])*4200/3600-float(r['kWh']))<1e-7
    assert abs(float(r['final_A'])*float(r['final_V'])/1000-float(r['final_kW']))<1e-7
    if f==19:assert float(r['mean_kW'])==0
    if r['mode']=='mpc':
        assert float(r['peak_C']) <= max(float(r['initial_delay_peak_C']),495)+1e-5
with (root/'comparison.csv').open('w',newline='') as fi:
    w=csv.writer(fi)
    cols=['peak_C','above500_s','mean_kW','kWh']
    w.writerow(['failed',*[m+'_'+k for k in cols for m in modes],'mpc_minus_thermal_kWh','mpc_peak_after_3s_C','constant_status'])
    for f in range(20):
        rr=[summary[f,m] for m in modes]
        assert len(set(r['initial_delay_peak_C'] for r in rr))==1
        a,b,c=rr
        traces=[read(f'traces/{m}_{f:02}_2s_20Hz.csv') for m in modes]
        for records in traces:
            assert records[0]['s']=='-200.0'
            assert [r['peak_C'] for r in records[:41]]==[r['peak_C'] for r in traces[0][:41]]
        late=max(float(r['peak_C']) for r in traces[2] if float(r['s'])>=-197)
        w.writerow([f,*[r[k] for k in cols for r in rr],float(c['kWh'])-float(b['kWh']),late,a['status']])
        print(f,*[r['peak_C'][:6] for r in rr],b['above500_s'],c['above500_s'],round(float(c['mean_kW']),4))
for mode in modes:
    rr=[summary[f,mode] for f in range(1,19)]
    print(mode, 'breaches', [r['failed'] for r in rr if r['peak_C'] and float(r['peak_C'])>500], 'sum_s',sum(float(r['above500_s'] or 0) for r in rr))
print('max kWh difference',max(abs(float(summary[f,'mpc']['kWh'])-float(summary[f,'thermal']['kWh'])) for f in range(20)))
for r in checks:
    b=summary[int(r['failed']),r['mode']]
    print(r['failed'],r['mode'],r['lag_s'],r['Hz'],r['peak_C'],float(r['peak_C'])-float(b['peak_C']),float(r['kWh'])-float(b['kWh']))
