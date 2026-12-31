from math import sin,cos,pi,sqrt,dist
from pathlib import Path
import csv
p=8.4
xy=[(x*p/2,y*p*sqrt(3)/2) for x,y in [(0,0),(-2,0),(-1,1),(1,1),(2,0),(1,-1),(-1,-1),(-3,-1),(-4,0),(-3,1),(-2,2),(0,2),(2,2),(3,1),(4,0),(3,-1),(2,-2),(0,-2),(-2,-2)]]
radius=39.34/sqrt(3)
hexagon=[(radius*cos(i*pi/3),radius*sin(i*pi/3)) for i in range(6)]
def area(i):
    x,y=xy[i]
    poly=hexagon
    for u,v in xy:
        if (x,y)==(u,v):continue
        def dot(a):return (a[0]-(x+u)/2)*(u-x)+(a[1]-(y+v)/2)*(v-y)
        pts=[]
        for a,b in zip(poly,poly[1:]+poly[:1]):
            da,db=dot(a),dot(b)
            if da<=0:pts.append(a)
            if (da>0)!=(db>0):pts.append(tuple(k+da/(da-db)*(l-k) for k,l in zip(a,b)))
        poly=pts
    return sum(a*d-b*c for (a,b),(c,d) in zip(poly,poly[1:]+poly[:1]))/2-pi*(6.55**2+1.75**2)/4
A=[area(i) for i in range(19)]
adj=[[j+1 for j,Q in enumerate(xy) if 0<dist(P,Q)<8.41] for P in xy]
order=list(range(8,20))+list(range(2,8))+[1]
rank=[order.index(i)+1 for i in range(1,20)]
with open('layout.csv','w',newline='') as out:
    w=csv.writer(out);w.writerow(['pin','x_mm','y_mm','area_mm2','kg_s','opens_at_count','neighbors'])
    for i,a in enumerate(A):w.writerow([i+1,*xy[i],a,2.56*a/sum(A),rank[i],' '.join(map(str,adj[i]))])
def arr(values):return '{'+','.join(f'{x:.10g}' for x in values)+'}'
s='''model PinField "NACIE-UP individual heater pins and local LBE flow"
  extends Modelica.Icons.Example;
  inner Modelica.Mechanics.MultiBody.World world(enableAnimation=true,animateWorld=false,animateGravity=false);
  parameter Real inlet=240, flowTotal=2.56, cp=147.02691, mixing=0.05;
  parameter Real pinCapacity=80, baseV=30.521852;
  parameter Real dz=0.2;
  parameter Real displayScale=0.12 "Axial compression for display only";
  parameter Integer rank[19]='''+arr(rank)+''';
  final parameter Real x[19]='''+arr([x/1000 for x,y in xy])+''';
  final parameter Real y[19]='''+arr([y/1000 for x,y in xy])+''';
  final parameter Real area[19]='''+arr([a*1e-6 for a in A])+''';
  final parameter Real mdot[19]=flowTotal*area/sum(area);
  Integer stage,failed;
  Boolean comp;
  Real T[19,3](each start=270,each fixed=true) "Metal temperature degC";
  Real B[19,3](each start=250,each fixed=true) "Local LBE cell degC";
  Real S[19,3], W[19,3], exchange[19,3], G[19,3], shade[19,3];
  Real R[19], I[19], P[19], Y[19], V, totalPower, peak, outlet, removal;
  Modelica.Mechanics.MultiBody.Visualizers.Advanced.Shape rods[19,3](
    each shapeType="cylinder",each lengthDirection={0,1,0},each widthDirection={1,0,0},
    each length=dz*displayScale,each width=0.00655,each height=0.00655,
    r={{{x[i],(j-2.5)*dz*displayScale,-y[i]} for j in 1:3} for i in 1:19},
    color={{{40+210*min(1,2*shade[i,j]),100+110*sin(3.14159*shade[i,j])-65*shade[i,j],220-190*min(1,2*shade[i,j])} for j in 1:3} for i in 1:19});
equation
  stage=min(39,integer(time/40));
  failed=div(stage,2);
  comp=mod(stage,2)==1;
  V=if not comp then baseV else if failed==19 then 0 else min(sqrt(30000/max(0.01,sum(Y))),min(100,min(2900/max(0.01,sum(Y)),min(152/max(0.01,max(Y)),sqrt(12350/max(0.01,max(Y)))))));
  for i in 1:19 loop
    R[i]=sum(S[i,:])/3;
    Y[i]=if failed<rank[i] then 1/R[i] else 0;
    I[i]=V*Y[i];
    P[i]=V*I[i];
    for j in 1:3 loop
      S[i,j]=noEvent(if T[i,j]<400 then 0.565+0.00025*(T[i,j]-200) elseif T[i,j]<500 then 0.615+0.00017*(T[i,j]-400) else 0.632+0.00006*(min(550,T[i,j])-500));
      G[i,j]=5*(3.284+0.01617*(B[i,j]+273.15)-2.305e-6*(B[i,j]+273.15)^2)*3.14159265*0.00655*dz/0.00533;
      W[i,j]=G[i,j]*(T[i,j]-B[i,j]);
      pinCapacity/3*der(T[i,j])=0.9*I[i]^2*S[i,j]/3-W[i,j];
      10370*area[i]*dz*cp*der(B[i,j])=mdot[i]*cp*((if j==1 then inlet else B[i,j-1])-B[i,j])+W[i,j]+exchange[i,j];
      shade[i,j]=noEvent(min(1,max(0,(T[i,j]-240)/310)));
    end for;
  end for;
  for j in 1:3 loop
'''
for i,js in enumerate(adj,1):
    s+=f'    exchange[{i},j]=mixing*cp*flowTotal/19*('+'+'.join(f'B[{k},j]' for k in js)+f'-{len(js)}*B[{i},j]);\n'
s+='''  end for;
  totalPower=sum(P)/1000;
  peak=max(T);
  outlet=sum(mdot[i]*B[i,3] for i in 1:19)/flowTotal;
  removal=flowTotal*cp*(outlet-inlet)/1000;
  annotation(experiment(StopTime=1600,Interval=2,Tolerance=1e-6),
    Documentation(figures={Figure(title="NACIE-UP | 19 pins, three axial cells each",preferred=true,plots={
    Plot(title="Temperature (degC)",curves={Curve(y=peak,legend="Maximum wall cell"),Curve(y=outlet,legend="Mixed outlet")}),
    Plot(title="Heat rate (kW)",curves={Curve(y=totalPower,legend="Joule"),Curve(y=removal,legend="LBE")})},
    caption="Each 80 s block has 40 s at fixed voltage then 40 s compensated. Pin 8 opens first. The outer ring is off at 960 s. Axial display scale 0.12. Above 550 degC resistance is held at the curve endpoint. Treat these cases as out of range.")}));
end PinField;
'''
Path('PinField.mo').write_text(s)
