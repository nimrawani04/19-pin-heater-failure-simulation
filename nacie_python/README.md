# NACIE-UP in Python

Python 3.9+ with no third-party packages. From this directory run

    python loop.py
    python nacie.py
    python verify.py
    python test_model.py

The two solvers write separate folders. Open loop_results/graphs.html and loop_results/viewer.html offline. Each viewer has a section map and a rotatable 3D projection with compressed axial scale. Times in the loop viewer are selected snapshots, not uniformly spaced. Open results/viewer.html for the original 0–19 failure sequence. The default results are included. Use --out to preserve them during new runs.

## Examples

    python loop.py --pins 1 --trip -200 --out center
    python loop.py --pins 8,9,10,11,12 --step 0.025 --out fine
    python nacie.py --order 1,7,19 --failures 3 --out custom

The first two rerun the paper cases plus two loop fault scenarios. --pins opens all listed pins simultaneously at --trip seconds relative to gas shutdown. The last command changes the sequence of the fixed-flow study. Run --help for parameter options. verify.py expects the original default outputs. test_model.py checks loop.py against published flows, temperatures and peak times. The reference data are the exported PinField OpenModelica snapshots, not experimental measurements.

## Scope

The main paper is [Marinari et al., Nuclear Engineering and Design 343, 166–177 (2019)](https://doi.org/10.1016/j.nucengdes.2018.12.024). Read Fig. 1 for topology, Figs. 2–3 for numbering, section 3 for the protocol, section 4 for energy accounting and Tables 2–7 for measurements. The paper did not test the simulated pin-opening sequence. ADP06 intentionally powered only pins 1–7.

nacie.py is the direct reduced-order port. Three metal cells and three fluid cells per pin give 114 thermal states. Each pin has three series resistance contributions, each equal to one third of the full-length resistance evaluated at its local temperature. Working branches are in parallel. An open pin remains in the coolant. Its metal can store or release heat. The default sequence is 8–19 then 2–7 then 1. Every count has 40 s at 30.521852 V, then 40 s of 30 kW demand with electrical caps. Samples at 38 and 78 s match PinField. The trace includes both sides of switches. Time integration uses RK4, 0.04 s default. The start at 270 °C metal and 250 °C fluid is illustrative.

loop.py is a second, coupled model. The primary LBE path is return leg → thermal flowmeter → preheated region → 19-pin active region → hot riser → two counterflow exchanger cells → return leg. The secondary water circuit ends at a prescribed regulated supply of 170 °C and 10 m³/h at the paper's 16 bar. Water outlet temperature is computed. Pressure is a boundary specification only. No secondary pump, pressure dynamics, external chiller, detailed cover gas or expansion tank dynamics are calculated. The two exchanger cells approximate the aggregate transfer path, not separately identified hardware sections.

## This version (December 2026)

loop.py now uses sourced loop dimensions and separates three kinds of cross flow. Values and sources are at the top of loop.py and in ../research.

What | Before | Now | Basis
---|---|---|---
Hydraulic diameter | 5.33 mm | 3.836 mm | definition behind the published Nusselt numbers
LBE in the loop | 390 kg | 1,510 kg, with a separate 190 kg riser | INL model dimensions
Loop length over section | 6,500 1/m | 11,240 1/m | INL model dimensions
Hall temperature | 25 °C | 10 °C | IAEA FR26-509
Density slope | 1.3236 | 1.293 kg/(m³ K) | NEA handbook 2015
Neighbour exchange | 0.20 per 0.2 m, all proportional to flow | 0.0655 per 0.2 m plus 13 W/(m K) of conduction | Cheng-Todreas, and a fit to ADP06 and ADP10
Edge flow around the wrapper | none | 0.135 of axial speed, clockwise on the ENEA map | Cheng-Todreas, direction from ../research/wire_direction.py
Gas-lift decay | 20 s | 55 s | fit to the measured peak times

Loop() uses these values by default with 3 axial cells. loop.py, sweep.py and the checks use 12. nacie.py is unchanged and keeps its own earlier values.

An upwind cell holds the coolant temperature at its downstream face. The _pins.csv files and viewer therefore report values interpolated to the thermocouple planes A, B and C (38, 300 and 562 mm).

RMS difference from the thermocouples in ENEA ADPFISS-LP2-153, in °C, over 47 to 62 sensors. Run python compare_tc.py to repeat it. It writes loop_results/tc_check.csv.

State | ADP10 before | ADP10 now | ADP06 before | ADP06 now
---|---|---|---|---
Gas on | 4.8 | 4.2 | 12.1 | 10.8
Peak after shutdown | 12.7 | 7.7 | 53.3 | 19.4
Gas off | 6.1 | 5.2 | 33.8 | 14.7
Hottest sensor, measured 436 and 531 | 449 | 433 | 604 | 518

Conduction and gas-lift decay were fitted to these same data, so this table shows fit quality, not a prediction. Largest single errors are 17 °C in ADP10 and 50 °C in ADP06. Pins 2-7 are nearly identical in the model, so it cannot show that the S2 side runs hotter than S5. The blind prediction for ADP07 is in ../research/ADP07_prediction.md. Do not refit anything to ADP07 before it is scored.

## 54-channel model

channels.py replaces the 19 liquid cells around the pins with ENEA's 54 channels, S1 to S54. The loop around the bundle is the same. It adds three things:

* **Wires push liquid sideways** between pins at 6.5% of the upward speed, in a direction that turns with the wires. Along the wall the liquid also circles the bundle.
* **The steel wrapper stores heat**, about 3,600 J/K. It lowers the peaks after gas shutdown. Sizes are published and nothing was fitted for it.
* **Pin heat capacity is 70 J/K**, from the pin layers in ../research/PIN_DATA.md, instead of 80.

RMS sensor error, °C | ADP10 on | peak | off | ADP06 on | peak | off
---|---|---|---|---|---|---
19 cells, loop.py | 4.2 | 7.7 | 5.2 | 10.8 | 19.4 | 14.7
54 channels, channels.py | 3.2 | 6.6 | 3.5 | 10.8 | 18.1 | 12.8

Hottest sensor: 438 °C in ADP10 (measured 436) and 536 °C in ADP06 (measured 531). Four values were fitted to these tests: conduction 21.3 W/(m K), sideways speed 0.065, wire angle 201° and gas-lift decay 40 s. This is fit quality, not proof. The published flow split between channels (0.90 inside, 1.12 at the edge) fitted worse than equal speed, so it is not used. Clockwise wires fit only slightly better than anticlockwise (8.5 against 8.9 °C). Flow shifting towards hot channels is not modelled.

    python test_channels.py
    python channels.py
    python channel_map.py

Halving the time step changes sensor values by at most 0.02 °C. Using 24 slices instead of 12 changes them by at most 4.7 °C.

channels.py compares both models with every sensor. channel_map.py writes ../dashboard/channels.html. A run takes about four minutes, against one for loop.py. loop.py stays as it is until ADP07 is scored, because the first locked prediction depends on it.

## End-to-end tests

* ADP00 runs all 19 pins at 30 kW. ADP06 keeps the central seven powered at 30 kW. The main comparison uses the ADP00 heat shares, flows and inlets in both, with no adjustment to force agreement for ADP06.
* ADP06_replay is set to the measured ADP06 flows, inlet temperatures, active power, preheat and meter duty. Only the bundle temperatures and the transient are then a test. compare_tc.py uses it the same way.
* fixed and compensated start from the same healthy 30 kW prehistory. In the default cases, pins 8–12 open at −200 s. That time and pattern are illustrative. Fixed voltage then uses the earlier bundle reference. Compensation computes the voltage from parallel conductance and ratings. There is no regulator delay, hardware interlock model or temperature trip.
* Runs start at −2500 s for equilibration. Output covers −500 to +4000 s like the paper. The 10 normal L/min injection command goes to zero in 1 s. The effective lift head falls to zero over 55 s, fitted to measured peak times. The [INL ADP10 example](https://virtualtestbed.inl.gov/lfr/nacie/nacie.html) assumes 20 s. The liquid flow is solved, not prescribed.

## Equations and estimates

Flow momentum uses inertia times d(mass flow)/dt = buoyancy + lift − drag coefficient times mass flow squared. Buoyancy uses g × 5.5 m × 1.293 × (riser − return leg). The height is from Fig. 1. Drag and initial lift are calibrated from ADP00 1.31 and 2.56 kg/s. The inferred conductance of each exchanger cell follows a power law in flow that gives the published inlet temperatures (IAEA FR26-521, Table 2). Hydraulic inertia 11,240 per metre and primary masses of 190 kg in the riser, 220 kg in the rest of the hot leg, 450 kg per exchanger cell and 200 kg in the return leg come from the INL model dimensions. Hot-leg loss of 10 W/K, water mass 8 kg per cell, water density 900 kg/m³ and heat capacity 4380 J/(kg K) are engineering assumptions. They affect transient timing and overshoot. The initial and final measured ADP00 preheat and meter duties are interpolated with flow. Preheat scales with electrical power. Unassigned electrical losses leave the model. Heat from the meter is external.

The LBE heat capacity 147.02691 J/(kg K) is inferred from 27.1 kW, 2.56 kg/s and 72 K. Density for thermal storage is fixed at 10370 kg/m³. The [OECD/NEA handbook](https://tdb.oecd-nea.org/upload/docs/application/pdf/2024-01/7268-lead-bismuth-2015.pdf#page=127) supplies the conductivity curve in kelvin. The wall conductance is Nu k π D dz / Dh, with D 6.55 mm and Dh 3.836 mm. nacie.py still uses 5.33 mm, which leaves out the wires. The loop interpolates Nu from 4.4 to 5.0 using ADP00 section B in Tables 4 and 5. Initial and final values of the base model are identical across power patterns for some bulk observables because the total active power is the same.

Each local fluid equation sums axial enthalpy transport, pairwise neighbour mixing and conduction, edge flow between outer pins and wall transfer. Each wall stores local Joule heat less transfer. Flow allocation is proportional to free area from the previous clipped Voronoi layout using [ENEA geometry](https://www2.enea.it/it/Ricerca_sviluppo/documenti/ricerca-di-sistema-elettrico/nucleare-iv-gen/2014/rds-par2014-218.pdf/at_download/file#page=7). The conduction between neighbours is fitted as described above. The 80 J/K per pin is an unmeasured assumption. It equals a solid steel pin. The heat capacity of the wrapper is not modelled. Wire position, local pressure and flow redistribution by buoyancy are not resolved. Redistribution would change the ADP07 values by up to about 14 °C. Local temperatures are especially uncertain under concentrated heating.

The [ENEA design report](https://www.ricercasistemaelettrico.enea.it/archivio-documenti.html?catid=373&id=1954%3Asistema-di-alimentazione-e-controllo-potenza-impianto-nacie&task=download.send) underlies the approximate resistance curve from the prior model. The limits of 100 V, 2900 A, 152 A per branch and 12.35 kW per branch are simplified design caps. The 152 A value is a protection proxy. Above 550 °C the curve is held at 0.635 ohm. Over-range results, including the ADP06 hot wall and part of the compensated fault transient, are diagnostic only. These calculations do not establish safe operating points.

## Numerical and experimental checks

The loop uses a first-order partitioned integrator with implicit local wall-fluid exchange, implicit quadratic drag and explicit transport. Default step is 0.05 s, and the run stops if the step is too long for the number of cells. Stored energy rates plus water removal and leg loss must match active, meter and preheat input each step. The maximum residual was below 0.001 W. Halving the step to 0.025 s changes thermocouple values by at most 0.06 °C, including peaks. Using 24 axial cells instead of 12 changes them by at most 3.4 °C.

The RK4 fixed-flow solution matched 760 OpenModelica pin records within 0.00021 °C. This checks the port only. ChannelLoop54.mo, the 54-channel model in OpenModelica, matches channels.py within 0.25 °C and 0.003 kg/s for five failed pins at 30 kW. The closed-loop comparison is in loop_results/paper_check.csv. ADP00 flow is fitted. ADP06 final rise is 140.2 K versus measured 130.1 K, or 129.9 K with measured duties. The lowest flow after shutdown is 1.03 kg/s in ADP06 (measured 1.01) and 1.01 kg/s in ADP10 (measured 0.985), about 20 s earlier than the flowmeter shows. The blind test ADP07 was passed (../research/ADP07_prediction.md). Single sensors can still be off by 50 °C under one-sided heating.

Each loop CSV reports one-second values. The corresponding _pins.csv records selected snapshots. active_input_kW is the heating assigned to the active length. hx_kW is transferred into the secondary water. water_removed_kW is net export through its flow boundary. The difference is water storage. The primary energy balance excludes electrical heat dissipated outside the fluid system. The fixed-flow results use separate output files and do not model gas shutdown.
