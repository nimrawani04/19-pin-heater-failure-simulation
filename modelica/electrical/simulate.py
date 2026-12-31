"""Run python simulate.py [healthy_bus_volts] in Python 3.10+. Only plots need matplotlib."""
import csv, math, sys, os
from pathlib import Path
root = Path(__file__).resolve().parent
sys.path.insert(0,str(root/'.deps'))
os.environ.setdefault('MPLCONFIGDIR',str(root/'.mpl'))
# Marinari et al. (2019), sections 2-4, Tables 2-3
N, P, D, L, eta = 19, 30., .00655, .600, .90
area = math.pi*D*L
V0 = float(sys.argv[1]) if len(sys.argv)>1 else None
if V0 is not None and not (0<V0<math.inf): raise ValueError('Expected positive finite volts')

def case(f,restore):
    n=N-f
    row=dict(failed=f,active=n,mode='restore' if restore else 'fixed',
             possible=bool(n or not restore),R_eq_ratio=N/n if n else 'inf')
    if not row['possible']: return row
    v=math.sqrt(N/n) if restore else 1.
    i=v*n/N
    p=P*v*i
    q=p/n if n else None
    row.update(V_ratio=v,I_total_ratio=i,I_live_pin_ratio=v if n else None,
               nominal_kW=p,loss_kW=max(0,P-p) if not restore else 0,
               active_est_kW=eta*p,active_est_kJ_60s=60*eta*p,
               live_pin_kW=q,nominal_flux_kW_m2=q/area if n else None,
               active_flux_est_kW_m2=eta*q/area if n else None)
    if V0:
        R=N*V0**2/(P*1000)
        row.update(V_bus=v*V0,I_total_A=i*P*1000/V0,I_live_A=v*V0/R if n else None,R_pin_ohm=R)
        assert math.isclose(n*(v*V0/R)**2*R,1000*p)
    assert math.isclose(p,P if restore else P*n/N)
    return row

fixed,comp=([case(f,m) for f in range(N+1)] for m in (False,True))
for f,ref in ((0,127.9),(12,347.1)):
    assert math.isclose(comp[f]['nominal_flux_kW_m2'],ref,rel_tol=.001)
with (root/('cases_volts.csv' if V0 else 'cases.csv')).open('w',newline='') as out:
    w=csv.DictWriter(out,fieldnames=fixed[0])
    w.writeheader()
    for pair in zip(fixed,comp): w.writerows(pair)
for f in [0,1,2,3,4,5,12,17,18,19]:
    print(f,*(round(r.get(k,0),5) for r,k in [(fixed[f],'nominal_kW'),(comp[f],'V_ratio'),(comp[f],'nominal_flux_kW_m2')]))

if V0 is None:
    import runpy
    runpy.run_path(str(root/'print_graphs.py'))
try:
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_pdf import PdfPages
except ImportError:
    sys.exit(0)
ink,blue,orange='#193349','#006e82','#b24b15'
plt.rcParams.update({'text.color':ink,'axes.labelcolor':ink,'axes.spines.top':False,
 'axes.spines.right':False,'axes.spines.left':False,'axes.edgecolor':'#bacad1',
 'xtick.color':ink,'ytick.color':ink,'font.size':10})
with PdfPages(root/'heater.pdf') as pdf:
    for end in (5,19):
        fig,axes=plt.subplots(2,2,figsize=(11.7,8.3))
        fig.subplots_adjust(left=.09,right=.955,top=.79,bottom=.19,hspace=.55,wspace=.25)
        fig.text(.065,.925,'NACIE-UP     /     19-PIN ELECTRIC HEATER                                      '+('01    FIRST FIVE FAILURES' if end==5 else '02    FULL SWEEP'),color=blue,weight='bold')
        fig.text(.065,.86,'Restoring 30 kW raises the load on each surviving pin' if end==5 else 'With seven pins active, each carries 2.71 times its original power',size=19,weight='bold')
        for ax,key,title in zip(axes.flat,['V_ratio','I_total_ratio','nominal_kW','nominal_flux_kW_m2'],
               ['Bus voltage  /  healthy voltage','Total current  /  healthy current','Total Joule heating  (kW)','Nominal flux per live pin  (kW/m²)']):
            for data,color,marker,style,label in [(fixed,blue,'o','-','Fixed voltage'),(comp,orange,'s','--','Restore 30 kW')]:
                ax.plot(range(end+1),[r.get(key) for r in data[:end+1]],style,marker=marker,ms=4,color=color,lw=2,label=label)
            ax.set_title(title,loc='left',weight='bold',fontsize=12,pad=9)
            ax.set_xticks(range(6) if end==5 else [0,3,6,9,12,15,18,19])
            ax.set_xlabel('Failed pins')
            ax.grid(axis='y',color='#dee7eb')
            ax.set_axisbelow(True)
            ax.ticklabel_format(axis='y',useOffset=False)
            if end==19 and key=='nominal_flux_kW_m2':
                ax.axhline(1000,color=ink,ls=':')
                ax.text(.5,1080,'Approx. paper maximum',fontsize=9)
                ax.scatter([0,12],[127.9,347.1],s=90,facecolor='none',edgecolor=ink,zorder=5)
                ax.annotate('ADP06',(12,347.1),xytext=(8,590),arrowprops=dict(arrowstyle='->'))
        fig.legend(*axes.flat[0].get_legend_handles_labels(),loc='lower left',bbox_to_anchor=(.06,.093),ncol=2,frameon=False)
        fig.text(.065,.066,'Identical parallel resistors, open failures. Voltage ratio also gives live-pin current ratio. Active-region heat ≈ 90% of total.',fontsize=10)
        fig.text(.065,.033,'Marinari et al. (2019), Fig. 3 and Tables 2–3. Ideal demand only. At 19 failures compensation is impossible.',fontsize=9)
        pdf.savefig(fig)
        fig.savefig(root/f'failures_{end}.png',dpi=175)
        plt.close(fig)
