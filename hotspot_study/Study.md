# Temperature-constrained compensation for a 19-pin heater

> **These results use the earlier version of the loop model.** It has since been corrected in nacie_python and gives lower temperatures after gas shutdown. Use the rerun on the 54-channel model instead: [results](../nacie_python/control54_results/README.md).

## Finding

With instantaneous state feedback, restricting the common voltage kept the hottest calculated wall cell below the illustrative 500 °C ceiling across the full outer-first sequence. A 30 kW demand with electrical caps alone first exceeded it at four failures. The thermal controller recovered 30 kW by the end for zero to nine failures. Ten through eighteen required sustained derating. With all branches open, electrical heating is zero and the peak reflects the initially hot walls.

![Controller comparison](comparison.png)

At five failures the original controller spent 27.5 seconds above 500 °C, peaking at 519.7 °C. Thermal control reduced that to zero and delivered 34.983 of 35 kWh of electrical energy over 4,200 seconds. The sampled minimum was 24.37 kW at 32 seconds after gas shutdown. Final electrical power recovered to 30 kW, with 27 kW of active heat and 1.31 kg/s primary flow. A steady-state comparison alone misses the excursion.

## Model update

These results use the refitted model: 12 axial cells per pin and a neighbour exchange of 0.20 per 0.2 m, fitted to the ADP06 pin 3 thermocouples. The earlier version used 3 cells and 0.05 and is kept in Hotspot_study.zip. Stronger mixing spreads heat to cooler channels, so peaks fall and more power can be recovered.

Outer-first case | Earlier | Refitted
---|---|---
First crossing of 500 °C without thermal control | 2 failures | 4 failures
Highest count recovering 30 kW with thermal control | 6 | 9
Peak at 5 failures without thermal control | 557.5 °C | 519.7 °C
Constrained mean power at 12 failures | 14.99 kW | 22.17 kW
Constrained mean power at 18 failures | 1.97 kW | 5.18 kW

The refitted model still misses unfitted heated-pin thermocouples in ADP06 by about 20 °C RMS, and the mixing value is untested at natural-circulation flow, where the peaks occur. A 5 °C control margin does not cover that error.

## Protocol and control law

The model builds on [Marinari et al.](https://doi.org/10.1016/j.nucengdes.2018.12.024). The fault sequence, controller and ceiling are study assumptions. See Model_notes.md for inherited parameter sources, calibration and discrepancies. The simulated fault cases are independent. The model equilibrates at 30 kW from −2500 to −200 s. At −200 s the first f branches open simultaneously in order 8–19, 2–7, 1. Gas lift head decays over 20 s starting at zero. End time is 4000 s. The return leg, liquid metal, exchanger, water and wall states evolve together.

Each pin has N = 12 axial wall cells. Each cell has local coolant temperature B, wall temperature T, wall capacity C, conductance G, and full-length equivalent resistance S(T). Branch resistance R is the mean of its N values. The model puts 90% of Joule heating in the active length.

    C dT/dt = 0.90 (V/R)^2 S/N − G(T−B)
    dT/dt ≤ (ceiling − margin − T)/tau
    Vcell = R sqrt(max(0, N [G(T−B) + C(ceiling − margin − T)/tau] / (0.90 S)))

This follows the general [control barrier function approach](https://arxiv.org/abs/1903.11199). At each step choose the smallest of the 30 kW demand voltage, electrical limits and every live cell's voltage bound. Use a 5 °C margin and tau of 2 s. A negative heat budget commands zero voltage and can indicate an infeasible slope constraint. All wall cells, including unpowered ones, count toward reported peaks. This instantaneous rule does not optimize total energy over the transient or guarantee actual equipment safety.

## Sensitivity and verification

* At 12 failures, mean power at ceilings of 475, 500 and 525 °C was 19.88, 22.17 and 24.53 kW. These ceilings test the tradeoff and are not equipment ratings.
* At the same count, opening pins 1–12 instead left more peripheral heaters operating and increased constrained mean power to 27.53 kW. A count alone cannot determine allowable power.
* Halving or doubling the neighbour mixing from 0.20 to 0.10 or 0.40 changed the 12-failure mean from 22.17 to 16.91 or 29.83 kW. This remains the dominant uncertainty. Local flow is area-weighted. Wire swirl and within-cell peaks remain unresolved.
* The base step was 0.05 s. At 5, 12 and 18 failures, halving it changed constrained peaks by at most 0.40 °C. Small overshoots of the internal 495 °C target occurred. The primary and secondary energy balance is checked at each step.
* The delay test queues the voltage command after applying the thermal bound, retaining instantaneous electrical limits and a 100 V initial queue. At 18 failures a 0.5 s delay gave 503.80 °C. At 2 s delay the peak reached 529.50 °C and spent 20.0 s above 500 °C. A half-step repeat at 2 s gave 529.11 °C. At 5 failures a 2 s delay stayed just below the ceiling at 499.66 °C. This delay model is illustrative. The base tests assume exact local states and immediate actuation.
* Resistance data end at 550 °C. Larger temperatures use a clamped resistance and are diagnostic only. Unconstrained outer-first peaks exceed 550 °C from seven failures upward. All runs completed. Crossing 500 °C occurs before that extrapolation. No simulated threshold establishes facility operating limits.

## Reproduction and interpretation

Run python study.py, python delay.py and python plot.py from this directory with Python 3.9+ and no external dependencies. The plot script regenerates comparison.svg. The PNG is a rendered copy. The first 40 rows of results.csv are matched base runs. Limit zero denotes electrical control alone. Later rows change ceiling, order, timestep or mixing. Mean power and energy use all steps after the fault. Final electrical and flow columns are at +4000 s. Peak refers to the maximum across time and all 228 wall cells. Traces are saved every second through +200 s and every ten seconds thereafter. File names encode pattern, failures, ceiling, steps per second and mixing. Delay tests are separate in delay.csv.

Open Controlled19.mo in OpenModelica. Keep compensate=true. Toggle constrained=false for the electrical baseline or true for thermal feedback. Set nFailed to 0–19. Its clock is shifted by +2500 s. The five-failure constrained example ran through 6500 s in the web simulator, with a 495.00 °C peak and 438.86 °C final wall temperature. Python gives the same values to 0.01 °C. Check that the simulator's stop time is 6500 s. The tables and plots come from Python. The continuous Modelica controller has no delay queue. Agreement at other failure counts has not been checked.

The priority for follow-up is to validate local temperatures and actuator latency against measurements, then retest a delay-aware controller with uncertain cooling and sensor errors.
