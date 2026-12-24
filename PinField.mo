model PinField "NACIE-UP individual heater pins and local LBE flow"
  extends Modelica.Icons.Example;
  inner Modelica.Mechanics.MultiBody.World world(enableAnimation=true,animateWorld=false,animateGravity=false);
  parameter Real inlet=240, flowTotal=2.56, cp=147.02691, mixing=0.05;
  parameter Real pinCapacity=80, baseV=30.521852;
  parameter Real dz=0.2;
  parameter Real displayScale=0.12 "Axial compression for display only";
  parameter Integer rank[19]={19,13,14,15,16,17,18,1,2,3,4,5,6,7,8,9,10,11,12};
  final parameter Real x[19]={0,-0.0084,-0.0042,0.0042,0.0084,0.0042,-0.0042,-0.0126,-0.0168,-0.0126,-0.0084,0,0.0084,0.0126,0.0168,0.0126,0.0084,0,-0.0084};
  final parameter Real y[19]={0,0,0.007274613392,0.007274613392,0,-0.007274613392,-0.007274613392,-0.007274613392,0,0.007274613392,0.01454922678,0.01454922678,0.01454922678,0.007274613392,0,-0.007274613392,-0.01454922678,-0.01454922678,-0.01454922678};
  final parameter Real area[19]={2.500592591e-05,2.500592591e-05,2.500592591e-05,2.500592591e-05,2.500592591e-05,2.500592591e-05,2.500592591e-05,3.746704468e-05,4.242204848e-05,3.746704468e-05,4.242204848e-05,3.746704468e-05,4.242204848e-05,3.746704468e-05,4.242204848e-05,3.746704468e-05,4.242204848e-05,3.746704468e-05,4.242204848e-05};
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
    exchange[1,j]=mixing*cp*flowTotal/19*(B[2,j]+B[3,j]+B[4,j]+B[5,j]+B[6,j]+B[7,j]-6*B[1,j]);
    exchange[2,j]=mixing*cp*flowTotal/19*(B[1,j]+B[3,j]+B[7,j]+B[8,j]+B[9,j]+B[10,j]-6*B[2,j]);
    exchange[3,j]=mixing*cp*flowTotal/19*(B[1,j]+B[2,j]+B[4,j]+B[10,j]+B[11,j]+B[12,j]-6*B[3,j]);
    exchange[4,j]=mixing*cp*flowTotal/19*(B[1,j]+B[3,j]+B[5,j]+B[12,j]+B[13,j]+B[14,j]-6*B[4,j]);
    exchange[5,j]=mixing*cp*flowTotal/19*(B[1,j]+B[4,j]+B[6,j]+B[14,j]+B[15,j]+B[16,j]-6*B[5,j]);
    exchange[6,j]=mixing*cp*flowTotal/19*(B[1,j]+B[5,j]+B[7,j]+B[16,j]+B[17,j]+B[18,j]-6*B[6,j]);
    exchange[7,j]=mixing*cp*flowTotal/19*(B[1,j]+B[2,j]+B[6,j]+B[8,j]+B[18,j]+B[19,j]-6*B[7,j]);
    exchange[8,j]=mixing*cp*flowTotal/19*(B[2,j]+B[7,j]+B[9,j]+B[19,j]-4*B[8,j]);
    exchange[9,j]=mixing*cp*flowTotal/19*(B[2,j]+B[8,j]+B[10,j]-3*B[9,j]);
    exchange[10,j]=mixing*cp*flowTotal/19*(B[2,j]+B[3,j]+B[9,j]+B[11,j]-4*B[10,j]);
    exchange[11,j]=mixing*cp*flowTotal/19*(B[3,j]+B[10,j]+B[12,j]-3*B[11,j]);
    exchange[12,j]=mixing*cp*flowTotal/19*(B[3,j]+B[4,j]+B[11,j]+B[13,j]-4*B[12,j]);
    exchange[13,j]=mixing*cp*flowTotal/19*(B[4,j]+B[12,j]+B[14,j]-3*B[13,j]);
    exchange[14,j]=mixing*cp*flowTotal/19*(B[4,j]+B[5,j]+B[13,j]+B[15,j]-4*B[14,j]);
    exchange[15,j]=mixing*cp*flowTotal/19*(B[5,j]+B[14,j]+B[16,j]-3*B[15,j]);
    exchange[16,j]=mixing*cp*flowTotal/19*(B[5,j]+B[6,j]+B[15,j]+B[17,j]-4*B[16,j]);
    exchange[17,j]=mixing*cp*flowTotal/19*(B[6,j]+B[16,j]+B[18,j]-3*B[17,j]);
    exchange[18,j]=mixing*cp*flowTotal/19*(B[6,j]+B[7,j]+B[17,j]+B[19,j]-4*B[18,j]);
    exchange[19,j]=mixing*cp*flowTotal/19*(B[7,j]+B[8,j]+B[18,j]-3*B[19,j]);
  end for;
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
