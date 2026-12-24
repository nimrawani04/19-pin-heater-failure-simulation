# Electrical heater failure study

## Research and choice of model

The question is how much heat is generated for a known count of disconnected pins. An equal-resistance circuit gives a direct, testable answer under specified wiring. A trained model would add uncertainty without independent observations. The reverse problem of detecting a fault from measurements is separate.

* [Marinari et al., Nuclear Engineering and Design 343 (2019), 166–177](https://doi.org/10.1016/j.nucengdes.2018.12.024) is the source of all physical inputs. See the supplied PDF, pp. 3–6, Fig. 3, Tables 2–3 and sections 2–4. ADP06 deliberately energised only pins 1–7. It represents the active pattern of 12 inactive outer pins, without testing an electrical fault.
* [Eurotherm TE10S, p. 13](https://www.eurotherm.com/?wpdmdl=28848#page=13) describes impedance monitoring for partial load failure. For the ideal parallel model, estimate the failed count from 19 × [1 − (I/V)/(I₀/V₀)]. This requires nonzero voltage and stable resistance. One failure changes conductance by 5.26%. Aggregate readings cannot locate the failed pin. No particular instrument sensitivity is assumed.
* [IAEA FR26, 2026 benchmark](https://conferences.iaea.org/event/436/contributions/38354/attachments/22662/39349/FR26-509.pdf) uses ADP06 and ADP10 in its open phase. These thermal-hydraulic cases are relevant to temperature and flow validation. An open benchmark phase alone does not establish public access to raw electrical measurements. [Recent multiscale work](https://www.sciencedirect.com/science/article/abs/pii/S0029549325004789) addresses nonuniform heating. Local temperatures would need spatial pin positions, flow and heat transfer modelling.
* [Furlong et al., arXiv 2502.19357](https://arxiv.org/abs/2502.19357) combine physics and learning for critical heat flux in boiling systems. Their application differs from this electrical problem. A useful extension here would learn corrections to the estimated active heat from measured energy balances, with held-out runs for validation.
* [Zenodo HIFDA](https://zenodo.org/records/13884628) provides measured appliance current and voltage windows. These could test signal processing but lack the required 19-pin failure labels. I found no matching public measured electrical fault dataset in the reviewed sources. No ML model was trained.

## Reproduction and assumptions

Open heater.html offline. Run `python simulate.py` to regenerate cases.csv and the figures with matplotlib. The CSV uses unitless ratios, so 1 means 100%. Supplying a measured healthy bus voltage as the first argument creates cases_volts.csv. The simulator uses an illustrative 60-second interval to express energy. Change duration by multiplying kW by elapsed seconds for kJ.

Let n = 19 − f. Model all working pins as identical fixed resistors R connected in parallel. Open branches generate zero heat. Ignore supply impedance, temperature feedback and controller dynamics. Assume constant power in time and uniform generation over each working pin's heated length. Gaps remain at inactive locations. Series wiring, grouped feeds or a different control mode would change the predictions.

1. For a voltage ratio a = V/V₀, the live current per pin is a times its original value. Total current is a n/19 times I₀. Equivalent resistance increases by 19/n.
2. Joule's law gives P = n V²/R = n I_pin² R = 30 a² n/19 kW. For a measured healthy voltage V₀, I₀ = 30000/V₀ A and R = 19 V₀²/30000 Ω. The paper alone cannot identify V₀ and R separately.
3. At fixed voltage a = 1. Each failure removes 1.579 kW nominal and approximately 1.421 kW from the active region. For one failure the 60-second active energy falls from 1620 to 1534.74 kJ.
4. Restoring nominal power requires a = √(19/n). Total current then falls to √(n/19) of baseline even while live-pin current rises. For n = 0 recovery is impossible. The CSV field possible indicates mathematical solvability only.
5. Nominal wall flux = P/(n π D L), with D = 0.00655 m and L = 0.600 m. At 16 failures the required flux is 810 kW/m². At 17 it is 1215 kW/m², above the paper's approximate 1000 kW/m² maximum. No electrical ratings or thermal margins are inferred. Restoring spatial uniformity requires restoring the missing heat sources.

## Checks against the supplied paper

| Test | Active | Calculated / published nominal flux (kW/m²) | Measured active kW, initial / final | Model minus measured kW |
|---|---:|---:|---:|---:|
| ADP00 | 19 | 127.89 / 127.9 | 27.1 / 27.0 | −0.1 / 0.0 |
| ADP06 | 7 | 347.12 / 347.1 | 26.8 / 25.4 | +0.2 / +1.6 |

The flux check verifies geometry and power accounting only. The constant 90% active fraction from section 4 gives 27 kW for both tests. The largest difference is 6.3% of the final ADP06 measurement. Remaining electrical heat is generated outside the active region. Restoring nominal power does not guarantee 27 kW in the active region.

The 40 CSV rows are simulated scenarios, including one impossible target. For a future training dataset, pair timestamped voltage, total and branch currents, control mode and confirmed pin states with flow, inlet and outlet temperatures and measured active heat. Keep whole runs and pin patterns separate across training and testing. Compare count error and heat error against the circuit and 90% baselines. Training and testing on this sweep alone would measure reproduction of the equations.
