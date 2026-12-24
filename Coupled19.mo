model Coupled19 "NACIE-UP | coupled pin and flowing LBE"
  parameter Real Tin=240 "Active inlet degC, approximately 312 minus 72";
  parameter Real massFlow=2.56 "kg/s";
  parameter Real cp=27100/(2.56*72) "J/kg/K from ADP00";
  parameter Real Cpin=80 "Assumed thermal capacitance per pin J/K";
  parameter Real eta=0.90;
  parameter Real D=0.00655, L=0.6, Nu=5.0;
  parameter Real pi=3.141592653589793;
  parameter Real cell=sqrt(3)/2*(1.28*D)^2-pi*D^2/4;
  parameter Real Dh=4*cell/(pi*D);
  parameter Real Cfluid=19*cell*L*(11096-1.3236*(Tin+36+273.15))*cp;
  parameter Real refB=Tin+eta*30000/(2*massFlow*cp);
  parameter Real refK=refB+273.15;
  parameter Real refG=Nu*(3.284+0.01617*refK-2.305e-6*refK^2)*pi*D*L/Dh;
  parameter Real refT=refB+eta*30000/(19*refG);
  parameter Real v0=sqrt(30000*resistance(refT)/19);
  function resistance
    input Real T;
    output Real R;
  algorithm
    R := if T<=100 then 0.535+0.010*(T-20)/80
      elseif T<=200 then 0.545+0.020*(T-100)/100
      elseif T<=400 then 0.565+0.025*(T-200)/100
      elseif T<=500 then 0.615+0.017*(T-400)/100
      else 0.632+0.003*(T-500)/50;
  end resistance;
  Integer failed,live;
  Real TA(start=refT,fixed=true) "Live pin mean degC";
  Real MA(start=refT,fixed=true) "All pins mean degC including cooling failed pins";
  Real BA(start=refB,fixed=true) "Coolant midpoint degC";
  Real KA,GA,OutA,RA(unit="Ohm"),VA(unit="V"),IA(unit="A"),pinA(unit="A");
  Real PA(unit="kW"),QA(unit="kW"),HA(unit="kW");
  Real TB(start=refT,fixed=true) "Live pin mean degC";
  Real MB(start=refT,fixed=true) "All pins mean degC including cooling failed pins";
  Real BB(start=refB,fixed=true) "Coolant midpoint degC";
  Real KB,GB,OutB,RB(unit="Ohm"),VB(unit="V"),IB(unit="A"),pinB(unit="A");
  Real PB(unit="kW"),QB(unit="kW"),HB(unit="kW");
equation
  failed=min(19,integer(time/40));
  live=19-failed;
  VA=v0;
  VB=if live>0 then min(sqrt(30000*RB/max(1,live)),min(100,min(152*RB,min(2900*RB/max(1,live),sqrt(12350*RB))))) else 0;
  KA=BA+273.15;
  GA=Nu*(3.284+0.01617*KA-2.305e-6*KA^2)*pi*D*L/Dh;
  RA=resistance(TA);
  pinA=if live>0 then VA/RA else 0;
  IA=live*pinA;
  PA=IA*VA/1000;
  HA=19*GA*(MA-BA)/1000;
  OutA=2*BA-Tin;
  QA=massFlow*cp*(OutA-Tin)/1000;
  Cpin*der(TA)=eta*pinA^2*RA-GA*(TA-BA);
  19*Cpin*der(MA)=1000*(eta*PA-HA);
  Cfluid*der(BA)=1000*(HA-QA);
  KB=BB+273.15;
  GB=Nu*(3.284+0.01617*KB-2.305e-6*KB^2)*pi*D*L/Dh;
  RB=resistance(TB);
  pinB=if live>0 then VB/RB else 0;
  IB=live*pinB;
  PB=IB*VB/1000;
  HB=19*GB*(MB-BB)/1000;
  OutB=2*BB-Tin;
  QB=massFlow*cp*(OutB-Tin)/1000;
  Cpin*der(TB)=eta*pinB^2*RB-GB*(TB-BB);
  19*Cpin*der(MB)=1000*(eta*PB-HB);
  Cfluid*der(BB)=1000*(HB-QB);
  annotation(experiment(StopTime=800,Interval=0.2,Tolerance=1e-8),
  Documentation(figures={Figure(title="NACIE-UP | coupled electrical and coolant response",preferred=true,plots={
    Plot(title="Mean working pin (degC)",curves={Curve(y=TA,legend="Before"),Curve(y=TB,legend="After")}),
    Plot(title="LBE outlet (degC)",curves={Curve(y=OutA,legend="Before"),Curve(y=OutB,legend="After")}),
    Plot(title="Line resistance",curves={Curve(y=RA,legend="Before"),Curve(y=RB,legend="After")}),
    Plot(title="DC voltage",curves={Curve(y=VA,legend="Before"),Curve(y=VB,legend="After")}),
    Plot(title="Total current",curves={Curve(y=IA,legend="Before"),Curve(y=IB,legend="After")}),
    Plot(title="Joule power",curves={Curve(y=PA,legend="Before"),Curve(y=PB,legend="After")}),
    Plot(title="Coolant heat removal",curves={Curve(y=QA,legend="Before"),Curve(y=QB,legend="After")})},
    caption="One additional pin opens every 40 s. massFlow fixed at 2.56 kg/s. After 760 s no live pin remains and T tracks cooldown of the last pin. Illustrative dynamics.")}));
end Coupled19;

