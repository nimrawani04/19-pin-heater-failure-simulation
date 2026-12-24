# Predictive compensation under delayed thermal control

> **These results use the earlier version of the loop model.** It has since been corrected in nacie_python and gives lower temperatures after gas shutdown. Use the rerun on the 54-channel model instead: [results](../nacie_python/control54_results/README.md).

![Comparison](comparison.png)

With a 2 s command delay, MPC kept the peak wall temperature at or below 495.0 °C in all 18 partially powered fault cases. Delayed local thermal feedback exceeded the illustrative 500 °C ceiling in 13 cases, at 6–18 failures, for a total of 129.0 s across these independent runs. Its highest peak was 529.5 °C at 18 failures. Constant power crossed the ceiling from four failures onward. Constant-power peaks from seven failures onward exceed the 550 °C resistance data. The electrical energy delivered by the two thermal controllers differed by at most 0.022 kWh per run.

## Change from the earlier study

The plant now has 12 axial cells per pin and a neighbour exchange of 0.20 per 0.2 m, fitted to the ADP06 pin 3 thermocouples. The earlier version used 3 cells and 0.05 and is kept in MPC_study.zip.

Result with 2 s delay | Earlier | Refitted
---|---|---
MPC cases above 500 °C | 17 and 18 failures | none
Delayed feedback cases above 500 °C | 15 | 13
Delayed feedback time above 500 °C | 194.6 s | 129.0 s
MPC mean power at 12 failures | 14.98 kW | 22.16 kW
Peak before the first command acts, 17 failures | 505.4 °C | 463.0 °C

The earlier finding that a 2 s delay makes the ceiling unreachable at 17 and 18 failures does not hold in the refitted model.

## Checks

![Delay comparison](delay.png)

MPC peaks with a 1 s delay were the same as with 2 s in the five tested cases (5, 12, 16, 17, 18). This is expected here, because the predictor is an exact copy of the plant and cancels the delay completely. It is not evidence that real hardware would tolerate a longer delay. Halving the integration step changed the four checked MPC peaks by less than 0.01 °C. Feedback updated at 1 Hz, matching the MPC rate, crossed the ceiling at 5–18 failures.

## Wrong mixing value in the predictor

![Mismatch](mismatch.png)

MPC only holds the ceiling when it does not overestimate mixing. All runs use a 2 s delay. Wall temperatures and flow are still measured perfectly, so only the mixing value is wrong.

**Heater at 0.2, MPC assumes something else (1–18 failures)**

MPC assumes | Cases above 500 °C | Highest peak | Power effect
---|---|---|---
0.1 | 0 of 18 | 488.3 °C | up to 2.6 kW less mean power (10 failures), up to 22% less (18 failures)
0.2, correct | 0 of 18 | 495.0 °C | reference
0.4 | 15 of 18, from 4 failures | 568.9 °C | more power, because the ceiling is not held

**MPC assumes 0.2, heater is something else (5, 9, 12, 15, 17 and 18 failures)**

Heater mixing | MPC cases above 500 °C | Highest MPC peak | Feedback cases above 500 °C | Highest feedback peak
---|---|---|---|---
0.1 | 6 of 6 | 574.0 °C | 6 of 6 | 521.4 °C
0.4 | 0 of 6 | 486.9 °C | 5 of 6 | 537.7 °C

When mixing is overestimated, MPC is worse than plain delayed feedback. At 12 failures with a 0.1 heater it spent 3,179 s above 500 °C, against 13.9 s for feedback. Feedback overshoots and then settles at 495 °C. This MPC has no correction for a persistent prediction error, so it repeats the same mistake at every update. With the correct 0.1 value, MPC held 495.0 °C in all six cases.

Assuming low mixing is therefore the safer choice, at a cost in power. Some of these peaks lie above the 550 °C resistance data.

## Correcting the forecast with measured error

At each update the controller now replays its forecast from up to 4 s earlier, using the commands that were really applied. It compares the result with the measured temperature of every wall cell and adds the difference to the new forecast. The runs are in corrected.csv.

Heater mixing | MPC assumes | Cases | Above 500 °C, before → after | Total time above, before → after | Highest peak, before → after
---|---|---|---|---|---
0.2 | 0.4 | 18 | 15 → 2 | 34,269 s → 5.4 s | 568.9 → 524.3 °C
0.1 | 0.2 | 6 | 6 → 3 | 17,723 s → 7.0 s | 574.0 → 548.0 °C
0.2 | 0.1 | 18 | 0 → 5 | 0 → 8.6 s | 488.3 → 506.6 °C
0.4 | 0.2 | 6 | 0 → 1 | 0 → 0.5 s | 486.9 → 500.2 °C

The long overheating is gone. Two short overshoots remain.

- **Just after the fault, at 15 to 18 failures with mixing overestimated.** The first commands are chosen before any error has been observed. In four cases this peak is higher than with plain feedback.
- **During gas rundown, at 14 to 18 failures with mixing underestimated.** The correction removes the accidental safety margin and lags the falling flow.

With the correct mixing value the four matched cases are unchanged. Halving the time step changed four checked peaks by at most 0.4 °C. The time above 500 °C is less certain: it rose from 2.2-3.1 s to 4.0-4.6 s in the three checked cases that crossed the ceiling.

These runs use the parameters from before the source search in ../research. They are provisional until the model is updated.

## Limits

MPC holds a 5 °C margin below the ceiling, while the refitted model misses unfitted heated-pin thermocouples in ADP06 by about 20 °C RMS. The mixing value is also untested at natural-circulation flow. The zero-crossing result therefore applies to the model, not to the facility. The mismatch test below shows how much depends on it.

Open [the explorer](explore.html) for individual transients and [the methods](Method.md) for assumptions and reproduction. The [comparison table](comparison.csv) includes every count.
