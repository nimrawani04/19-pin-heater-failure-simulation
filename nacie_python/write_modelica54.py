"""Write ../modelica/loop/ChannelLoop54.mo, the 54-channel model in Modelica, from FullLoop19.mo and the channel geometry.

Only geometry tables and constants come from Python. Wire-driven flows, heat
balances and time integration are written again in Modelica as a cross-check.
"""
import math
from pathlib import Path
import channels as C

ROOT=Path(__file__).resolve().parent.parent/'modelica'/'loop'
num=lambda v:f'{v:.10g}'
row=lambda v:'{'+','.join(v)+'}'
table=lambda t,f=num:row(row(map(f,r)) for r in t)
near=[[] for _ in range(54)]
for l,(i,j,*_) in enumerate(C.LINKS,1):
    near[i].append((j+1,l,-1))
    near[j].append((i+1,l,1))
near=[n+[(i+1,1,0)]*(3-len(n)) for i,n in enumerate(near)]
inward=[next(l for l,(i,j,_,_,wall) in enumerate(C.LINKS,1) if j==c and not wall) if any(j==c and not w for _,j,_,_,w in C.LINKS) else 0 for c in range(24,54)]
# Wall links: which ring position they leave, and whether that is their first channel.
ring=[(0,0) if not wall else ((i-23,1) if j==i+1 else (j-23,-1)) for i,j,_,_,wall in C.LINKS]

s=(ROOT/'FullLoop19.mo').read_text(encoding='utf8').replace('\r\n','\n')
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a)
    s=s.replace(a,b)
r('FullLoop19 "19-pin LBE loop, gas lift and two-cell water exchanger"','ChannelLoop54 "19 pins, 54 coolant channels with wire-driven cross flow, LBE loop"')
r('end FullLoop19;','end ChannelLoop54;')
a=s.index('  parameter Real mixing='); b=s.index('  parameter Real pinCapacity=')
s=s[:a]+f'''  constant Real pi=3.141592653589793;
  parameter Real beta={C.BETA} "Flow-driven mixing, Cheng-Todreas";
  parameter Real conduction={C.CONDUCTION} "Conduction between channels, W/(m K), fitted";
  parameter Real cross={C.CROSS} "Sideways / upward speed between pins, fitted";
  parameter Real wireAngle={C.ANGLE} "Wire direction at the sensor planes, degrees, fitted";
  parameter Real swirl={C.SWIRL} "Edge flow / axial flow, Cheng-Todreas";
'''+s[b:]
r('pinCapacity=80','pinCapacity=70')
a=s.index('  final parameter Real mixCell='); b=s.index('  // rank[i]'); s=s[:a]+s[b:]
a=s.index('  final parameter Real area[19]='); b=s.index('\n',a)
s=s[:a]+f'''  // Channels S1-S54 in ENEA order. Outer channels S25-S54 run clockwise.
  final parameter Real area[54]={row(num(x) for x in C.AREA)} "m2";
  final parameter Real wetted[54]={row(num(x) for x in C.WETTED)} "Wrapper wall per channel, m";
  constant Integer touch[19,6]={table([[c for c,_ in t] for t in C.TOUCH],lambda c:str(c+1))} "Channels around each pin";
  final parameter Real share[19,6]={table([[f for _,f in t] for t in C.TOUCH])} "Share of the pin surface";
  constant Integer heater[54,3]={table([h[::2] for h in C.HEATING],lambda p:str(p+1))};
  final parameter Real heated[54,3]={table([h[1::2] for h in C.HEATING])};
  constant Integer near[54,3]={table([[x[0] for x in n] for n in near],str)} "Neighbour channels";
  constant Integer gap[54,3]={table([[x[1] for x in n] for n in near],str)} "Gap number";
  constant Integer side[54,3]={table([[x[2] for x in n] for n in near],str)} "Sign of flow into the channel, 0 for no neighbour";
  final parameter Real width[72]={row(num(l[2]) for l in C.LINKS)} "Gap width, m";
  final parameter Real way[72]={row(num(math.degrees(math.atan2(l[3][1],l[3][0]))) for l in C.LINKS)} "Gap direction, degrees";
  constant Integer inward[30]={row(map(str,inward))} "Gap from the inside into each outer channel";
  constant Integer around[72]={row(str(x[0]) for x in ring)} "Outer channel the edge flow leaves, 0 for inner gaps";
  constant Integer along[72]={row(str(x[1]) for x in ring)};
  final parameter Real blur=sin(pi*dz/0.262)/(pi*dz/0.262) "Wire turning within one cell";
  // Sideways flow per metre and unit upward flux. Wires turn clockwise with height.
  final parameter Real between[72,nZ]={{{{if around[l]>0 then 0 else cross*blur*width[l]*cos(pi/180*(wireAngle-360*((j-0.5)*dz-0.038)/0.262-90-way[l])) for j in 1:nZ}} for l in 1:72}};
  final parameter Real gained[30,nZ]={{{{if inward[k]>0 then between[max(1,inward[k]),j] else 0 for j in 1:nZ}} for k in 1:30}};
  final parameter Real running[30,nZ]={{{{sum(gained[m,j] for m in 1:k) for j in 1:nZ}} for k in 1:30}};
  final parameter Real flowGap[72,nZ]={{{{if around[l]>0 then along[l]*(running[max(1,around[l]),j]-sum(running[:,j])/30+swirl*0.001845) else between[l,j] for j in 1:nZ}} for l in 1:72}};
  final parameter Real take[54,3,nZ]={{{{{{if side[c,n]==0 then 0 else beta*width[gap[c,n]]+max(0,side[c,n]*flowGap[gap[c,n],j]) for j in 1:nZ}} for n in 1:3}} for c in 1:54}};
  final parameter Real steelArea={num(C.STEEL_AREA)} "Wrapper section, m2";
  final parameter Real soak=1/(0.003836/60+steelArea/sum(wetted)/3/{C.STEEL[2]}) "Liquid to wrapper, W/(m2 K)";'''+s[b:]
