model FullLoop19 "19-pin LBE loop, gas lift and two-cell water exchanger"
  // Standalone model. All temperatures in degC unless otherwise indicated.
  parameter Integer nFailed(min=0,max=19)=5 "Number of simultaneous open circuits";
  parameter Boolean compensate=true "Restore 30 kW subject to electrical caps";
  parameter Real trip=-200 "Pin failure time relative to gas shutdown, s";
  parameter Real baseV=30.521852 "Fixed bus voltage, V";
  parameter Real mixing=0.0655 "Flow-driven neighbour exchange per 0.2 m, Cheng-Todreas";
  parameter Real conduction=13 "Conduction between neighbours, W/(m K), fitted to ADP06 and ADP10";
  parameter Real swirl=0.135 "Edge flow around the wrapper / axial flow, Cheng-Todreas";
  parameter Real pinCapacity=80 "J/K per pin";
  parameter Real cp=147.02691 "LBE effective specific heat, J/(kg K)";
  parameter Integer nZ(min=1)=12 "Axial cells per pin. Cell j holds values at height j*dz";
  final parameter Real dz=0.6/nZ "Cell length, m";
  final parameter Real mixCell=mixing*dz/0.2 "Exchange fraction per cell";
  // rank[i] is the failure number of pin i. Keep a permutation of 1..19.
  parameter Integer rank[19]={19,13,14,15,16,17,18,1,2,3,4,5,6,7,8,9,10,11,12};
  final parameter Real area[19]={2.500592591e-05,2.500592591e-05,2.500592591e-05,2.500592591e-05,2.500592591e-05,2.500592591e-05,2.500592591e-05,3.746704468e-05,4.242204848e-05,3.746704468e-05,4.242204848e-05,3.746704468e-05,4.242204848e-05,3.746704468e-05,4.242204848e-05,3.746704468e-05,4.242204848e-05,3.746704468e-05,4.242204848e-05};

  Real flowTotal(start=2.56,fixed=true) "LBE mass flow, kg/s";
  Real mdot[19], inlet, outlet, removal, peak, totalPower, totalCurrent;
  Real T[19,nZ](each start=290,each fixed=true) "Wall temperatures";
  Real B[19,nZ](each start=275,each fixed=true) "LBE temperatures";
  Real S[19,nZ], W[19,nZ], exchange[19,nZ], G[19,nZ];
  Real R[19], I[19], P[19], Y[19], V;
  Real hot(start=298,fixed=true) "Riser, the only part of the hot leg that adds buoyancy";
  Real top(start=298,fixed=true) "Rest of the hot leg", cold(start=220,fixed=true);
  Real h1(start=250,fixed=true), h2(start=220,fixed=true);
  Real w1(start=172.5,fixed=true), w2(start=171,fixed=true);
  Real weight, preheat, meter, heatCapacityRate, ua, q1, q2, loss, gasHead;
  Real activeFraction "Share of Joule power released in the active length";
  Real mix, sweep "Neighbour exchange and edge flow per cell, W/K";
  Real waterRemoved "Secondary heat export, kW";
  Real relativeTime "Seconds relative to gas shutdown";
  Integer failed;
  Boolean regulated, aboveCurve;
