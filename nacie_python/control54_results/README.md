# Studies on the 54-channel model

Run 24–25 December 2026 with control54.py (3 hours on 18 processes). It replaces the older numbers in hotspot_study, mpc_study and sweep_final. The Studies tab of dashboard/test.html shows the same data.

Pins fail at -200 s, outer pins first. Gas lift stops at 0 s. Each run ends at 4000 s. The 500 °C limit is an illustration, not a facility limit.

## Findings

* **Holding 30 kW without a limit.** The peak wall passes 500 °C from 9 failed pins and 550 °C from 12. The highest is 614 °C at 16. At 17 and 18 the supply limits cut the power to 24.7 and 12.4 kW.
* **Fixed voltage.** The peak falls with every failure, from 442 °C to 324 °C, because total power falls.
* **500 °C limit, no delay.** The peak stays at or below 494.8 °C in every case from 8 failed pins. Full 30 kW returns by the end up to 13 failed pins. From 14 the power stays lower: 28.7, 27.0, 24.8, 22.3 and 12.35 kW at 14 to 18. At 18 the supply sets the final power, not the temperature limit.
* **500 °C limit, 2 s delay, plain feedback.** It passes 500 °C at 12 to 17 failed pins, for 53 s in total. The highest peak is 511 °C at 17.
* **500 °C limit, 2 s delay, predictive control.** The peak stays at or below 495.0 °C in all 19 cases when the controller knows the real heat conduction between channels.
* **Predictive control with the wrong conduction.** Assuming twice the real value, it passes 500 °C in 5 of 6 cases, up to 525 °C, for over an hour at 15 and 17 failed pins. Assuming half, it stays below but gives less power. Correcting the forecast with measured temperatures fixes both: no case above 500 °C in 12 runs, highest 496.4 °C.
* **Failure order.** With the centre pins failing first and no limit, 18 failures reach 552 °C against 511 °C for outer pins first.

## Against the older model

Result | Older model | 54 channels
---|---|---
First failure count above 500 °C, 30 kW held | 4 | 9
Highest peak, 30 kW held | 956 °C | 614 °C
Failure counts that recover 30 kW under the limit | up to 9 | up to 13
Feedback with 2 s delay, cases above 500 °C | 13 | 6
Predictive control, highest peak | 495.0 °C | 495.0 °C

The older model also had a faster gas rundown, other loop masses and a different heat exchange between pins, so this is not the effect of the channels alone.

## Limits

* The controller sees every calculated wall temperature exactly. A real one would have a few sensors.
* The control margin is 5 °C. The model's mean error in the blind test was 10–14 °C, and single sensors were up to 56 °C off. The results compare controllers. They do not show that a real heater stays below 500 °C.
* Electrical changes are instant, apart from the stated command delay.
* Halving the time step changed the peaks of the 500 °C limit runs at 5, 12 and 18 failed pins by less than 0.1 °C.
* All 19 pins failed gives no result. The flow stops, which the model does not cover.
* Resistance data end at 550 °C, so higher peaks are less certain.

Files: sweep.csv, hotspot.csv, delay.csv and mpc.csv hold one row per run. In sweep.csv, above550_steps counts steps of 0.05 s.