r('Real mdot[19]','Real mdot[54]')
r('Real B[19,nZ](each start=275','Real B[54,nZ](each start=275')
r('  Real S[19,nZ], W[19,nZ], exchange[19,nZ], G[19,nZ];','  Real U[30,nZ](each start=275,each fixed=true) "Wrapper behind channels S25-S54";\n  Real S[19,nZ], W[19,nZ], exchange[54,nZ], G[19,nZ], F[19,nZ] "Mean liquid around a pin";')
r('  Real mix, sweep "Neighbour exchange and edge flow per cell, W/K";','  Real flux "Heat capacity flux per cell height, W/(m K)";')
r('  mix=mixCell*cp*flowTotal/19+conduction*dz;\n  sweep=swirl*0.001845*flowTotal/sum(area)*cp*dz;\n','  flux=flowTotal/sum(area)*cp*dz;\n')
r('''      G[i,j]=(4.4+0.6*weight)*(3.284+0.01617*(B[i,j]+273.15)
        -2.305e-6*(B[i,j]+273.15)^2)''','''      F[i,j]=sum(share[i,n]*B[touch[i,n],j] for n in 1:6);
      G[i,j]=(4.4+0.6*weight)*(3.284+0.01617*(F[i,j]+273.15)
        -2.305e-6*(F[i,j]+273.15)^2)''')
r('W[i,j]=G[i,j]*(T[i,j]-B[i,j]);','W[i,j]=G[i,j]*(T[i,j]-F[i,j]);')
a=s.index('      10370*area[i]*dz*cp*der(B[i,j])'); b=s.index('  totalPower=sum(P)/1000;')
s=s[:a]+f'''    end for;
  end for;
  for c in 1:54 loop
    for j in 1:nZ loop
      exchange[c,j]=sum((take[c,n,j]*flux+conduction*dz)*(B[near[c,n],j]-B[c,j]) for n in 1:3);
      10370*area[c]*dz*cp*der(B[c,j])=mdot[c]*cp*((if j==1 then inlet else B[c,j-1])-B[c,j])
        +sum(heated[c,n]*W[heater[c,n],j] for n in 1:3)+exchange[c,j]
        -(if c>24 then soak*wetted[c]*dz*(B[c,j]-U[max(1,c-24),j]) else 0);
    end for;
  end for;
  for c in 1:30 loop
    for j in 1:nZ loop
      steelArea/sum(wetted)*{num(C.STEEL[0]*C.STEEL[1])}*der(U[c,j])=soak*(B[c+24,j]-U[c,j]);
    end for;
  end for;

'''+s[b:]
r('for i in 1:19)/flowTotal','for i in 1:54)/flowTotal')
r('relativeTime/55)',f'relativeTime/{C.GAS_DECAY:g})')
(ROOT/'ChannelLoop54.mo').write_text(s,encoding='utf8',newline='\n')
print(len(s),'characters')
