model NACIEthermal "NACIE 19-pin DC heater | estimated operating points"
  Real T "Prescribed line temperature in degrees C";
  Real R(unit="Ohm") "ENEA RdS/2012/059 appendix Fig 1, approximate average";
  Real phase(unit="s");
  parameter Real P(unit="W")=30000 "ADP00 and ADP06 nominal power";
  parameter Real eta=0.90 "Active region fraction";
  parameter Real dwell(unit="s")=550 "Sweep duration including endpoint holds";
  Integer failed, live;
  Real Vfixed(unit="V"), Vtarget(unit="V"), Vlimited(unit="V");
  Real Ifixed(unit="A"), Itarget(unit="A"), Ilimited(unit="A");
  Real pinFixed(unit="A"), pinTarget(unit="A"), pinLimited(unit="A");
  Real Pfixed(unit="kW"), Ptarget(unit="kW"), Plimited(unit="kW");
  Real Efixed(unit="kJ",start=0,fixed=true), Elimited(unit="kJ",start=0,fixed=true);
equation
  failed=min(19,integer(time/dwell));
  live=19-failed;
  phase=time-dwell*failed;
  T=20+min(530,max(0,phase-10));
  R=if T<=100 then 0.535+0.010*(T-20)/80
    elseif T<=200 then 0.545+0.020*(T-100)/100
    elseif T<=300 then 0.565+0.025*(T-200)/100
    elseif T<=400 then 0.590+0.025*(T-300)/100
    elseif T<=500 then 0.615+0.017*(T-400)/100
    else 0.632+0.003*(T-500)/50;
  Vfixed=sqrt(P*0.590/19);
  Vtarget=if live>0 then sqrt(P*R/max(1,live)) else 0;
  Vlimited=min(Vtarget,min(100,min(152*R,min(sqrt(12350*R),2900*R/max(1,live)))));
  pinFixed=if live>0 then Vfixed/R else 0;
  pinTarget=Vtarget/R;
  pinLimited=Vlimited/R;
  Ifixed=live*pinFixed;
  Itarget=live*pinTarget;
  Ilimited=live*pinLimited;
  Pfixed=live*pinFixed^2*R/1000;
  Ptarget=live*pinTarget^2*R/1000;
  Plimited=live*pinLimited^2*R/1000;
  der(Efixed)=eta*Pfixed;
  der(Elimited)=eta*Plimited;
  annotation(experiment(StopTime=11000,Interval=5,Tolerance=1e-7),
  Documentation(figures={Figure(title="NACIE | 20 to 550 degC per failure count",preferred=true,plots={
    Plot(title="DC voltage",curves={Curve(y=Vfixed,legend="Before"),Curve(y=Vlimited,legend="After")}),
    Plot(title="Total current",curves={Curve(y=Ifixed,legend="Before"),Curve(y=Ilimited,legend="After")}),
    Plot(title="Joule heat rate",curves={Curve(y=Pfixed,legend="Before"),Curve(y=Plimited,legend="After")}),
    Plot(title="Resistance per live pin",curves={Curve(y=R,legend="R(T)")})},
    caption="Each 550 s block tests one failure count, starting at zero. Each temperature sweep is independent. After compensation targets 30 kW with design caps.")}));
end NACIEthermal;