equation
  // Simulation clock 0..6500 s corresponds to -2500..4000 s in loop.py.
  relativeTime=time-2500;
  failed=if relativeTime<trip then 0 else nFailed;
  regulated=relativeTime<trip or compensate;
  mdot=flowTotal*area/sum(area);
  weight=noEvent(min(1,max(0,(flowTotal-1.31)/1.25)));
  preheat=(2339-103*weight)*totalPower/30;
  meter=1644+271*weight;
  activeFraction=(27+0.1*weight)/30;
  mix=mixCell*cp*flowTotal/19+conduction*dz;
  sweep=swirl*0.001845*flowTotal/sum(area)*cp*dz;
  heatCapacityRate=flowTotal*cp;
  inlet=cold+(preheat+meter)/heatCapacityRate;
  // Parallel branches with nZ resistive sections in series per pin.
  V=if not regulated then baseV else if failed==19 then 0 else
    min(sqrt(30000/max(0.01,sum(Y))),min(100,min(2900/max(0.01,sum(Y)),
      min(152/max(0.01,max(Y)),sqrt(12350/max(0.01,max(Y)))))));
  for i in 1:19 loop
    R[i]=sum(S[i,:])/nZ;
    Y[i]=if failed<rank[i] then 1/R[i] else 0;
    I[i]=V*Y[i];
    P[i]=V*I[i];
    for j in 1:nZ loop
      S[i,j]=noEvent(if T[i,j]<100 then 0.535+0.010*(T[i,j]-20)/80
        elseif T[i,j]<200 then 0.545+0.020*(T[i,j]-100)/100
        elseif T[i,j]<400 then 0.565+0.00025*(T[i,j]-200)
        elseif T[i,j]<500 then 0.615+0.00017*(T[i,j]-400)
        else 0.632+0.00006*(min(550,T[i,j])-500));
      G[i,j]=(4.4+0.6*weight)*(3.284+0.01617*(B[i,j]+273.15)
        -2.305e-6*(B[i,j]+273.15)^2)*3.141592653589793*0.00655*dz/0.003836;
      W[i,j]=G[i,j]*(T[i,j]-B[i,j]);
      pinCapacity/nZ*der(T[i,j])=activeFraction*I[i]^2*S[i,j]/nZ-W[i,j];
      10370*area[i]*dz*cp*der(B[i,j])=mdot[i]*cp*
        ((if j==1 then inlet else B[i,j-1])-B[i,j])+W[i,j]+exchange[i,j];
    end for;
  end for;
  // Symmetric mixing on the hexagonal pin lattice. The edge flow passes the outer
  // pins in the order 11 to 19, 8, 9, 10 (clockwise on the ENEA sensor map).
  for j in 1:nZ loop
    exchange[1,j]=mix*(B[2,j]+B[3,j]+B[4,j]+B[5,j]+B[6,j]+B[7,j]-6*B[1,j]);
    exchange[2,j]=mix*(B[1,j]+B[3,j]+B[7,j]+B[8,j]+B[9,j]+B[10,j]-6*B[2,j]);
    exchange[3,j]=mix*(B[1,j]+B[2,j]+B[4,j]+B[10,j]+B[11,j]+B[12,j]-6*B[3,j]);
    exchange[4,j]=mix*(B[1,j]+B[3,j]+B[5,j]+B[12,j]+B[13,j]+B[14,j]-6*B[4,j]);
    exchange[5,j]=mix*(B[1,j]+B[4,j]+B[6,j]+B[14,j]+B[15,j]+B[16,j]-6*B[5,j]);
    exchange[6,j]=mix*(B[1,j]+B[5,j]+B[7,j]+B[16,j]+B[17,j]+B[18,j]-6*B[6,j]);
    exchange[7,j]=mix*(B[1,j]+B[2,j]+B[6,j]+B[8,j]+B[18,j]+B[19,j]-6*B[7,j]);
    exchange[8,j]=mix*(B[2,j]+B[7,j]+B[9,j]+B[19,j]-4*B[8,j])+sweep*(B[19,j]-B[8,j]);
    exchange[9,j]=mix*(B[2,j]+B[8,j]+B[10,j]-3*B[9,j])+sweep*(B[8,j]-B[9,j]);
    exchange[10,j]=mix*(B[2,j]+B[3,j]+B[9,j]+B[11,j]-4*B[10,j])+sweep*(B[9,j]-B[10,j]);
    exchange[11,j]=mix*(B[3,j]+B[10,j]+B[12,j]-3*B[11,j])+sweep*(B[10,j]-B[11,j]);
    exchange[12,j]=mix*(B[3,j]+B[4,j]+B[11,j]+B[13,j]-4*B[12,j])+sweep*(B[11,j]-B[12,j]);
    exchange[13,j]=mix*(B[4,j]+B[12,j]+B[14,j]-3*B[13,j])+sweep*(B[12,j]-B[13,j]);
    exchange[14,j]=mix*(B[4,j]+B[5,j]+B[13,j]+B[15,j]-4*B[14,j])+sweep*(B[13,j]-B[14,j]);
    exchange[15,j]=mix*(B[5,j]+B[14,j]+B[16,j]-3*B[15,j])+sweep*(B[14,j]-B[15,j]);
    exchange[16,j]=mix*(B[5,j]+B[6,j]+B[15,j]+B[17,j]-4*B[16,j])+sweep*(B[15,j]-B[16,j]);
    exchange[17,j]=mix*(B[6,j]+B[16,j]+B[18,j]-3*B[17,j])+sweep*(B[16,j]-B[17,j]);
    exchange[18,j]=mix*(B[6,j]+B[7,j]+B[17,j]+B[19,j]-4*B[18,j])+sweep*(B[17,j]-B[18,j]);
    exchange[19,j]=mix*(B[7,j]+B[8,j]+B[18,j]-3*B[19,j])+sweep*(B[18,j]-B[19,j]);
  end for;

  totalPower=sum(P)/1000;
  totalCurrent=sum(I);
  peak=max(T);
  aboveCurve=peak>550;
  outlet=sum(mdot[i]*B[i,nZ] for i in 1:19)/flowTotal;
  removal=heatCapacityRate*(outlet-inlet)/1000;
  // ADP00 calibration constants from loop.py, including effective gas head.
  gasHead=32994.23226739526*min(1,max(0,1-relativeTime/55));
  11240*der(flowTotal)=69.76381500000001*(hot-cold)+gasHead-5837.55185292742*flowTotal^2;
  ua=224.5694299354646*(max(0.001,flowTotal)/2.56)^(-0.3622676396840745);
  q1=ua*(h1-w1);
  q2=ua*(h2-w2);
  loss=10*(hot-10);
  waterRemoved=10950*(w1-170)/1000;
  190*cp*der(hot)=heatCapacityRate*(outlet-hot)-loss;
  220*cp*der(top)=heatCapacityRate*(hot-top);
  450*cp*der(h1)=heatCapacityRate*(top-h1)-q1;
  450*cp*der(h2)=heatCapacityRate*(h1-h2)-q2;
  200*cp*der(cold)=heatCapacityRate*(h2-cold);
  8*4380*der(w1)=q1+10950*(w2-w1);
  8*4380*der(w2)=q2+10950*(170-w2);
  assert(flowTotal>0,"Flow reversal outside model scope");
  assert(peak<1300 and min(B)>135 and max(B)<1300 and min(T)>135,
    "Temperature outside numerical domain. Results above 550 degC are uncalibrated.");
  annotation(experiment(StopTime=6500,Interval=5,Tolerance=1e-7),
    Documentation(figures={Figure(title="NACIE-UP | closed loop",preferred=true,plots={
    Plot(title="Voltage (V)",curves={Curve(y=V,legend="Bus")}),
    Plot(title="Current (A)",curves={Curve(y=totalCurrent,legend="Bundle")}),
    Plot(title="Power (kW)",curves={Curve(y=totalPower,legend="Joule"),Curve(y=removal,legend="To LBE"),Curve(y=waterRemoved,legend="Water export")}),
    Plot(title="LBE flow (kg/s)",curves={Curve(y=flowTotal,legend="Primary")}),
    Plot(title="Temperature (degC)",curves={Curve(y=peak,legend="Hottest cell"),Curve(y=outlet,legend="Outlet"),Curve(y=inlet,legend="Inlet")})},
    caption="Gas shutdown at 2500 s. Set compensate=false for fixed voltage after the fault. Resistance is clamped above 550 degC.")}));
end FullLoop19;
