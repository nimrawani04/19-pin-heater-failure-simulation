# NACIE-UP in Python

Python 3.9+ with no third-party packages. From this directory run

    python loop.py
    python nacie.py
    python verify.py

The two solvers write separate folders. Open loop_results/graphs.html and loop_results/viewer.html offline. Each viewer has a section map and a rotatable 3D projection with compressed axial scale. Times in the loop viewer are selected snapshots, not uniformly spaced. Open results/viewer.html for the original 0–19 failure sequence. The default results are included. Use --out to preserve them during new runs.

## Examples

    python loop.py --pins 1 --trip -200 --out center
    python loop.py --pins 8,9,10,11,12 --step 0.025 --out fine
    python nacie.py --order 1,7,19 --failures 3 --out custom

The first two rerun the paper cases plus two loop fault scenarios. --pins opens all listed pins simultaneously at --trip seconds relative to gas shutdown. The last command changes the sequence of the fixed-flow study. Run --help for parameter options. verify.py expects the original default outputs. The reference data are the exported PinField OpenModelica snapshots, not experimental measurements.

## Scope

The main paper is [Marinari et al., Nuclear Engineering and Design 343, 166–177 (2019)](https://doi.org/10.1016/j.nucengdes.2018.12.024). Read Fig. 1 for topology, Figs. 2–3 for numbering, section 3 for the protocol, section 4 for energy accounting and Tables 2–7 for measurements. The paper did not test the simulated pin-opening sequence. ADP06 intentionally powered only pins 1–7.

nacie.py is the direct reduced-order port. Three metal cells and three fluid cells per pin give 114 thermal states. Each pin has three series resistance contributions, each equal to one third of the full-length resistance evaluated at its local temperature. Working branches are in parallel. An open pin remains in the coolant. Its metal can store or release heat. The default sequence is 8–19 then 2–7 then 1. Every count has 40 s at 30.521852 V, then 40 s of 30 kW demand with electrical caps. Samples at 38 and 78 s match PinField. The trace includes both sides of switches. Time integration uses RK4, 0.04 s default. The start at 270 °C metal and 250 °C fluid is illustrative.

loop.py is a second, coupled model. The primary LBE path is return leg → thermal flowmeter → preheated region → 19-pin active region → hot riser → two counterflow exchanger cells → return leg. The secondary water circuit ends at a prescribed regulated supply of 170 °C and 10 m³/h at the paper's 16 bar. Water outlet temperature is computed. Pressure is a boundary specification only. No secondary pump, pressure dynamics, external chiller, detailed cover gas or expansion tank dynamics are calculated. The two exchanger cells approximate the aggregate transfer path, not separately identified hardware sections.

## Axial cells and mixing fit

loop.py now uses 12 axial cells per pin (--cells) and a neighbour exchange fraction of 0.20 per 0.2 m of length (--mixing). The earlier version used 3 cells and 0.05. Loop() called without arguments still gives the earlier model. sweep.py and refine.py now ask for 12 cells and 0.20 explicitly. nacie.py is also unchanged, with 3 cells and 0.05.

An upwind cell holds the coolant temperature at its downstream face. The _pins.csv files and viewer therefore report values interpolated to the thermocouple planes A, B and C (38, 300 and 562 mm). They are no longer lower, middle and upper cell values.

The mixing fraction was fitted to the 13 pin 3 thermocouples in the initial steady state of ADP06 only. Run python compare_tc.py to repeat the comparison. It writes loop_results/tc_check.csv. RMS wall temperature differences in °C are

Case | 3 cells, 0.05 | 12 cells, 0.20
---|---|---
ADP00, all | 4.9 | 4.0
ADP06, pin 3 (fitted) | 31.3 | 4.6
ADP06, other inner pins (not fitted) | 47.4 | 19.6
ADP06, outer unheated pins (not fitted) | 20.8 | 9.8
ADP06, all | 38.9 | 15.0

The mixing value causes the improvement, not the extra cells. Pins 2-7 are identical in the model, so it cannot reproduce the measured spread between them. The fit has not been checked at natural-circulation flow, where Figs. 15-17 give no data.

## End-to-end tests

* ADP00 runs all 19 pins at 30 kW. ADP06 keeps the central seven powered at 30 kW. The main comparison uses a constant active fraction of 0.90 in both, with no adjustment to force agreement for ADP06.
* ADP06_replay interpolates measured Table 3 active power, preheat and meter duty against computed flow. It is a diagnostic with prescribed heat partition, not independent validation.
* fixed and compensated start from the same healthy 30 kW prehistory. In the default cases, pins 8–12 open at −200 s. That time and pattern are illustrative. Fixed voltage then uses the earlier bundle reference. Compensation computes the voltage from parallel conductance and ratings. There is no regulator delay, hardware interlock model or temperature trip.
* Runs start at −2500 s for equilibration. Output covers −500 to +4000 s like the paper. The 10 normal L/min injection command goes to zero in 1 s. The effective lift head falls to zero over an assumed 20 s, following the modelling approach in the [INL ADP10 example](https://virtualtestbed.inl.gov/lfr/nacie/nacie.html), a different test. The liquid flow is solved, not prescribed.

## Equations and estimates

Flow momentum uses inertia times d(mass flow)/dt = buoyancy + lift − drag coefficient times mass flow squared. Buoyancy uses g × 5.5 m × 1.3236 × (hot − cold). The height is from Fig. 1. Drag and initial lift are calibrated from ADP00 1.31 and 2.56 kg/s. The inferred conductance of each exchanger cell follows a power law in flow fitted to approximate Fig. 5 TP106 values of 220 and 200 °C. Hot-leg loss of 10 W/K to 25 °C, hydraulic inertia 6500 per metre, primary masses of 150 kg per leg and 45 kg per exchanger cell, water mass 8 kg per cell, water density 900 kg/m³ and heat capacity 4380 J/(kg K) are engineering assumptions. They affect transient timing and overshoot. The initial and final measured ADP00 preheat and meter duties are interpolated with flow. Preheat scales with electrical power. Unassigned electrical losses leave the model. Heat from the meter is external.

The LBE heat capacity 147.02691 J/(kg K) is inferred from 27.1 kW, 2.56 kg/s and 72 K. Density for thermal storage is fixed at 10370 kg/m³. The [OECD/NEA handbook](https://tdb.oecd-nea.org/upload/docs/application/pdf/2024-01/7268-lead-bismuth-2015.pdf#page=127) supplies the conductivity curve in kelvin. The wall conductance is Nu k π D dz / Dh, with D 6.55 mm, dz 0.2 m and nominal Dh 5.33 mm. The loop interpolates Nu from 4.4 to 5.0 using ADP00 section B in Tables 4 and 5. Initial and final values of the base model are identical across power patterns for some bulk observables because the total active power is the same.

Each local fluid equation sums axial enthalpy transport, pairwise neighbour mixing and wall transfer. Each wall stores local Joule heat less transfer. Flow allocation is proportional to free area from the previous clipped Voronoi layout using [ENEA geometry](https://www2.enea.it/it/Ricerca_sviluppo/documenti/ricerca-di-sistema-elettrico/nucleare-iv-gen/2014/rds-par2014-218.pdf/at_download/file#page=7). The neighbour exchange fraction is fitted as described above. The 80 J/K per pin is an unmeasured assumption. There is no resolved wire swirl, local pressure solution or CFD. Local temperatures are especially uncertain under concentrated heating.

The [ENEA design report](https://www.ricercasistemaelettrico.enea.it/archivio-documenti.html?catid=373&id=1954%3Asistema-di-alimentazione-e-controllo-potenza-impianto-nacie&task=download.send) underlies the approximate resistance curve from the prior model. The limits of 100 V, 2900 A, 152 A per branch and 12.35 kW per branch are simplified design caps. The 152 A value is a protection proxy. Above 550 °C the curve is held at 0.635 ohm. Over-range results, including the ADP06 hot wall and part of the compensated fault transient, are diagnostic only. These calculations do not establish safe operating points.

## Numerical and experimental checks

The loop uses a first-order partitioned integrator with implicit local wall-fluid exchange, implicit quadratic drag and explicit transport. Default step is 0.05 s, and the run stops if the step is too long for the number of cells. Stored energy rates plus water removal and leg loss must match active, meter and preheat input each step. The maximum residual was below 0.001 W. With the earlier 3-cell version, repeating with 0.1 s instead of 0.2 s changed sampled active outlet temperatures by less than 0.8 °C in ADP00, ADP06 and the default fault pair. The same test did not validate peak wall temperatures.

The RK4 fixed-flow solution matched 760 OpenModelica pin records within 0.00021 °C. This checks the port only. The closed-loop comparison is in loop_results/paper_check.csv. ADP00 flow is fitted. ADP06 final rise is 140.18 K versus measured 130.1 K, or 133.83 K with measured duty interpolation. The main ADP06 active outlet peak is about 425 °C versus the paper's approximate 400 °C at TP102, which is downstream of the active outlet. Neither timing nor local temperatures should be treated as validated.

Each loop CSV reports one-second values. The corresponding _pins.csv records selected snapshots. active_input_kW is the heating assigned to the active length. hx_kW is transferred into the secondary water. water_removed_kW is net export through its flow boundary. The difference is water storage. The primary energy balance excludes electrical heat dissipated outside the fluid system. The fixed-flow results use separate output files and do not model gas shutdown.
