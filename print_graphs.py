"""Dependency-free vector PDF from cases.csv."""
import csv
from pathlib import Path
root=Path(__file__).resolve().parent
with (root/'cases.csv').open() as file:
    data=list(csv.DictReader(file))
objs=['<< /Type /Catalog /Pages 2 0 R >>','<< /Type /Pages /Kids [5 0 R 7 0 R] /Count 2 >>']
for name in ['Helvetica','Helvetica-Bold']:
    objs.append(f'<< /Type /Font /Subtype /Type1 /BaseFont /{name} >>')
ink='0.1 0.2 0.29'
blue='0 0.4 0.48'
rust='0.7 0.26 0.06'
def label(x,y,s,size=10,bold=False,color=ink):
    ops.append(f'{color} rg BT /F{2 if bold else 1} {size} Tf {x} {y} Td ({s}) Tj ET')
def line(points,color,width=1,dash=''):
    ops.append(f'{color} RG {width} w [{dash}] 0 d '+' '.join(f'{x:.2f} {y:.2f} '+('l' if j else 'm') for j,(x,y) in enumerate(points))+' S')
for end in [5,19]:
    ops=[]
    label(42,552,'NACIE-UP    /    ELECTRICAL HEATER                                     0 - %d FAILED PINS'%end,11,True,blue)
    label(42,515,'Restoring total heat increases the load on each working pin' if end==5 else 'Seven active pins each supply 2.71 times their original power',23,True)
    for x,c,s,d in [(42,blue,'Fixed voltage',''),(205,rust,'Restore 30 kW','6 3')]:
        line([(x,487),(x+30,487)],c,2,d)
        label(x+38,483,s,11,True,c)
    label(475,483,'Horizontal axes show the number of failed pins.',11)
    for j,(key,title,a,b) in enumerate([
      ('V_ratio','Voltage and live-pin current  /  % of healthy',100,120 if end==5 else 500),
      ('I_total_ratio','Total current  /  % of healthy',70 if end==5 else 0,100),
      ('nominal_kW','Joule heating  /  kW',20 if end==5 else 0,30),
      ('nominal_flux_kW_m2','Nominal wall flux per working pin  /  kW per m2',120 if end==5 else 0,180 if end==5 else 2500)]):
        x=82+390*(j%2)
        y=310-189*(j//2)
        label(x-38,y+137,title,13,True)
        X=lambda f:x+312*f/end
        Y=lambda z:y+114*(z-a)/(b-a)
        for t in range(6):
            z=a+(b-a)*t/5
            line([(x,Y(z)),(x+312,Y(z))],'.85 .89 .91',.7)
            label(x-34,Y(z)-3,f'{z:g}')
        for f in (range(6) if end==5 else [0,3,6,9,12,15,18,19]):
            label(X(f)-4,y-16,str(f))
        for m,col in enumerate([blue,rust]):
            pts=[(X(f),Y(float(r[key])*(100 if j<2 else 1))) for f,r in enumerate(data[m::2]) if f<=end and r[key]]
            line(pts,col,2,'' if not m else '6 3')
            for u,v in pts:ops.append(f'{col} rg {u-2} {v-2} 4 4 re f')
        if j==3 and end==19:
            line([(x,Y(1000)),(x+312,Y(1000))],ink,1,'2 3')
            label(x+5,Y(1000)+5,'Approximate paper maximum')
            label(X(12)-35,Y(347)+7,'ADP06',9,True,rust)
    label(42,72,'Each open pin removes 1.579 kW at fixed voltage. The active region receives an estimated 90% of electrical power.',11,True)
    label(42,51,'Ideal parallel model. At 19 failures no current flows and recovery is impossible. Curves connect discrete cases. Demand only, no operating limits inferred.')
    label(42,30,'Marinari et al.  |  Nuclear Engineering and Design 343, 166-177, 2019  |  Fig. 3 and Tables 2-3',9,False,blue)
    stream='\n'.join(ops)+'\n'
    objs.extend([f'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 842 595] /Resources << /Font << /F1 3 0 R /F2 4 0 R >> >> /Contents {len(objs)+2} 0 R >>',f'<< /Length {len(stream)} >>\nstream\n'+stream+'endstream'])
pdf='%PDF-1.4\n'
offsets=[]
for i,obj in enumerate(objs,1):
    offsets.append(len(pdf))
    pdf+=f'{i} 0 obj\n{obj}\nendobj\n'
pos=len(pdf)
pdf+='xref\n0 9\n0000000000 65535 f \n'+''.join(f'{x:010} 00000 n \n' for x in offsets)
(root/'graphs.pdf').write_bytes((pdf+f'trailer\n<< /Size 9 /Root 1 0 R >>\nstartxref\n{pos}\n%%EOF\n').encode('ascii'))
