model NACIE19 "NACIE 19-pin DC heater | estimated operating points"
  parameter Real R(unit="Ohm",min=0.001)=0.590 "Approximate average line resistance at 300 degC, ENEA RdS/2012/059 Fig 1";
  parameter Real P(unit="W")=30000 "ADP00 and ADP06 nominal power";
  parameter Real eta=0.90 "Active region fraction";
  parameter Real dwell(unit="s")=1 "Illustrative case duration";
  Integer failed, live;
  Real Vfixed(unit="V"), Vtarget(unit="V"), Vlimited(unit="V");
  Real Ifixed(unit="A"), Itarget(unit="A"), Ilimited(unit="A");
  Real pinFixed(unit="A"), pinTarget(unit="A"), pinLimited(unit="A");
  Real Pfixed(unit="kW"), Ptarget(unit="kW"), Plimited(unit="kW");
  Real Efixed(unit="kJ",start=0,fixed=true), Elimited(unit="kJ",start=0,fixed=true);
equation
  failed=min(19,integer(time/dwell));
  live=19-failed;
  Vfixed=sqrt(P*R/19);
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
  annotation(experiment(StopTime=20,Interval=0.02,Tolerance=1e-7),
  Documentation(figures={Figure(title="NACIE | 30 kW, 19 pins, one failure per second",preferred=true,plots={
    Plot(title="Estimated DC voltage",curves={Curve(y=Vfixed,legend="Fixed"),Curve(y=Vtarget,legend="Ideal"),Curve(y=Vlimited,legend="Capped")}),
    Plot(title="Total current",curves={Curve(y=Ifixed,legend="Fixed"),Curve(y=Ilimited,legend="Capped")}),
    Plot(title="Current per surviving pin",curves={Curve(y=pinFixed,legend="Fixed"),Curve(y=pinLimited,legend="Capped")}),
    Plot(title="Joule heat rate",curves={Curve(y=Pfixed,legend="Fixed"),Curve(y=Ptarget,legend="Ideal"),Curve(y=Plimited,legend="Capped")})},
    caption="Independent steady cases. Capped demand uses ENEA design ratings only. Ideal demand is infeasible with fewer than three active pins. All open at 19 s. No controller or thermal transient is implied.")}));
end NACIE19;
