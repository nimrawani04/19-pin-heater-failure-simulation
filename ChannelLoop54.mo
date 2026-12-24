model ChannelLoop54 "19 pins, 54 coolant channels with wire-driven cross flow, LBE loop"
  // Standalone model. All temperatures in degC unless otherwise indicated.
  parameter Integer nFailed(min=0,max=19)=5 "Number of simultaneous open circuits";
  parameter Boolean compensate=true "Restore 30 kW subject to electrical caps";
  parameter Real trip=-200 "Pin failure time relative to gas shutdown, s";
  parameter Real baseV=30.521852 "Fixed bus voltage, V";
  constant Real pi=3.141592653589793;
  parameter Real beta=0.018 "Flow-driven mixing, Cheng-Todreas";
  parameter Real conduction=21.3 "Conduction between channels, W/(m K), fitted";
  parameter Real cross=0.065 "Sideways / upward speed between pins, fitted";
  parameter Real wireAngle=201.0 "Wire direction at the sensor planes, degrees, fitted";
  parameter Real swirl=0.135 "Edge flow / axial flow, Cheng-Todreas";
  parameter Real pinCapacity=70 "J/K per pin";
  parameter Real cp=147.02691 "LBE effective specific heat, J/(kg K)";
  parameter Integer nZ(min=1)=12 "Axial cells per pin. Cell j holds values at height j*dz";
  final parameter Real dz=0.6/nZ "Cell length, m";
  // rank[i] is the failure number of pin i. Keep a permutation of 1..19.
  parameter Integer rank[19]={19,13,14,15,16,17,18,1,2,3,4,5,6,7,8,9,10,11,12};
  // Channels S1-S54 in ENEA order. Outer channels S25-S54 run clockwise.
  final parameter Real area[54]={1.250296296e-05,1.250296296e-05,1.250296296e-05,1.250296296e-05,1.250296296e-05,1.250296296e-05,1.250296296e-05,1.250296296e-05,1.250296296e-05,1.250296296e-05,1.250296296e-05,1.250296296e-05,1.250296296e-05,1.250296296e-05,1.250296296e-05,1.250296296e-05,1.250296296e-05,1.250296296e-05,1.250296296e-05,1.250296296e-05,1.250296296e-05,1.250296296e-05,1.250296296e-05,1.250296296e-05,1.363475746e-05,1.136292427e-05,1.139053833e-05,1.139053833e-05,1.136292427e-05,1.363475746e-05,1.136292427e-05,1.139053833e-05,1.139053833e-05,1.136292427e-05,1.363475746e-05,1.136292427e-05,1.139053833e-05,1.139053833e-05,1.136292427e-05,1.363475746e-05,1.136292427e-05,1.139053833e-05,1.139053833e-05,1.136292427e-05,1.363475746e-05,1.136292427e-05,1.139053833e-05,1.139053833e-05,1.136292427e-05,1.363475746e-05,1.136292427e-05,1.139053833e-05,1.139053833e-05,1.136292427e-05} "m2";
  final parameter Real wetted[54]={0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0.0084,0,0.007158789196,0.007158789196,0,0.0084,0,0.007158789196,0.007158789196,0,0.0084,0,0.007158789196,0.007158789196,0,0.0084,0,0.007158789196,0.007158789196,0,0.0084,0,0.007158789196,0.007158789196,0,0.0084,0,0.007158789196,0.007158789196,0} "Wrapper wall per channel, m";
  constant Integer touch[19,6]={{1,2,3,4,5,6},{2,3,10,11,12,13},{3,4,13,14,15,16},{4,5,16,17,18,19},{5,6,19,20,21,22},{1,6,7,22,23,24},{1,2,7,8,9,10},{9,10,11,29,30,31},{11,12,31,32,33,34},{12,13,14,34,35,36},{14,15,36,37,38,39},{15,16,17,39,40,41},{17,18,41,42,43,44},{18,19,20,44,45,46},{20,21,46,47,48,49},{21,22,23,49,50,51},{23,24,51,52,53,54},{7,8,24,25,26,54},{8,9,26,27,28,29}} "Channels around each pin";
  final parameter Real share[19,6]={{0.1666666667,0.1666666667,0.1666666667,0.1666666667,0.1666666667,0.1666666667},{0.1666666667,0.1666666667,0.1666666667,0.1666666667,0.1666666667,0.1666666667},{0.1666666667,0.1666666667,0.1666666667,0.1666666667,0.1666666667,0.1666666667},{0.1666666667,0.1666666667,0.1666666667,0.1666666667,0.1666666667,0.1666666667},{0.1666666667,0.1666666667,0.1666666667,0.1666666667,0.1666666667,0.1666666667},{0.1666666667,0.1666666667,0.1666666667,0.1666666667,0.1666666667,0.1666666667},{0.1666666667,0.1666666667,0.1666666667,0.1666666667,0.1666666667,0.1666666667},{0.1666666667,0.1666666667,0.1666666667,0.1407325566,0.2185348868,0.1407325566},{0.1666666667,0.1666666667,0.1407325566,0.1926007768,0.1926007768,0.1407325566},{0.1666666667,0.1666666667,0.1666666667,0.1407325566,0.2185348868,0.1407325566},{0.1666666667,0.1666666667,0.1407325566,0.1926007768,0.1926007768,0.1407325566},{0.1666666667,0.1666666667,0.1666666667,0.1407325566,0.2185348868,0.1407325566},{0.1666666667,0.1666666667,0.1407325566,0.1926007768,0.1926007768,0.1407325566},{0.1666666667,0.1666666667,0.1666666667,0.1407325566,0.2185348868,0.1407325566},{0.1666666667,0.1666666667,0.1407325566,0.1926007768,0.1926007768,0.1407325566},{0.1666666667,0.1666666667,0.1666666667,0.1407325566,0.2185348868,0.1407325566},{0.1666666667,0.1666666667,0.1407325566,0.1926007768,0.1926007768,0.1407325566},{0.1666666667,0.1666666667,0.1666666667,0.2185348868,0.1407325566,0.1407325566},{0.1666666667,0.1666666667,0.1407325566,0.1926007768,0.1926007768,0.1407325566}} "Share of the pin surface";
  constant Integer heater[54,3]={{1,6,7},{1,2,7},{1,2,3},{1,3,4},{1,4,5},{1,5,6},{6,7,18},{7,18,19},{7,8,19},{2,7,8},{2,8,9},{2,9,10},{2,3,10},{3,10,11},{3,11,12},{3,4,12},{4,12,13},{4,13,14},{4,5,14},{5,14,15},{5,15,16},{5,6,16},{6,16,17},{6,17,18},{18,1,1},{18,19,1},{19,1,1},{19,1,1},{8,19,1},{8,1,1},{8,9,1},{9,1,1},{9,1,1},{9,10,1},{10,1,1},{10,11,1},{11,1,1},{11,1,1},{11,12,1},{12,1,1},{12,13,1},{13,1,1},{13,1,1},{13,14,1},{14,1,1},{14,15,1},{15,1,1},{15,1,1},{15,16,1},{16,1,1},{16,17,1},{17,1,1},{17,1,1},{17,18,1}};
  final parameter Real heated[54,3]={{0.1666666667,0.1666666667,0.1666666667},{0.1666666667,0.1666666667,0.1666666667},{0.1666666667,0.1666666667,0.1666666667},{0.1666666667,0.1666666667,0.1666666667},{0.1666666667,0.1666666667,0.1666666667},{0.1666666667,0.1666666667,0.1666666667},{0.1666666667,0.1666666667,0.1666666667},{0.1666666667,0.1666666667,0.1666666667},{0.1666666667,0.1666666667,0.1666666667},{0.1666666667,0.1666666667,0.1666666667},{0.1666666667,0.1666666667,0.1666666667},{0.1666666667,0.1666666667,0.1666666667},{0.1666666667,0.1666666667,0.1666666667},{0.1666666667,0.1666666667,0.1666666667},{0.1666666667,0.1666666667,0.1666666667},{0.1666666667,0.1666666667,0.1666666667},{0.1666666667,0.1666666667,0.1666666667},{0.1666666667,0.1666666667,0.1666666667},{0.1666666667,0.1666666667,0.1666666667},{0.1666666667,0.1666666667,0.1666666667},{0.1666666667,0.1666666667,0.1666666667},{0.1666666667,0.1666666667,0.1666666667},{0.1666666667,0.1666666667,0.1666666667},{0.1666666667,0.1666666667,0.1666666667},{0.2185348868,0,0},{0.1407325566,0.1407325566,0},{0.1926007768,0,0},{0.1926007768,0,0},{0.1407325566,0.1407325566,0},{0.2185348868,0,0},{0.1407325566,0.1407325566,0},{0.1926007768,0,0},{0.1926007768,0,0},{0.1407325566,0.1407325566,0},{0.2185348868,0,0},{0.1407325566,0.1407325566,0},{0.1926007768,0,0},{0.1926007768,0,0},{0.1407325566,0.1407325566,0},{0.2185348868,0,0},{0.1407325566,0.1407325566,0},{0.1926007768,0,0},{0.1926007768,0,0},{0.1407325566,0.1407325566,0},{0.2185348868,0,0},{0.1407325566,0.1407325566,0},{0.1926007768,0,0},{0.1926007768,0,0},{0.1407325566,0.1407325566,0},{0.2185348868,0,0},{0.1407325566,0.1407325566,0},{0.1926007768,0,0},{0.1926007768,0,0},{0.1407325566,0.1407325566,0}};
  constant Integer near[54,3]={{2,6,7},{1,3,10},{2,4,13},{3,5,16},{4,6,19},{1,5,22},{1,8,24},{7,9,26},{8,10,29},{2,9,11},{10,12,31},{11,13,34},{3,12,14},{13,15,36},{14,16,39},{4,15,17},{16,18,41},{17,19,44},{5,18,20},{19,21,46},{20,22,49},{6,21,23},{22,24,51},{7,23,54},{26,54,25},{8,25,27},{26,28,27},{27,29,28},{9,28,30},{29,31,30},{11,30,32},{31,33,32},{32,34,33},{12,33,35},{34,36,35},{14,35,37},{36,38,37},{37,39,38},{15,38,40},{39,41,40},{17,40,42},{41,43,42},{42,44,43},{18,43,45},{44,46,45},{20,45,47},{46,48,47},{47,49,48},{21,48,50},{49,51,50},{23,50,52},{51,53,52},{52,54,53},{24,25,53}} "Neighbour channels";
  constant Integer gap[54,3]={{1,2,3},{1,4,5},{4,6,7},{6,8,9},{8,10,11},{2,10,12},{3,13,14},{13,15,16},{15,17,18},{5,17,19},{19,20,21},{20,22,23},{7,22,24},{24,25,26},{25,27,28},{9,27,29},{29,30,31},{30,32,33},{11,32,34},{34,35,36},{35,37,38},{12,37,39},{39,40,41},{14,40,42},{43,44,1},{16,43,45},{45,46,1},{46,47,1},{18,47,48},{48,49,1},{21,49,50},{50,51,1},{51,52,1},{23,52,53},{53,54,1},{26,54,55},{55,56,1},{56,57,1},{28,57,58},{58,59,1},{31,59,60},{60,61,1},{61,62,1},{33,62,63},{63,64,1},{36,64,65},{65,66,1},{66,67,1},{38,67,68},{68,69,1},{41,69,70},{70,71,1},{71,72,1},{42,44,72}} "Gap number";
  constant Integer side[54,3]={{-1,-1,-1},{1,-1,-1},{1,-1,-1},{1,-1,-1},{1,-1,-1},{1,1,-1},{1,-1,-1},{1,-1,-1},{1,-1,-1},{1,1,-1},{1,-1,-1},{1,-1,-1},{1,1,-1},{1,-1,-1},{1,-1,-1},{1,1,-1},{1,-1,-1},{1,-1,-1},{1,1,-1},{1,-1,-1},{1,-1,-1},{1,1,-1},{1,-1,-1},{1,1,-1},{-1,-1,0},{1,1,-1},{1,-1,0},{1,-1,0},{1,1,-1},{1,-1,0},{1,1,-1},{1,-1,0},{1,-1,0},{1,1,-1},{1,-1,0},{1,1,-1},{1,-1,0},{1,-1,0},{1,1,-1},{1,-1,0},{1,1,-1},{1,-1,0},{1,-1,0},{1,1,-1},{1,-1,0},{1,1,-1},{1,-1,0},{1,-1,0},{1,1,-1},{1,-1,0},{1,1,-1},{1,-1,0},{1,-1,0},{1,1,1}} "Sign of flow into the channel, 0 for no neighbour";
  final parameter Real width[72]={0.00185,0.00185,0.00185,0.00185,0.00185,0.00185,0.00185,0.00185,0.00185,0.00185,0.00185,0.00185,0.00185,0.00185,0.00185,0.00185,0.00185,0.00185,0.00185,0.00185,0.00185,0.00185,0.00185,0.00185,0.00185,0.00185,0.00185,0.00185,0.00185,0.00185,0.00185,0.00185,0.00185,0.00185,0.00185,0.00185,0.00185,0.00185,0.00185,0.00185,0.00185,0.00185,0.003350956574,0.003350956574,0.003350956574,0.002642578392,0.003350956574,0.003350956574,0.003350956574,0.003350956574,0.002642578392,0.003350956574,0.003350956574,0.003350956574,0.003350956574,0.002642578392,0.003350956574,0.003350956574,0.003350956574,0.003350956574,0.002642578392,0.003350956574,0.003350956574,0.003350956574,0.003350956574,0.002642578392,0.003350956574,0.003350956574,0.003350956574,0.003350956574,0.002642578392,0.003350956574} "Gap width, m";
  final parameter Real way[72]={150,30,-90,90,-150,30,150,-30,90,-90,30,-30,-150,-30,150,-90,90,-150,150,90,-150,30,150,90,30,150,-30,90,30,-30,90,-90,30,-30,-90,30,-150,-30,-90,-150,-30,-90,140.6637204,39.33627963,-140.6637204,150,80.66372037,159.3362796,80.66372037,159.3362796,90,20.66372037,99.33627963,20.66372037,99.33627963,30,-39.33627963,39.33627963,-39.33627963,39.33627963,-30,-99.33627963,-20.66372037,-99.33627963,-20.66372037,-90,-159.3362796,-80.66372037,-159.3362796,-80.66372037,-150,140.6637204} "Gap direction, degrees";
  constant Integer inward[30]={0,16,0,0,18,0,21,0,0,23,0,26,0,0,28,0,31,0,0,33,0,36,0,0,38,0,41,0,0,42} "Gap from the inside into each outer channel";
  constant Integer around[72]={0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,30,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,25,26,27,28,29} "Outer channel the edge flow leaves, 0 for inner gaps";
  constant Integer along[72]={0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,-1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1};
  final parameter Real blur=sin(pi*dz/0.262)/(pi*dz/0.262) "Wire turning within one cell";
  // Sideways flow per metre and unit upward flux. Wires turn clockwise with height.
  final parameter Real between[72,nZ]={{if around[l]>0 then 0 else cross*blur*width[l]*cos(pi/180*(wireAngle-360*((j-0.5)*dz-0.038)/0.262-90-way[l])) for j in 1:nZ} for l in 1:72};
  final parameter Real gained[30,nZ]={{if inward[k]>0 then between[max(1,inward[k]),j] else 0 for j in 1:nZ} for k in 1:30};
  final parameter Real running[30,nZ]={{sum(gained[m,j] for m in 1:k) for j in 1:nZ} for k in 1:30};
  final parameter Real flowGap[72,nZ]={{if around[l]>0 then along[l]*(running[max(1,around[l]),j]-sum(running[:,j])/30+swirl*0.001845) else between[l,j] for j in 1:nZ} for l in 1:72};
  final parameter Real take[54,3,nZ]={{{if side[c,n]==0 then 0 else beta*width[gap[c,n]]+max(0,side[c,n]*flowGap[gap[c,n],j]) for j in 1:nZ} for n in 1:3} for c in 1:54};
  final parameter Real steelArea=0.001486596476 "Wrapper section, m2";
  final parameter Real soak=1/(0.003836/60+steelArea/sum(wetted)/3/19.0) "Liquid to wrapper, W/(m2 K)";

  Real flowTotal(start=2.56,fixed=true) "LBE mass flow, kg/s";
  Real mdot[54], inlet, outlet, removal, peak, totalPower, totalCurrent;
  Real T[19,nZ](each start=290,each fixed=true) "Wall temperatures";
  Real B[54,nZ](each start=275,each fixed=true) "LBE temperatures";
  Real U[30,nZ](each start=275,each fixed=true) "Wrapper behind channels S25-S54";
  Real S[19,nZ], W[19,nZ], exchange[54,nZ], G[19,nZ], F[19,nZ] "Mean liquid around a pin";
  Real R[19], I[19], P[19], Y[19], V;
  Real hot(start=298,fixed=true) "Riser, the only part of the hot leg that adds buoyancy";
  Real top(start=298,fixed=true) "Rest of the hot leg", cold(start=220,fixed=true);
  Real h1(start=250,fixed=true), h2(start=220,fixed=true);
  Real w1(start=172.5,fixed=true), w2(start=171,fixed=true);
  Real weight, preheat, meter, heatCapacityRate, ua, q1, q2, loss, gasHead;
  Real activeFraction "Share of Joule power released in the active length";
  Real flux "Heat capacity flux per cell height, W/(m K)";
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
  flux=flowTotal/sum(area)*cp*dz;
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
      F[i,j]=sum(share[i,n]*B[touch[i,n],j] for n in 1:6);
      G[i,j]=(4.4+0.6*weight)*(3.284+0.01617*(F[i,j]+273.15)
        -2.305e-6*(F[i,j]+273.15)^2)*3.141592653589793*0.00655*dz/0.003836;
      W[i,j]=G[i,j]*(T[i,j]-F[i,j]);
      pinCapacity/nZ*der(T[i,j])=activeFraction*I[i]^2*S[i,j]/nZ-W[i,j];
    end for;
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
      steelArea/sum(wetted)*4009320*der(U[c,j])=soak*(B[c+24,j]-U[c,j]);
    end for;
  end for;

  totalPower=sum(P)/1000;
  totalCurrent=sum(I);
  peak=max(T);
  aboveCurve=peak>550;
  outlet=sum(mdot[i]*B[i,nZ] for i in 1:54)/flowTotal;
  removal=heatCapacityRate*(outlet-inlet)/1000;
  // ADP00 calibration constants from loop.py, including effective gas head.
  gasHead=32994.23226739526*min(1,max(0,1-relativeTime/40));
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
end ChannelLoop54;
