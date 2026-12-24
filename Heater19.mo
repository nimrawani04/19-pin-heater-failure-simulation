model Heater19 "19 parallel heater pins with sequential open circuits"
  parameter Real rated(unit="kW")=30 "Nominal electrical power";
  parameter Real fraction=0.90 "Estimated active-region share";
  parameter Real dwell(unit="s")=1 "Seconds per case";
  Integer failed, live;
  Real voltageFixed, voltageRestore, currentFixed, currentRestore;
  Real powerFixed(unit="kW"), powerRestore(unit="kW");
  Real activeFixed(unit="kW"), activeRestore(unit="kW");
  Real heatFixed(unit="kJ", start=0, fixed=true);
  Real heatRestore(unit="kJ", start=0, fixed=true);
  Real fluxRestore "Nominal kW/m2 per working pin, zero if none";
equation
  failed = min(19,integer(time/dwell));
  live = 19-failed;
  voltageFixed = 100;
  voltageRestore = if live>0 then 100*sqrt(19.0/max(1,live)) else 0;
  currentFixed = voltageFixed*live/19;
  currentRestore = voltageRestore*live/19;
  powerFixed = rated*live/19*(voltageFixed/100)^2;
  powerRestore = rated*live/19*(voltageRestore/100)^2;
  activeFixed = fraction*powerFixed;
  activeRestore = fraction*powerRestore;
  der(heatFixed) = activeFixed;
  der(heatRestore) = activeRestore;
  fluxRestore = powerRestore/(max(1,live)*3.141592653589793*0.00655*0.6);
  annotation(experiment(StopTime=20,Interval=0.02,Tolerance=1e-7),
    Documentation(figures={Figure(title="19-pin heater | One open circuit per second",preferred=true,plots={
      Plot(title="Bus voltage (% of healthy)",curves={Curve(y=voltageFixed,legend="Fixed"),Curve(y=voltageRestore,legend="Restore")}),
      Plot(title="Total current (% of healthy)",curves={Curve(y=currentFixed,legend="Fixed"),Curve(y=currentRestore,legend="Restore")}),
      Plot(title="Joule heating (kW)",curves={Curve(y=powerFixed,legend="Fixed"),Curve(y=powerRestore,legend="Restore")}),
      Plot(title="Active-region energy (kJ)",curves={Curve(y=heatFixed,legend="Fixed"),Curve(y=heatRestore,legend="Restore")})},
      caption="Time 0 to 1 s is healthy. At 12 s seven pins remain. At 19 s recovery is impossible and the compensating supply switches off. Ideal demand only. At 17 and 18 failures the required flux exceeds the paper's approximate maximum.")})); 
end Heater19;
