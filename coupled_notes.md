# Coupled19 | Electrical heating and LBE cooling

Open Coupled19.mo in the [OpenModelica web simulator](https://playground.openmodelica.org/1.28/simulator/index.html) and run with the default settings. The supplied Firefox export covers 800 s at 0.2 s reporting intervals plus events. The two paths start together at 30 kW. One open circuit occurs every 40 s, with no physical pin removal. A holds the healthy voltage, B instantaneously tracks total power within simplified electrical caps. Each sampled case is taken 39.8 s into its interval. Maximum absolute live-pin or fluid temperature slope then is below 0.00002 K/s.

## Boundary conditions and evidence

* [Marinari et al. (2019)](https://doi.org/10.1016/j.nucengdes.2018.12.024), Fig. 5 and Tables 2 and 4. Use initial ADP00 flow 2.56 kg/s. Estimate the active inlet as approximately 312 °C outlet minus 72 °C rise. The outlet sensor is a proxy for the end of the active length. Use an effective specific heat of 27100/(2.56 x 72) = 147.03 J/(kg K). The model applies 90% of electrical heat to the active length. The balance excludes cold ends. The healthy rise is 71.73 K and active power is 27.0 kW versus 72 K and 27.1 kW used for calibration. This is a consistency check. ADP06 has different flow and spatial heating and is not reproduced.
* Use D = 6.55 mm, active length 0.6 m, pitch 1.28 D and measured middle-section Nu = 5 from ADP00. The triangular lattice approximation uses coolant area per pin A = sqrt(3) pitch²/2 - pi D²/4 and Dh = 4 A/(pi D). It ignores wrapper and wire volumes. Nu is held fixed, a substantial extrapolation for sparse heating.
* [OECD/NEA LBE handbook, chapter 2](https://tdb.oecd-nea.org/upload/docs/application/pdf/2024-01/7268-lead-bismuth-2015.pdf#page=127). Conductivity k = 3.284 + 0.01617 K - 0.000002305 K² in W/(m K), with K the absolute bulk temperature. Reference density 11096 - 1.3236 K at 549.15 K gives coolant capacitance 472.36 J/K. Conductance per pin G = Nu k pi D L / Dh.
* [ENEA RdS/2012/059](https://www.ricercasistemaelettrico.enea.it/archivio-documenti.html?catid=373&id=1954%3Asistema-di-alimentazione-e-controllo-potenza-impianto-nacie&task=download.send). Inherit approximate Fig. 1 line-resistance points from the prior study. The scan was not independently verified. Interpolate 0.535, 0.545, 0.565, 0.590, 0.615, 0.632, 0.635 ohm at 20, 100, 200, 300, 400, 500, 550 °C respectively. Mean wall temperature approximates the electrical line temperature. No internal radial gradient is resolved. Unlike the previous fixed 300 °C calibration, the healthy equilibrium sets the supply to 30.434 V.

## Coupling and limitations

With n live parallel pins, current per live pin i = V/R(T), total I = n i, and total Joule power P = VI. B requests sqrt(30000 R/n) V with 100 V, 2900 A total, 152 A branch and 12.35 kW branch caps. Both paths have zero current at n=0. B then switches off. The 152 A protection proxy and instantaneous control do not capture fuse timing or actual power ramps.

T is the mean working-pin temperature. M averages all 19 pin temperatures, including residual heat from failed pins. B in the equations below denotes bulk coolant temperature. In watts and joules,

    Cpin dT/dt = 0.9 i² R - G(T-B)
    19 Cpin dM/dt = 0.9 P - H
    H = 19 G(M-B)
    Cfluid dB/dt = H - Q
    Tout = 2 B - Tin
    Q = massFlow cp (Tout-Tin)

The coolant is a single dynamic control volume with a linear axial temperature approximation. The active inlet and flow are fixed. The pump, heat exchanger, natural circulation and individual subchannels are outside this model. Cpin = 80 J/K per pin is an illustrative assumption. It affects transient timing. Steady balances have no capacitance term. After the last failure T and R refer to the last cooling pin and are excluded from working-pin plots. At high failure counts local thermal gradients may dominate. No result establishes peak temperature, safe operation or allowable setpoints.

## Files and checks

coupled_trace.csv includes all event points. coupled_cases.csv contains the 20 end-of-case samples. Suffix A means fixed, B compensated. t is seconds. T, M, B and Out are temperatures in °C. R is ohms, V volts, I total amperes, pin branch amperes, P electrical kW, H wall-to-fluid kW, Q net coolant kW. G is W/K and d-prefixed columns are K/s. Run python coupled_results.py with the included Arrow export and then ./coupled_plots.ps1 in PowerShell 7 on Windows. The reader is specific to this export. Checks compare VI and n i² R with P and the sum of both storage derivatives with active input less coolant removal. The pointwise residual was below 1e-4 W. This checks equation consistency, not experimental accuracy.
