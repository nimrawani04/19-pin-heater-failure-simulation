"""Offline plots for the closed-loop simulation."""
import json
from nacie import VIEWER

def plot(out,runs,opened,trip,views):
    pairs=[d for pair in zip(views['fixed'],views['compensated']) for d in pair]
    (out/'viewer.html').write_text(VIEWER.replace('Lower third','Section A, 38 mm').replace('Middle third','Section B, 300 mm').replace('Upper third','Section C, 562 mm').replace('SNAPSHOTS',json.dumps(pairs)),encoding='utf8')
    s="""<!doctype html><html lang="en"><meta charset=utf-8><meta name="viewport" content="width=device-width, initial-scale=1">
<title>NACIE-UP | Closed loop</title><style>
body{max-width:1200px;margin:24px auto;padding:0 3%;background:#f2f6f6;color:#183347;font:16px/1.45 system-ui}
h1,h2,p{margin:6px 0 12px}small,a{color:#00665f}section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(450px,100%),1fr));gap:14px;margin:18px 0 32px}article{background:white;padding:14px;border-radius:12px}svg{width:100%;display:block}b{margin-right:18px}text{font-size:13px;fill:#304c5d}table{border-collapse:collapse;background:white}td,th{padding:8px 16px;border-bottom:1px solid #dbe4e7;text-align:right}td:first-child,th:first-child{text-align:left}
</style><small>PYTHON &nbsp; / &nbsp; NACIE-UP &nbsp; / &nbsp; REDUCED-ORDER MODEL</small>
<h1>What changes when gas lift stops?</h1>
<p>Time is in seconds relative to gas shutdown. Both cases share a healthy starting state. The dotted line marks gas shutdown. The early transient is expanded in the first two charts.</p>"""
    s+=f"<p>Open pins {', '.join(map(str,sorted(opened)))} at {trip} s. <a href='viewer.html'>Explore the 3D bundle and temperature maps</a></p>"
    colors=['#156794','#b34712','#137765']
    def charts(keys,labels,fields):
        html=''.join(f'<b style="color:{colors[i]}">{["━","┅","···"][i]} {label}</b>' for i,label in enumerate(labels))+'<section>'
        for title,k,start,end in fields:
            curves=[[r for r in runs[key] if start<=r[0]<=end] for key in keys]
            vals=[r[k] for curve in curves for r in curve]
            pad=max((max(vals)-min(vals))*.09,.02)
            lo,hi=min(vals)-pad,max(vals)+pad
            def x(t):return 67+440*(t-start)/(end-start)
            def y(v):return 187-166*(v-lo)/(hi-lo)
            html+=f'<article><strong>{title}</strong><svg viewBox="0 0 540 225" role="img" aria-label="{title}">'
            for j in range(5):
                v=lo+(hi-lo)*j/4
                html+=f'<path d="M67 {y(v)}h440" stroke="#e4ecec"/><text text-anchor="end" x="60" y="{y(v)+5}">{v:.2f}</text>'
            html+=f'<path d="M{x(0)} 21v166" stroke="#536b7b" stroke-dasharray="3 5"/>'
            for t in ([-500,0,1000,2000,3000,4000] if end==4000 else [-50,0,50,100,150,200,250]):
                html+=f'<text text-anchor="middle" x="{x(t)}" y="210">{t}</text>'
            for j,curve in enumerate(curves):
                pts=' '.join(f'{x(r[0]):.2f},{y(r[k]):.2f}' for r in curve)
                dash=['none','9 4','3 4'][j]
                html+=f'<polyline points="{pts}" fill="none" stroke="{colors[j]}" stroke-width="2.6" stroke-dasharray="{dash}"/>'
            html+='</svg></article>'
        return html+'</section>'
    if any(r[23] for key in ('fixed','compensated') for r in runs[key]):
        s+='<p style="color:#963415">At least one fault case crosses 550 °C. Resistance is held at its last measured-curve value. Peak estimates beyond that point are out of range.</p>'
    s+=charts(['fixed','compensated'],['Fixed voltage after failure','Compensated'],[
        ('Primary LBE flow (kg/s)',2,-50,250),('Active outlet (°C)',4,-50,250),
        ('Hottest wall cell (°C)',21,-500,4000),('Active inlet (°C)',3,-500,4000),
        ('DC voltage (V)',6,-500,4000),('Total current (A)',7,-500,4000),
        ('Joule heating (kW)',8,-500,4000),('Heat transferred to water (kW)',12,-500,4000),
        ('Water outlet (°C)',20,-500,4000),('Heat exchanger primary exit (°C)',18,-500,4000)])
    s+='<h2>Comparison with the paper</h2><p>ADP00 calibrates the loop. The ADP06 prediction keeps that calibration. The separate replay uses measured ADP06 flows, inlet temperatures and heat duties. Equal input power makes some bulk curves overlap. Local wall predictions above 550 °C exceed the resistance data.</p>'
    s+=charts(['ADP00','ADP06','ADP06_replay'],['ADP00','ADP06 prediction','ADP06 replay'],[
        ('Bundle temperature rise (°C)',5,-500,4000),('Hottest wall cell (°C)',21,-500,4000)])
    s+='<div style="overflow:auto"><table><tr><th>Test</th><th>Initial rise (°C)</th><th>Final rise (°C)</th><th>Initial kg/s</th><th>Final kg/s</th></tr>'
    for key in ['ADP00','ADP06','ADP06_replay']:
        a,b=runs[key][499],runs[key][-1]
        s+=f'<tr><td>{key}</td><td>{a[5]:.1f}</td><td>{b[5]:.1f}</td><td>{a[2]:.2f}</td><td>{b[2]:.2f}</td></tr>'
    s+='<tr><td>Paper ADP00</td><td>72.0</td><td>140.6</td><td>2.56</td><td>1.31</td></tr><tr><td>Paper ADP06</td><td>68.4</td><td>130.1</td><td>2.66</td><td>1.33</td></tr></table></div><p>Source: Marinari et al. (2019), Tables 2 and 3. Model outputs are estimates. See README.md for assumptions.</p></html>'
    (out/'graphs.html').write_text(s,encoding='utf8')
