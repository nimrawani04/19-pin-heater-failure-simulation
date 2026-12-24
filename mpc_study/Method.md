# Delay-aware MPC for a 19-pin heater

## Experimental design

This is a numerical comparison using the existing Python model of the NACIE-UP heater and coolant loop. The simulated open circuits and control laws are study scenarios. [Model notes](Model_notes.md) document the inherited physical inputs, fitted parameters, and discrepancies with the experimental data. Local wall temperatures still differ from unfitted heated-pin thermocouples in ADP06 by about 20 °C RMS.

Each case equilibrates with 19 heated pins from −2500 s until −200 s. A single fault opens the first f pins in order 8–19, 2–7, 1. Each count starts independently. Failed heaters stay in place. Gas lift starts its modeled 20 s rundown at 0 s. The primary lead-bismuth mass flow evolves with buoyancy and drag. The return leg, secondary water and heat exchanger remain coupled. Results cover −200 through +4000 s. The initial temperature of the walls explains the nonzero peak with all pins open.

The refitted model has 12 axial cells per pin, giving 228 wall and 228 liquid cells. Neighbour exchange is 0.20 per 0.2 m, fitted to the ADP06 pin 3 thermocouples. The earlier study used 3 cells and 0.05 and is kept in MPC_study.zip. Reported zones are thirds of the heated length. Active heat is 90% of electrical input. Electrical heating, heat transferred to the liquid, and water-side heat export differ during transients. The study uses instantaneous electrical protection and regulation, exact state information, and a pure transport delay on the thermal voltage cap. The delay queue initially holds 100 V, so no protective thermal restriction acts until the delay has elapsed. The controller learns the fault at onset and knows the gas schedule. Changing this initialization, forecasting errors, measurement filtering or power-supply ramp limits can change the result.

## Algorithms

1. Constant power requests 30 kW subject to the inherited bus and branch caps. There is no delayed thermal command. Branch resistance is temperature dependent and clamped above 550 °C. Predictions above that range are diagnostic. A 1300 °C numerical guard exists but no run reaches it.
2. Local thermal feedback uses the earlier slope limit dT/dt ≤ (495 − T)/2 at every powered cell. It computes the tightest equivalent common voltage limit from present wall heating and cooling, every 0.05 s. Its command then waits in the delay queue. A separate run holds each feedback command for 1 s to match the MPC update rate.
3. Delay-aware nonlinear MPC updates once per second. It advances a copy of the full plant through all irrevocable queued commands. From that forecast state it searches for the largest constant squared voltage cap over another 2 seconds such that every predicted wall cell is at or below 495 °C at every integration step. Thus the main prediction covers 4 seconds, of which only the final 2 seconds can be influenced. Only the first second of the optimized move is enqueued before re-solving. It reuses a solution at numerical equilibrium, with explicit updates during gas rundown.

The one-dimensional move-blocked optimizer brackets the cap squared in [0, 10000] V² and uses safeguarded secant iterations. It returns the feasible lower side assuming local monotonicity. If even zero voltage violates the prediction, the fallback is zero voltage for the next move and an infeasibility flag. Existing queue violations cannot be undone. The 30 kW regulator can always lower the applied voltage. The objective favors high requested power in the short horizon and does not establish globally optimal energy, smooth actuation or a formal safety guarantee. All pins open bypasses optimization since current is zero.

## Interpretation and limitations

The 500 °C screening ceiling and 5 °C design margin are illustrative. The predictor uses the same equations and parameters as the plant. The main comparison tests delay compensation under matched model assumptions. mismatch.py changes only the mixing value, either in the predictor or in the plant. Location uncertainty, unmodeled flow redistribution, sensor error, supply dynamics, delay jitter and computational deadlines are outside the experiment. The reported exposure is a count of above-ceiling integration samples multiplied by the integration step, so subsecond values are resolution-sensitive. Isolated high-temperature samples should be interpreted with the timestep check. Temperatures represent cell averages, not pointwise material maxima.

## Reproduction

Use Python 3.9 or later with the standard library, from this folder. Run the following commands in order.

    python mpc.py
    python mpc.py checks
    python mpc.py matched
    python verify.py
    python plots.py
    python mismatch.py
    python mismatch.py corrected
    python plot_mismatch.py

The base sweep has 60 runs, covering the intact case and every failure count for each controller. The checks include 10 shorter-delay trials at counts 5, 12, 16, 17 and 18, and four finer-step MPC runs at counts 5, 12, 17 and 18. The 20 matched-rate trials change only thermal feedback update frequency. The Excel-compatible CSVs use a decimal point. The Python plot script generates both SVGs and an offline HTML explorer. PNG files are browser renderings of the SVGs.

* comparison.csv gives one row per failure count. The post-3-second peak uses saved samples starting 3 s after pin failure. Full-run peaks use every integration sample.
* summary.csv, checks.csv and matched.csv contain controller, status, delay, integration frequency, initial delay peak, infeasibility count, energy balance, peak location, exposure, energy and final conditions. Blank full-run metrics mean a cutoff, never zero power.
* mismatch.csv has 72 runs with the same columns plus the true and assumed mixing. Its trace names end in those two values.
* corrected.csv has 56 runs with the prediction-error correction: 48 wrong-mixing cases, four matched cases and four half-step checks.
* traces/ filenames encode mode, failure count, delay and integration frequency. The first 15 s after the fault and −5 to +160 s are logged at integration resolution. Remaining intervals are logged every second. The explorer further samples the late part at 10 s. Hover for sample values.
* The integration interval is 0.05 s, or 0.025 s for refinement. Electrical energy integrates the left endpoint of each interval. Mean power divides integrated electrical energy by 4,200 s.
