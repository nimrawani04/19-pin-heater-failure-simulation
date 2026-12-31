# Temperature-dependent NACIE heater model

Open NACIEthermal.mo in the OpenModelica web simulator. The Firefox run used 20 independent sweeps, each with 10 seconds at 20 °C, 530 seconds of prescribed temperature increase at 1 °C/s and 10 seconds at 550 °C. The sweep schedule is for sampling only. The reset starts a new failure count. It does not represent an experimental cooldown. The integrated energies span the entire artificial schedule.

Source inputs come from [Marinari et al., Tables 2–3 and section 4](https://doi.org/10.1016/j.nucengdes.2018.12.024) and [ENEA RdS/2012/059, pp. 5–8 and appendix Fig. 1](https://www.ricercasistemaelettrico.enea.it/archivio-documenti.html?catid=373&id=1954%3Asistema-di-alimentazione-e-controllo-potenza-impianto-nacie&task=download.send). The ENEA curve values are approximate readings from the indexed figure description used in the previous study. The original scan could not be independently verified. Temperature is an imposed common line temperature. Piecewise linear interpolation uses the following points.

Temperature °C | 20 | 100 | 200 | 300 | 400 | 500 | 550
---|---|---|---|---|---|---|---
Resistance Ω | 0.535 | 0.545 | 0.565 | 0.590 | 0.615 | 0.632 | 0.635

Before compensation, the bus remains at sqrt(30000 × 0.590 / 19) V. This is the healthy 300 °C reference only. For n equal working parallel branches, total current is nV/R(T) and electrical heat rate is nV²/R(T). Open circuits produce zero heat. After compensation, the voltage targets sqrt(30000 × R(T) / n) V subject to 100 V, 2900 A total, 152 A per branch and 12.35 kW per branch. The 152 A figure is a simplified protection proxy. No protection timing, temperature feedback, coolant behaviour, control dynamics or safe operating envelope is established. Compensation cannot reproduce spatial heating on missing pins.

thermal_cases.csv contains 107 temperatures for each failure count, from 0 to 19. T is °C, R is Ω per working line, V is volts, I is total A, pin is per-live-pin A, P is total Joule kW and active is approximately 90% of P in kW. At all-open, all currents are zero and the controlled supply shuts off. Ideal columns give uncapped demand except for this shutdown. The fixed supply remains energised. Phase is seconds within the sweep. thermal_trace.csv includes event points and integrated active energy (kJ). To reproduce the extraction and figures in this folder run python thermal_results.py then ./thermal_plots.ps1 in Windows PowerShell 7. The reader is specific to the included binary export.
