# Restoring heat after a pin outage

> **New chat** — Read [the current handoff](../../START_HERE.md) first. The first showable build is implemented in [index.html](../index.html). Older defaults and research phases below describe earlier work or future options.

**Research proposal for the IIT Bombay internship**  
NACIE-UP electrical heater simulator · 19 pins · Revision 3

**Start with one electrically heated pin.** Calculate its power, heating and cooldown. Check the axial profile against pin 3, then build the 19-pin bundle and compare how well different allocations restore its temperature pattern after an outage.

![Three compact maps of electrical power for a central outage](allocation.svg)

*Figure 1. Pin 1 off. Each compensated case sums to 30 kW. The circles show electrical power. No local temperature is inferred from their colour.*

## The decision in one minute

- **Start with power in watts for each pin.** Voltage, current and duty cycle depend on the supply and heater resistance. Add one electrical control model after the circuit is known.
- **Include coolant flow from day one.** Hold it at a measured value for a steady test. Later, predict it from the loop and gas command. A rising outlet temperature can indicate falling flow.
- **Keep equal sharing as the baseline.** It gives the smallest possible maximum pin load for identical pins. Try neighbours if the objective includes preserving local heating.
- **Judge temperatures at actual sensor locations.** Match the 19-pin reference in the same flow regime. An evenly coloured temperature map would be the wrong target because the original centre and edge already differ.
- **Keep the existing dashboard.** Use a separate calculation engine for batch studies. The small model runs comfortably in the browser. Native packaging can follow the research.

## What to bring to the first meeting

Show the pin 3 data on page 4 and the 72.0 K bulk result on page 6. Ask whether a 30 kW solution that shifts the local temperatures is acceptable.

**Development order** · Single-pin work starts on pages 2–4. The complete sequence is on pages 25–26. All settings are for offline simulation.

---

# Phase 1 · One electrical heater

## Implementation tracker · after the revision 3 print edition

### First showable build · 23 December 2026

- [x] Keep the original 3D viewport. Launch in numbered orthographic Detail using the standard Top view and make it the only outage selector. Separate camera reset from input reset. Keep the same results at all four scales.
- [x] Implement [the first model](FIRST_SHOWABLE_MODEL.md) with equal 30/N kW sharing, signed wall exchange, dry heating, a fixed wet inlet, 67 J/K estimated capacity and separate active, outside, coolant and storage balances. Above the illustrative pin limit warn without clipping. Keep time zero and exact final time.
- [x] Link wall and coolant plots to run-specific tables, three UTF-8 CSVs, standalone SVG and print-to-PDF. The dashboard opens with a completed 10 s all-on case. Pending edits leave completed results intact.
- [x] Apply the follow-up UI revision. Run setup and Run data use separate folder tabs aligned to the viewport. Keep the nominal setting in Settings & sources, the summary in Run data and interactive readings on inspection. Test camera fit, matched cap styling, FPS morph reversal, keyboard tab selection and fixed layout when annotations change.
- [x] Test six flows × 20 outage counts at 10.037 s. Peak residual ≤ 3.28 × 10⁻⁹ J. Reducing RK4 steps from 0.01 to 0.005 s changed wall values by ≤ 2.37 × 10⁻⁷ K. Three Node suites, four Chromium suites, the offline study and benchmark checks passed. See [test log](SHOWABLE_LOG.md) and [model notes](../docs/MODEL.md).
- [ ] Confirm the target and validate response times, spatial effects and power limits independently before optimization.

| Steady check at published flow | Reported kW / K | Simulated kW / K at 120 s |
|---|---:|---:|
| ADP00 assisted · 2.56 kg/s | 27.1 / 72.0 | 27.0 / 71.747 |
| ADP00 natural · 1.31 kg/s | 27.0 / 140.6 | 27.0 / 140.209 |
| ADP06 assisted · 2.66 kg/s | 26.8 / 68.4 | 27.0 / 69.050 |
| ADP06 natural · 1.33 kg/s | 25.4 / 130.1 | 27.0 / 138.100 |

The model uses the ADP00 derived constants for both patterns. ADP06 assisted starts from 2.56 kg/s equilibrium. In ADP06 natural flow the 90% assumption overpredicts pickup by 1.6 kW and rise by about 8 K. Equal h and uniform initial temperatures leave only two distinct wall histories. The demonstration cannot support spatial ranking or local sensor predictions. The original research sequence below still applies to validation work.

### Previous checkpoint

- [x] **Historical review demo in Test 1.** Use [one equation](SINGLE_PIN.md), T = T₀ + Pt/C, with 25 °C initially, assumed C = 80 J/°C, fixed 4 Ω, 1 s and no cooling. Edit voltage, current or total power. Report only temperature at A, B and C. Graph / CSV shares 101 samples at 0.01 s intervals. Detail uses each pin's assigned power in the same formula. The gas model stays separate.
- [x] Add a representative FPS toggle, orange spacer wires, smoother end views and an exploded loop. These are display changes only.
- [x] Default Full FPS uses the same scale on all axes. Side and top projections are checked with rendered measurements in tests/browser/viewer.test.py. The 670 mm terminal allocation remains an estimate. See [geometry notes](../docs/MODEL.md#fps-and-loop).
- [x] Retain rotation about the pin centre, staged isolation, orange 262 mm lead, information labels and three marker positions.
- [ ] Ask the professor which temperature, time span, electrical specifications and cooling conditions to represent before reintroducing complexity.

### Parked prototype and future work

The [earlier code, tests and equations](../archives/previous-pin-prototype.zip) are archived outside the active demo. The remaining research sections describe options for later phases. The revision 3 PDF predates this demo.

- Phase 1 previously supported normalized drives, duty, switch timing and optional resistance.
- Phase 2A previously tracked first-order heating, cooldown and energy balance.
- Phase 2B previously imposed a linear coolant field, sampled TC55–67 with optional uniform wall temperature, compared two reference profiles and exported traces and settings. The empirical data remain in pin3_profiles.csv.

- [ ] Establish the facility circuit, R(T), h, C and sensor response independently. Acquire synchronized power, local fluid and wall records. Verify the axial gradient and time constants before scoring.
- [ ] Resolve coolant energy transport and validate one pin before coupling pins. The showable dashboard uses a mixed stream with no transport delay.

**Finding.** Equal generation per metre and equal temperature are distinct assumptions. The prescribed coolant slope sets the entire axial wall slope in the independent-slice model. Both modes give the same mean temperature, so a mean alone cannot distinguish them.

**First deliverable.** Sweep one pin from off through several power settings, then switch it off. Plot commanded watts, active heat and stored heat against time. Pin 3 is the reference because we can compare the later axial model with 13 wall readings. Build this before connecting the other 18 pins.

## What the evidence supports

| Evidence | Implication for the model |
|---|---|
| [ENEA control report, pp. 24–25, Fig. 16](https://www.ricercasistemaelettrico.enea.it/archivio-documenti.html?catid=449&id=4754%3Aexperimental-test-on-the-hlm-facility-nacie-up&task=download.send#page=24) | ENEA describes separate control of pins, adjustable power and ramps. Use one power command per simulated pin. Verify allowed combinations and ramp rates separately. |
| [Batta and Class, facility description](https://link.springer.com/article/10.1007/s13369-024-09480-x) | Ohmic heaters, 250 kW maximum total heating power. Their multilayer model describes stainless cladding, insulation, an Inconel 600 tube and a copper core. The bundle rating cannot establish individual electrical limits. |
| Marinari et al. [R1, §§2–3] | 30,000 W distributed equally gives 1,578.95 W for each of 19 pins or 4,285.71 W for each of seven. These are nominal inputs derived from the test patterns. |

## Simplest defensible electrical interface

Start with an enabled flag and one nonnegative power command in watts. Assume ideal tracking. With the pin off, delivered power is zero. Without verified resistance, keep absolute voltage and current unavailable. The external helical wire spaces the pins. Its dimensions cannot give the heater resistance.

For an optional constant-resistance comparison let p = P / Pref and take Pref = 30,000 / 19 W. V/Vref = I/Iref = √p for the same resistive element under steady DC. Half the reference power requires 70.71% of reference voltage. With fixed on-state voltage, ideal pulsed heating instead gives Pavg = duty × Pon. Half duty means half the **on-state** watts.

**Data still needed.** I could not verify terminal voltage, current, hot or cold resistance, supply waveform, duty controller, channel ratings or ramp limits for these pins. Request the heater drawing, channel diagram and simultaneous real-power, voltage and current records at known temperatures. Until then, use normalized controls and clearly identify any hypothetical bounds.

---

# Phase 2 · Heat one pin and let it cool

## 2A · Separate power from temperature

The earlier legacy/heat_rod.py is an ideal steady conversion check. Extend it with one thermal state. Supply the local coolant temperature Tb as a fixed boundary. Use the measured outer diameter 0.00655 m and heated length 0.600 m. The cylindrical area A = πDL ≈ 0.01235 m² excludes the ends.

- **Electrical to active heat.** Set Qgen = ηP. Begin with η = 1 for an ideal balance. A second scenario can use 27.1/30 from the assisted ADP00 bundle. Applying this bundle fraction to one pin is an assumption.
- **Wall to coolant.** Use Qfluid = G(Tw − Tb), with G = hA in W/K. A lumped wall with heat capacity C in J/K obeys C dTw/dt = Qgen − Qfluid. G and C must be positive.
- **Exact step for constant inputs.** Teq = Tb + Qgen/G and τ = C/G. After Δt the wall is Teq + (Tw,old − Teq) exp(−Δt/τ). This model omits axial conduction and changes in coolant temperature.

No verified single-pin values of G and C have been established here. Start with dimensionless time t/τ and normalized rise G(Tw − Tb)/Pref. Plot physical seconds and degrees only with documented parameters. At equilibrium the ideal ADP00 electrical flux is 127.89 kW/m². With the bundle-derived fraction the active flux estimate is 115.52 kW/m².

**Pass checks.** From equilibrium with the coolant, a unit step reaches 63.2% of its final rise after one τ. After switch-off 36.8% of the initial excess remains after one τ. The electrical input falls to zero immediately. Heat release continues. Check that input energy equals fluid energy plus the change in stored energy.

## 2B · Resolve height before making 19 copies

Split the pin into axial cells. Start with uniform heating per metre and a prescribed local coolant profile. Scale C, G and watts by cell length. Sample the predicted wall at the 13 heights on page 4. A uniform coolant boundary and identical cells cannot reproduce the observed axial gradient.

Obtain local coolant temperatures or model adjacent passages before estimating h. Never assign all bundle flow to pin 3 or infer its coolant temperature from the same wall readings used to score it. Fit time constants only with a known transient input and synchronized temperatures. Replicate the tested component and connect it to shared passages in the next phases.

---

# Pin 3 · What can we actually use?

**Yes, the reference is available as plots.** R1 Figures 15 and 17 show experimental wall temperatures along one side of pin 3 in the initial gas-assisted state. The pin was heated in both cases. The surrounding pins and flow conditions changed. These are observations inside a bundle, not isolated-rod tests.

| TC | Height mm | Plane | ADP00 ≈ °C | ADP06 ≈ °C |
|---:|---:|:---:|---:|---:|
| 55 | 38.00 | A | 242 | 269 |
| 56 | 81.67 | – | 251 | 288 |
| 57 | 125.33 | – | 256 | 297 |
| 58 | 169.00 | – | 264 | 310 |
| 59 | 212.67 | – | 273 | 324 |
| 60 | 256.33 | – | 279 | 333 |
| 61 | 300.00 | B | 285 | 343 |
| 62 | 343.67 | – | 293 | 358 |
| 63 | 387.33 | – | 299 | 363 |
| 64 | 431.00 | – | 304 | 362 |
| 65 | 474.67 | – | 309 | 364 |
| 66 | 518.33 | – | 314 | 375 |
| 67 | 562.00 | C | 320 | 392 |

*Approximate experimental readings from the red square markers, rounded to whole degrees. The black markers show CFD. The sensor heights use 38 + j × 262/6 mm for j = 0 through 12. The first and last probes sit inside the active region.*

## How to use the data

1. Check the wall profile shape and temperature increase along the instrumented length. Compare each probe, the overall slope and departures from a straight line. A, B and C are useful alignment checks.
2. Keep ADP06 separate for a transfer check if ADP00 informs the model. A good match to this single side cannot establish circumferential uniformity, electrical resistance or thermal response time.
3. Use **research/pin3_profiles.csv** as provisional data. For reproducibility, the CSV records approximate vertical pixel centres counted from the top of the embedded images. For Figure 15 use 200 + (633.5 − y) × 200/616. For Figure 17 use 200 + (635.5 − y) × 300/617. Digitization adds uncertainty beyond the thermocouple accuracy.

The paper's §8 numbering overlaps. [Batta and Class, Fig. 4 and accompanying text](https://link.springer.com/article/10.1007/s13369-024-09480-x) confirm TC55–67 and describe separate experimental Excel time series. Those files are absent from the supplied material. Request the original sensor export and correction convention before quantitative calibration.

---

# What the experiment establishes

The 2019 paper studies uneven heating and the transition from gas-assisted to natural circulation in a lead-bismuth eutectic (LBE) loop. It examines both the whole loop and the small passages between heaters. The authors compare measurements with computational fluid dynamics (CFD). They did not test an automatic outage compensator. [R1, §§1–3, 9]

## Same nominal input, different results

| Case | Active pins | Flow kg/s | Rise K | Active heat kW | Preheat kW | Meter kW |
|---|---|---:|---:|---:|---:|---:|
| ADP00 assisted | 1–19 | 2.56 | 72.0 | 27.1 | 2.236 | 1.915 |
| ADP00 natural | 1–19 | 1.31 | 140.6 | 27.0 | 2.339 | 1.644 |
| ADP06 assisted | 1–7 | 2.66 | 68.4 | 26.8 | 2.508 | 1.933 |
| ADP06 natural | 1–7 | 1.33 | 130.1 | 25.4 | 2.675 | 1.652 |

*Tables 2–3 of R1. Each row has 30 kW nominal electrical input. The reported standard deviations for rise are 0.7, 0.3, 0.8 and 0.5 K respectively. The companion steady.csv includes uncertainties for the main energy terms.*

**Local evidence.** With only pins 1–7 on, S2, S5 and S22 ran hotter while S26 and S33 ran colder. At S22 the wall of inactive pin 16 could be cooler than the adjoining coolant. The wire induces secondary motion. Even a symmetric power pattern can produce asymmetric temperatures. [R1, Figs. 8–11, 18]

## Three plausible internship goals

1. **Recover the heat duty of an experiment.** Find the least demanding allocation able to maintain a specified electrical or coolant heat rate. A bulk model answers a first version.
2. **Keep data comparable after a fault.** Find which outage patterns distort the measured thermal field least. This makes best use of the instrumentation and is my recommended research question.
3. **Build a fast model for testing algorithms.** Compare a reduced model with the experimental benchmarks, quantify its error and establish which conclusions need CFD.

These are hypotheses about the assignment. The paper supports all three research directions but cannot tell us the professor's priorities. A useful negative result is identifying patterns for which the original state cannot be reproduced.

---

# Reconstructing the measured rise

The paper's inlet and outlet temperatures refer to the ends of the **600 mm active length**. They are inferred from measurements inside the bundle. TP101 and TP102 are separate loop stations. [R1, Fig. 1, Table 1, Fig. 16] [R2, §3.1.1]

## Step 1 · Match each reading to its passage

| Passage | Area weight | A at 38 mm | B at 300 mm | C at 562 mm |
|---|---:|---:|---:|---:|
| S2 | 0.058 | TC01 · 239.2 | TC06 · 281.3 | TC11 · 320.6 |
| S5 | 0.058 | TC02 · 234.7 | TC07 · 279.4 | TC12 · 312.0 |
| S22 | 0.346 | TC03 · 236.7 | TC08 · 276.1 | TC13 · 308.9 |
| S26 | 0.179 | TC04 · 232.8 | TC09 · absent | TC14 · 295.1 |
| S33 | 0.359 | TC05 · 236.1 | TC10 · 255.9 | TC15 · 284.9 |
| Weighted °C | 1.000 | **235.8155** | Incomplete | **298.6722** |

*Experimental column of Figure 16, ADP00 initial steady state. Intermediate digits support recalculation. These digits do not increase instrument precision.*

## Step 2 · Combine the five coolant probes

For each plane, **B(z) = Σ wₛ Tₛ(z)**. The weights account for represented passage area. S2 and S5 together represent 11.6%, S22 represents 34.6%, and S26 plus S33 represent 53.8%. They apply to this measurement layout. They are neither pin power shares nor a universal substitute for mass-flow weighting.

## Step 3 · Extend the line to both ends

- Slope g = [B(C) − B(A)] / (562 − 38) = 0.119956 K/mm.
- Tᵢₙ = B(A) − 38g = **231.26 °C**. Tₒᵤₜ = B(C) + 38g = **303.23 °C**.
- ΔT = 600g = **71.9733 K**, which rounds to Table 2's **72.0 K**.
- A plain mean of each five-probe group gives **78.3206 K** after the same extrapolation. That introduces a 6.35 K change through processing alone.

B is an independent profile check. TC09 is missing from this table. Leave the published-weight B estimate unavailable. If a reconstructed estimate is needed, show it separately with the method, uncertainty and coverage. Never substitute a zero.

---

# The other measurements

## Wall measurements need a separate path

The bundle has 15 coolant and 52 embedded wall thermocouples. The wall set comprises 13 positions on each of A, B and C and a further 13 along pin 3. Use TC16–28, 29–41 and 42–54 for the three planes, then TC55–67 at approximately 43.67 mm intervals. The line crosses A, B and C at TC55, 61 and 67. Count each probe once. The ranges in R1 §8 overlap in prose. R1 Fig. 16 and R4 clarify the mapping.

| Passage | A wall IDs | B wall IDs | C wall IDs |
|---|---|---|---|
| S2 | 16, 18, 24 | 29, 31, 37 | 42, 44, 50 |
| S5 | 17, 19, 20 | 30, 32, 33 | 43, 45, 46 |
| S22 | 21, 23, 26 | 34, 36, 39 | 47, 49, 52 |
| S26 | 27, 28 | 40, 41 | 53, 54 |
| S33 | 25 | 38 | 51 |

*Groups printed in Figure 16. TC22, 35 and 48 have no rows there. Keep any inferred assignments in src/viewer/geometry.js flagged until verified. Pin 3's longitudinal readings are a separate diagnostic.*

1. **Identify measurement depth.** Preserve raw junction temperature, corrected surface temperature and predicted temperature in separate fields. Confirm whether supplied values already include a correction.
2. **Correct only raw readings when justified.** ENEA gives a cylindrical conduction correction for embedded junctions, with outer radius R, sensor-centre depth δ, active length L and steel conductivity kₛₛ at the acquired temperature. [R2, Eq. 3]

**Twall = Tacquired − [Qpin / (2π L kₛₛ)] ln[R / (R − δ)]**

ENEA writes the uniform pin share as Q/M. Using local active heat Qpin under unequal heating is a proposed extension. Verify the radial heat path and sign. An unpowered pin can exchange heat. A 0.38 mm groove is not a measurement of δ. Do not correct the published table twice.

3. **Average within each passage first.** For S2 at A the listed walls average (245.2 + 245.7 + 243.3)/3 = 244.73 °C. The corresponding coolant is 239.2 °C. ENEA then combines the passage wall means using the same area weights when the metric is valid. Store the hottest individual wall separately.

---

# From power to coolant heat

## Keep an energy ledger

| Quantity | How to obtain it | What it tells us |
|---|---|---|
| Pnom | Measured electrical watts, ideally Σ Pᵢ | What the supply delivered |
| Qeff | ṁ cp((Tin + Tout)/2) (Tout − Tin) | Heat rate inferred across the active length |
| Qpre | ṁ cp((TP101 + Tin)/2) (Tin − TP101) | Heat added between TP101 and active inlet |
| Remainder | Pnom − Qeff − Qpre | Other losses and balance error at steady state |
| Qmeter | Separate measured input to the thermal flow meter | Extra loop heating upstream of the FPS |
| Energy in joules | Time integral of watts over a stated interval | Cumulative heat or electrical energy |

R1 Eqs. 1–2 use kg/s, J/(kg K) and temperature differences in K. Convert the property argument to kelvin. The meter lies outside the FPS electrical balance. In ADP00 assisted flow the remaining term is 664 W. In ADP06 natural flow it is 1,925 W. Avoid attributing this entire difference to a single mechanism.

## Independent check of the power calculation

Using the reconstructed inlet and outlet gives 540.394 K at the midpoint. The OECD/NEA heat-capacity correlation on page 9 gives 145.597 J/(kg K). At 2.56 kg/s, Eq. 1 yields **26.827 kW** versus the published **27.1 ± 1.053 kW**. The difference is −0.273 kW. Preserve it. Raw averaging windows, exact property implementation and unrounded inputs would be needed to isolate its cause.

The existing dashboard instead infers a constant heat capacity at each endpoint and uses Qeff/Pnom from ADP00. Those choices reproduce its calibration anchors by construction. For ADP06 they overpredict rise by 3.6 K assisted and 10.5 K natural. The real active fraction ranges from about 0.847 to 0.903 in these four states.

## Separate measurement from prediction

**Replay** computes heat from measured temperatures and flow. **Prediction** takes allocated power, independently specified losses, flow and inlet temperature and solves for outlet temperature. Feeding measured ΔT into the inferred heat rate and then recovering that ΔT verifies algebra only. During a transient the fluid and solids also store energy. ENEA reports an apparent discontinuity when using a steady balance during the transition. [R2, Fig. 6]

---

# Heat-transfer calculations

Use SI units internally. For the nominal geometry D = 0.00655 m, L = 0.600 m, pin spacing = 8.40 mm, spacer diameter = 1.75 mm and wire lead = 262 mm. Use the numerical geometry, independent of the visually compressed winding.

## R1 equations 3 to 8

| Expression | Implementation rule |
|---|---|
| Re = ṁ Dₕ,nom / (A μ) | Use the flow area and the nominal hydraulic diameter, with viscosity at the relevant plane temperature. |
| Pr = μ cp / k, Pe = Re Pr | k is coolant conductivity. Keep the material Prandtl number separate from a turbulence model constant. |
| q″ = Qeff / (N π D L) | Equal active pins only. For individual heat rates use q″ᵢ = Qeff,ᵢ / (π D L). The nominal proxy substitutes electrical watts. |
| hₛ = q″ / (Tw,ₛ − Tb,ₛ) | Average the bordering wall readings first. Evaluate the local coolant property at the passage temperature. |
| Nuₛ = hₛ Dₕ,nom / k | Local measurement. Section Nu uses the difference of section wall and coolant means, rather than averaging local ratios. |

The nominal fluxes for 19 and 7 equally powered pins at 30 kW are 127.89 and 347.12 kW/m². Corresponding assisted effective values are 115.52 and 310.09 kW/m². Store the definition with every flux.

## Property functions to implement and check

With T in kelvin, the 2015 OECD/NEA handbook, Table 2.19.3 [R5], specifies the following correlations. Lock the edition and reject extrapolation beyond the applicable range.

- cp = 164.8 − 0.0394 T + 0.0000125 T² − 456000 / T² in J/(kg K), 400–1100 K.
- μ = 0.000494 exp(754.1 / T) in Pa s, 400–1200 K.
- k = 3.284 + 0.01617 T − 0.000002305 T² in W/(m K), 403–1100 K.

Use A = 654.4 mm² as a **cross-study starting value** [R6]. Dₕ,nom ≈ 3.84 mm [R3]. Match the exact area and wire convention to the dataset. The whole-bundle hydraulic diameter, about 4.147 mm [R7], serves a different definition. Validate property and geometry choices against Tables 4–7 before fitting anything.

---

# Checks that prevent false conclusions

## When a heat-transfer number is meaningful

For ADP00 assisted flow, Tables 4–5 give section Nu of 8.5, 5.0 and 5.1 along A, B and C. The natural values are 6.9, 4.4 and 4.1. The assisted Pe values are 203, 195 and 186. Natural Pe falls to 105, 97 and 89. Check these trends and magnitudes separately from the bulk heat balance.

**For ADP06 the authors omitted overall Nu and reported local Nu only for S2 and S5.** S22, S26 and S33 border inactive pins. Assigning the average active heat flux to every wall would make these ratios misleading. For those channels return a reason with the empty value. Keep measured temperatures visible. Suppress a ratio when its temperature denominator is unresolved within uncertainty. [R1, Tables 4–7, §5]

## What to do with the other three equations

For lattice ratio x = pitch / D ≈ 1.2824, reproduce the following as comparison curves. They were developed primarily for bare bundles.

- **Eq. 9, Kazimi–Carelli** · NuK = 4 + 0.16 x⁵ + 0.33 x³·⁸ (Pe/100)⁰·⁸⁶. The reported range is 10 < Pe < 5000 and 1.1 ≤ x ≤ 1.4.
- **Eq. 10, Ushakov** · NuU = 7.55 x − 20 x⁻¹³ + [3.67/(90 x²)] Pe^(0.56 + 0.19 x). Range 10 < Pe < 4000 and 1.3 ≤ x ≤ 2.0. This bundle lies just below the stated pitch range. Flag the extrapolation, even though the paper plots it.
- **Eq. 11** · Nu = q″ Dₕ / [k (Twall − Tbulk)] at plane B is the CFD grid-study quantity. It uses a field average and the bundle diameter convention. Keep its results apart from the sparse probe estimate.

## Figure 16 as a regression test

The table gives 50 paired experimental and paper CFD numbers. With residual defined as CFD minus experiment, the reproducible subset has bias +3.94 K, RMS 5.54 K and maximum absolute error 13.5 K. Coolant RMS is 4.86 K across 14 points. Wall RMS is 5.79 K across 36. The authors report about 5 K and 15 K RMS for ADP00 and ADP06 overall. Those figures refer to their comparisons, not acceptance limits for our simulator.

---

# Choosing what to control

Set one primary objective and show the others as consequences. A successful run must say **which target it recovered, under which flow, and with what remaining error**.

| Target | Control quantity | Useful when | What can still differ |
|---|---|---|---|
| Electrical input | Sum of real pin powers | Checking an outage algorithm | Losses, local temperatures and coolant heat |
| Active heat | Qeff from a calibrated energy balance | Matching useful heat delivered to LBE | Electrical demand and outlet temperature at a new flow |
| Bulk rise | Tout − Tin at the heated ends | Repeating the original experiment at fixed flow | Absolute outlet temperature if Tin changes |
| Absolute outlet | Tout at a defined location | A downstream process requires a set temperature | Heat rate changes with inlet and flow |
| Local pattern | Differences from matched reference probes | Preserving the experiment after a failure | Unmeasured hotspots and power demand |
| Peak temperature | Maximum wall temperature over pins, height and time | Reducing the worst thermal excursion | Average error and exact pattern |
| Energy use | Integrated electrical demand at a required useful heat | Comparing efficiency with modeled losses | Minimizing input unconstrained simply turns everything off |

## Proposed default

Use electrical recovery as the first constraint and compare local errors against the 19-pin field in the same regime. Initially the algorithm can only rank power demand, concentration and a geometric proxy. Activate temperature-based ranking once a spatial predictor passes independent tests.

A different requirement is to hold the **assisted** 72 K rise after circulation changes. At 1.31 kg/s with an illustrative cp of 146.6 J/(kg K), the implied active heat would be about 13.83 kW. The measured all-on natural state instead delivers 27.0 kW for 140.6 K. These are different experiments. The default should follow the matching regime.

## What does “efficient” mean?

Measure three outcomes separately. Computational cost is milliseconds per case. Electrical efficiency is useful heat divided by electrical input over a consistent boundary and steady window. Fidelity is error relative to the chosen temperature target. With fixed 30 kW and a common efficiency factor, every feasible allocation has the same modeled efficiency. No algorithm can improve that metric until the assumptions change.

---

# Input contract and electrical choices

## The minimal run request

| Input | Initial value or type | Later extension |
|---|---|---|
| Reference | ADP00 and regime, 30,000 W, 19 equal pins | Per-pin reference vector and time history |
| Availability | Set of off IDs in 1–19 | Fault time, partial output, stuck setting, measured state |
| Objective | Electrical recovery, with bulk rise displayed | Useful heat, outlet, sensor pattern or peak |
| Strategy | None, equal, nearest, distance or blend | Bounds, K, exponent, mixing and weights |
| Flow | Prescribed assisted or natural ṁ | Measured history or calculated loop flow |
| Inlet | Optional for constant-cp rise | Required for absolute T and property functions |
| Constraints | Per-pin and total limits with provenance | Shared supplies, ramps, uncertainty and temperature limits |
| Time | Steady or illustrative gas sweep | Independent pin and gas events, timestep, duration |

Keep physical constants, sensor coordinates, material models and dataset versions in a named configuration file. Users should be able to run the first study by changing only the disabled pins and method.

## Power, voltage, current or duty cycle?

Use **average real watts per channel** between the controller and the heat calculation. ENEA documents separate pin control and power ramps (page 2). Verify independent adjustment ranges, grouping and controller mode before translating watts to hardware commands.

| One selected control mode | Ideal relationship | Data required and drawback |
|---|---|---|
| Direct power | P = requested watts | Easiest comparison. Actual controller tracking unknown. |
| Voltage | P = V²/R, V = √(PR) | Need hot R(T) and voltage limits. Rising resistance reduces power at fixed V. |
| Current | P = I²R, I = √(P/R) | Need R(T) and current limits. Rising resistance increases power at fixed I. |
| Duty fraction d | Pavg = d Von²/R | Ideal fixed-voltage resistive pulses. Need switching period, resolution and thermal time constants. |
| Measured waveform | Pavg = average of v(t)i(t) | Synchronised voltage and current. Best for checking AC or switched supplies. |

Do not give V, I and d independent sliders for one resistor. For ideal constant R, 19 to 18 equal sharing means 5.56% more power per active pin and only 2.74% more voltage **or** current. An equivalent duty fraction multiplies by 19/18 until it saturates. These are dimensionless simulation examples. [R10]

---

# What each run should return

## Keep three kinds of output separate

1. **A command** records what the algorithm requests. Save a 19-element vector even when all active entries are identical. Include the initial request, bound-adjusted setting, actual delivered watts if modeled, and a reason for any difference.
2. **A prediction** records what the thermal model computes from those settings and boundary conditions. Include the model level, parameters, validity range and any extrapolation warnings.
3. **An observation** records a measured value, instrument ID, sampling time, unit, quality flag, uncertainty and source. Model values at measurement locations are virtual probes. Mark digitized plots separately.

| Scale | Minimum outputs | Once supported by data |
|---|---|---|
| Run | Active IDs, total and unmet W, target, status, model version, solve time | Objective terms, worst scenario, uncertainty interval |
| Heater | W, change from reference, fraction of limit, nominal W/m² | Active W, Q per metre, wall T versus height, maximum and location |
| Passage | Baseline A/B/C readings when available | Flow split, enthalpy, coolant T, neighbour exchange |
| Probe | ID, z, coolant or wall, available or missing | Measured, predicted, residual, uncertainty and time |
| Whole bundle | ṁ, nominal power, Qeff, rise | Tin, Tout, Qpre, meter term, residual, efficiency |
| Time series | Gas command and chosen time convention | Flow minimum, peak T, time to peak, recovery time, integrated error |

## Interface and files

Keep one summary line showing **target, achieved value, residual and largest pin setting**. Add an output selector for electrical power, coolant temperature, wall temperature and deviation from reference. Use a common colour scale across alternatives. Label unmeasured regions. Never colour a pin as if its electrical percentage were a temperature.

Export run.json for settings and provenance, pins.csv for commands, probes.csv for observations and predictions, and series.csv for histories. Each row should carry a run ID and explicit units. Use blank with a status such as “missing TC09” or “invalid local Nu” for unavailable quantities. Keep the present SVG export for figures.

A practical comparison screen uses the same failed-pin mask, circulation condition, inlet and target for every method. A chart can switch between watts, temperature residuals and uncertainty. The user should be able to tell whether a result came from a measurement, a balance or a prediction.

---

# Five transparent allocation rules

Let bᵢ be the baseline watts, F the disabled set and H the healthy set. Begin with all failed settings zero and all healthy settings unchanged. For a fixed baseline total, the missing amount is L = Σ over F of bⱼ.

**pᵢ = bᵢ + Σ over failed j of bⱼ wᵢⱼ**, for healthy i. Each failed pin's weights must sum to one across healthy recipients before enforcing limits.

| Method | How the lost power moves | Advantage | Limitation |
|---|---|---|---|
| No compensation | Leave surviving pins alone | Essential baseline to show the effect of intervention | Power falls |
| Equal | Each healthy pin gets L divided by the healthy count | Minimum possible peak watts for equal starting powers and identical unconstrained pins | Ignores outage location |
| K nearest | For each loss share among the closest K healthy pins, including ties | Keeps additional heating close to the missing source | Boundary pins have fewer neighbours. Nearby failures can overload the same recipient |
| Inverse distance | Use weights proportional to 1/dᵖ, normalized for each loss | Smooth transition from local to global. No hard K boundary | Exponent is arbitrary and geometric distance omits flow direction |
| Blended | Combine equal and local weights in proportions 1−α and α | One adjustable compromise. α = 0 reproduces equal | Cannot prove that a particular α improves temperatures |

## A fair K-nearest rule

Use physical centre coordinates on the triangular lattice, never screen distance or pin numbering. Select the Kth healthy distance, include everyone exactly as close or closer, then normalize. K = 3 gives six recipients for pin 1, four for edge pin 18 and three for corner pin 11. This preserves symmetry. Compare K = 1, 3, 6 and all, exponents 1 and 2, and α = 0, 0.25, 0.5, 0.75 and 1.

Here “nearest” is a deterministic allocation rule. **K-nearest-neighbour regression** instead predicts an output from similar labelled runs. It would need many representative masks, flow conditions and measured responses. Distances in run space and distances between pins solve different problems. [R11]

## Multiple failures

Freeze the final healthy set, accumulate every lost share simultaneously, cap saturated settings and redistribute any remainder to unsaturated recipients. If preferred recipients run out, allow a documented global fallback or declare the local constraint infeasible. The result must be independent of the order of the clicks.

---

# What the simple rules actually do

**Pilot calculation.** The companion script enumerates 19 single failures, 171 pairs and seven additional masks, for 985 policy evaluations. Each working pin starts at 30/19 kW. K = 3 includes ties, inverse distance uses exponent 2 and the blend is half equal and half nearest. The rates below are calculated commands.

| Off IDs | Equal peak | Nearest peak | Distance peak | Blend peak |
|---|---:|---:|---:|---:|
| 1 · centre | 1.667 | 1.842 | 1.745 | 1.754 |
| 18 · edge | 1.667 | 1.974 | 1.821 | 1.820 |
| 11 · corner | 1.667 | 2.105 | 1.867 | 1.886 |
| 1, 2, 3 · clustered | 1.875 | 2.368 | 2.116 | 2.122 |
| 9, 13, 17 · separated | 1.875 | 2.105 | 1.961 | 1.990 |
| 8–19 · outer ring | 4.286 | 4.737 | 4.397 | 4.511 |

*Highest commanded kW among surviving heaters. Every entry in this table corresponds to 30 kW total. Only equal sharing in the last row reproduces the paper's specified ADP06 power pattern.*

![Peak watts and local imbalance for one and two failures](comparison.svg)

*Figure 2. For each of the 24 elementary three-pin triangles, divide the mean pin power by the original per-pin power and subtract one. Compute RMS across triangles, then average the RMS across all masks of that size. The other axis shows the average of each run's largest pin setting.*

This diagnostic omits wrapper passages and counts shared pins in multiple triangles. It is **a geometric comparison of sources**, with no units of temperature. It can favour concentrating power away from the edge. With only the inner seven powered, equal sharing restores 30 kW but raises this proxy from 50% uncompensated to 95% compensated. A controller can win on one metric and lose on another.

The current lumped model predicts the same rise for every 30 kW row. It has no evidence for choosing the best **thermal** strategy. That is the reason to build the spatial model next.

---

# Better allocation once data exist

## Match the method to the objective

| Approach | Benefit | Cost or failure mode |
|---|---|---|
| Proportional to baseline watts | Maintains the surviving shape of a deliberately nonuniform reference | Identical to equal for uniform pins. May preserve an existing hotspot |
| Proportional to spare capacity | Spreads changes among channels able to accept them | Electrical headroom can differ from thermal headroom |
| Minimize peak utilization | Balances unlike ratings by minimizing max(pᵢ / limitᵢ) | Weak local fidelity when power is sent far from the outage |
| Shared-passage allocation | Favours pins bordering the same coolant passage. Can include downstream influence | Needs verified topology. A shared passage alone says little about actual mixing |
| Constrained temperature matching | Directly minimizes deviations at chosen probes while respecting limits | Requires a tested map from powers to temperatures. Can overfit sparse data |
| Minimize worst predicted wall temperature | Protects the most stressed predicted location | Can shift the problem to an unobserved point or degrade bulk recovery |
| Robust optimization | Tests an allocation against several flows, losses and sensor biases | Can be conservative. Depends on plausible uncertainty ranges |
| Feedback or predictive control | Corrects observed drift and can anticipate delay and changing flow | Needs measured dynamics, actuator response and independent testing |

## What counts as feasible?

If all controls are independent and only upper bounds apply, compute total available power as the smaller of the supply limit and the sum of healthy pin limits. With a ramp limit, constrain each new setting by its previous value and elapsed time. Check lower bounds too. A grouped supply may require solving the full set of constraints.

The present simulator uses an **illustrative** ceiling of π × 0.00655 × 0.6 × 1 MW/m² ≈ 12.346 kW per heater, derived from approximate wall flux. It is not an equipment rating. With only two working pins the modeled capacity is 24.693 kW. Return a 5.307 kW shortfall. All off means zero input, an unmet target and no per-active-pin division.

Distinguish “electrical target reached”, “thermal target within tolerance”, “unavailable model” and “infeasible”. A solution can satisfy the first condition and fail the second. If recovery violates a limit, show the achievable result and unmet amount. Never silently relax the limit.

---

# The smallest useful spatial model

## Build a forward model before solving backwards

**Level 0 · One mixed stream.** Keep today's balance ΔT = Qeff/(ṁ cp). It is cheap and verifies conservation. With common efficiency, any two allocations of the same total watts are indistinguishable. Adding K-nearest logic to this equation alone cannot produce a local temperature comparison.

**Level 1 · Axial cells.** Divide the active length into control volumes. Place faces or interpolated outputs at 0, 38, 300, 562 and 600 mm and the pin 3 sensor heights. For a steady mixed stream, each cell adds Qcell/ṁ to specific enthalpy. Start with uniform heat per metre. Compare A, B and C and refine until the reported metrics stabilize.

**Level 2 · Coupled passages.** Introduce a pin-to-passage matrix F where Fₛᵢ is the fraction of active heat of pin i entering passage s. For each pin sum the fractions to one after separately accounting for losses. Use perimeter exposure as an initial approximation. A failed rod stays physically present. Keep the fluid geometry unchanged.

For a steady cell of length Δz, use the following balance with all terms in watts.

**ṁₛ (hₛ,out − hₛ,in) = Σᵢ Fₛᵢ q′ᵢ Δz + Σᵣ Eᵣ→ₛ − Qloss,ₛ**

Here h means specific enthalpy in J/kg, q′ means active heating in W/m and E is a signed exchange rate. For fixed passage flows, pair exchanges so they cancel in the sum. If mass crosses a gap, solve mass conservation and move enthalpy consistently. Treat wire-driven sweep separately from symmetric turbulent mixing. [R8]

The facility convention identifies **54 passages**. The five observed passages are samples. Start with a few conservative zones if the full geometry is uncertain, then refine to the documented convention. Do not manufacture 54 independent flow rates from five measurements.

**Level 3 · Wall temperatures.** For a qualified local transfer coefficient, a first estimate is Tw ≈ Tb + q″/hfilm. Include solid conduction and neighbouring exchanges before interpreting an inactive wall. Project the computed field onto the actual thermocouple locations and depths. Verify total flow, total enthalpy and equal-and-opposite exchanges after every solve.

---

# Computing a temperature-matched solution

## A fast inverse model

For a fixed regime let y be the vector of selected coolant and wall temperatures. Let p be the 19 electrical powers in watts. Estimate a response matrix G around a reference by varying each input in a validated forward solver, or by using independently measured perturbations.

**ŷ = yref + G (p − pref)**

Each column estimates the change at every tracked probe per additional watt on one pin. A full 67 by 19 map contains 1,273 coefficients per operating point. Each evaluation is small. The hard part is obtaining trustworthy coefficients.

- For unconstrained variation, use a baseline and 19 independent perturbations. Use two-sided differences where the model allows them. Vary the step to check linearity.
- At fixed total power there are only 18 independent redistribution directions with 19 live pins. Fit differences relative to a balancing pin or an orthogonal basis. A separate total-power variation is needed for a general map.
- Two or three published patterns cannot identify these columns. More samples from the same power vector do not add independent excitation. A full outage is a large change. Recompute the proposed solution with the forward solver and reject unreliable extrapolation.

## Constrained least squares

Choose surviving settings p that minimize the following proposed score [R12]. Use normalized residuals so one unit system or dense sensor group does not dominate.

**J = Σₛ aₛ [(ŷₛ − yref,ₛ)/τₛ]² + λ Σᵢ [(pᵢ − pequal,ᵢ)/pbase]²**

Here τ is an agreed tolerance or defensible uncertainty scale, a sets priorities and λ penalizes excessive departure from equal sharing. Separate wall and coolant groups. Normalize the pin 3 line as a group. The paper's area weights estimate bulk temperature and do not automatically belong in J.

Enforce failed entries at zero, channel bounds, supply limits, required total if feasible, ramp constraints and any justified thermal inequalities. Use a slack variable only for explicitly soft targets, and report it. The objective is quadratic for an affine predictor. Add a variable above all predicted wall temperatures to study a worst-case objective.

Sweep λ and compare peak input, wall error, coolant error and worst deviation on held-out masks. Present the trade-off curve. If the benefits are smaller than model error, prefer the simpler allocation. Multizone heater control provides a useful analogy for interacting actuators [R13]. Its fitted coefficients do not transfer to this bundle.

---

# Circulation and time

## Keep two independent event clocks

A pin outage changes electrical heating. A gas shutoff changes the driving pressure of the coolant loop. The paper kept power fixed through its gas event. Simulate either event alone before combining them. Record physical time in seconds, the raw experiment time and the shifted event time. [R1, Figs. 4–11] [R3, §9]

| Mode | Inputs | Predictions and checks |
|---|---|---|
| Steady assisted | Positive measured flow, inlet T, power mask | Active heat and rise at a gas-assisted reference |
| Steady natural | Separate measured flow and inlet | Higher rise at lower flow, with possible loss changes |
| Recorded transient | Time-aligned ṁ(t), Tin(t), power histories | Local thermal response conditional on those measured boundaries |
| Coupled loop | Gas history, gravity, geometry, losses, heat exchanger and inventory | Flow, inlet T, minimum flow, peak temperatures, settling time |

The original study commands 10 to 0 normal litres/min of gas over **one second**. Natural flow remains positive. The reported ADP00 final gas reading in Table 2 is 0.1 despite the zero command. Preserve measured and commanded values separately. The paper plots roughly −500 to 4,000 s. A one-second display can show the input ramp. It cannot stand for completed thermal recovery.

## Add dynamics only when they can be tested

1. Begin with a solid energy store per axial cell. Use Csolid dTw/dt = Qin − Qtofluid − Qloss + Qconduction. Heat capacity is in J/K. An unpowered heater can cool and release stored heat.
2. Add fluid storage, axial transport, exchange and inlet delay. Compare integrated input with net fluid enthalpy transport, change in stored energy and losses. Check timestep sensitivity and event alignment.
3. For a coupled loop, balance inertia against buoyancy from hot and cold leg density differences, gas lift and pressure losses. Add heat exchanger removal, loop losses, meter heating and preheat once each. Measured flow then becomes a validation output. Treat near-zero and reversed flow explicitly.
4. Only after replay matches the main trends, test feedforward plus a slow bulk correction. Saturation needs anti-windup. A single bulk signal cannot determine 19 independent corrections. Use predictive control only if delay and local constraints make it worthwhile.

Compare peak timing, flow undershoot, final rise and the integrated absolute deviation from a matched no-fault trajectory. Define the recovery band and dwell time with the professor.

---

# Benchmarks and credibility

## Copy the benchmark design, preserve the case names

| Evidence | Use in this project |
|---|---|
| R1 · ADP00 | Calibrate the all-pin assisted and natural balance. Check the published sensor-processing chain independently. |
| R1 · ADP06 | Reserve the seven-centre-pin results as a transfer check. If used for fitting, mark the case as training. |
| R2/R3 · ADP10 | The ENEA report and IAEA benchmark call the all-on 30 kW case ADP10. Retain the label and source clock. Confirm run identity before merging with ADP00. |
| R2/R3 · ADP07 | Nine active pins 1, 2, 6, 7, 8, 9, 17, 18, 19 at **38 kW**. Reserve this asymmetric pattern for evaluation. |

ADP07 is especially valuable because its nominal active flux, about 342 kW/m², is close to ADP06's 347 kW/m² despite a different pattern. Its total power is different. Run it at 38 kW for reproduction. A 30 kW version is a separate hypothetical case. The CRP used open ADP10 and ADP06 cases followed by a semi-blind ADP07 exercise. We have seen the descriptions, so call ours a holdout.

## What the numerical teams did

The paper's post-test analysis used ANSYS CFX, steady Reynolds-averaged flow with SST k-ω, temperature-dependent properties and a turbulent Prandtl number of 1.5. Inlet flow and temperature were imposed, active surfaces had prescribed heat flux and the outlet used zero gauge pressure. The study included a developing region, the wire and the downstream section. Grid comparisons used 12.2, 26.8 and 51.7 million cells. The authors selected the middle grid. This comparison covered the **initial steady states**. [R1, §§6–8]

The IAEA project separated system hydraulics, CFD, subchannel analysis, multiscale coupling and uncertainty. A separate open-phase study [R4] compares computed temperatures at the three instrument planes and along pin 3. The subchannel comparison [R9] is a closer starting point than reproducing an entire CFD mesh.

## Data still needed

Public reports provide case definitions, selected tables and plotted histories. I could not verify a public, complete, synchronized raw 67-channel archive or the authors' original solver files. Request the benchmark revision, data dictionary, time series, calibration metadata, geometry and permitted use. Keep digitized values explicitly approximate.

---

# How to decide whether a method wins

## Compare like with like

Use a matched all-on reference, identical inlet history, flow model, constraints, actuator assumptions and initialization. For a fixed-flow comparison keep flow equal across algorithms. For a coupled comparison keep external conditions equal and allow flow to respond. Run the no-compensation control every time.

| Quantity | Score | Interpretation |
|---|---|---|
| Recovery | Requested minus delivered W, heat-rate error and ΔT error | Report each separately, including infeasible cases |
| Local field | Coolant and wall RMSE in K, signed bias, worst absolute error and location | A small average can hide one extreme |
| Shape | Compare Tₛ − B(z) against its matched reference | Separates local distortion from an overall shift |
| Stress proxy | Highest W, W/m², fraction of modeled limit and ramp | Keep distinct from maximum temperature |
| Transient | Flow minimum, T peak, time to peak, time in band and integral of absolute error | Penalizes slow recovery and overshoot |
| Computation | Median and 95th percentile time, memory, convergence failures | Record hardware, solver settings and batch size |

## Test matrix

- Start with no fault, centre 1, edge 18, corner 11, adjacent 1+2, cluster 1+2+3 and separated 9+13+17. Include ADP06, ADP07 at its proper power, one survivor, two survivors and all off.
- Screen all 19 singles and 171 pairs in each regime. Add the 969 triples. Enumerate all 524,288 on/off masks for cheap feasibility tests if useful. Sample larger sets by count, location and clustering for more expensive solvers.
- Hold out whole masks and entire runs. Adjacent timestamps from one test must stay together. Do not assume rotated masks are equivalent in the presence of wire orientation, sensors and inlet asymmetry.
- Test exact disabled zeros, tie symmetry, input-order independence, sum and bound invariants, missing sensors, inconsistent units, failed convergence and repeated runs. Refine axial cells and timestep separately.

## Quantify uncertainty

Include measurement scatter, calibration bias, common-mode errors, fluid properties, loss fractions, junction depth and numerical resolution. For weights w and covariance Σ, var(B) = wᵀΣw. Propagate the covariance between planes through the end extrapolation. Use sensitivity derivatives or sampled ensembles [R14]. Report whether the ordering of competing methods survives uncertainty. Agree on application tolerances before selecting a winner.

---

# Separate the benchmark inputs

**A run name alone does not define the experiment.** The 2019 paper [R1] derives heat from measured flow and temperature. The IAEA subchannel comparison [R16, Table 2] gives prescribed inputs for simulations. Its authors inferred a preheat fraction from the more symmetric all-on case because plane A samples only part of the cross-section. They carried that fraction across to other power patterns.

## Six new reference inputs

| Case | State | Flow kg/s | Inlet °C | Total W | Active W | Preheat W |
|---|---|---:|---:|---:|---:|---:|
| ADP10 | Assisted | 2.56 | 225.40 | 29,997 | 26,791 | 2,268 |
| ADP10 | Natural | 1.31 | 207.50 | 29,997 | 26,791 | 2,268 |
| ADP06 | Assisted | 2.66 | 228.20 | 29,991 | 26,786 | 2,268 |
| ADP06 | Natural | 1.33 | 207.90 | 29,991 | 26,786 | 2,268 |
| ADP07 | Assisted | 3.07 | 237.16 | 37,996 | 33,935 | 2,873 |
| ADP07 | Natural | 1.60 | 217.90 | 37,996 | 33,935 | 2,873 |

*Stored in benchmark_inputs.csv. SS1 is gas-assisted and SS2 is natural. Use the inlet location specified by the benchmark. Confirm its position relative to the preheated region before using it as a boundary.*

## Why the distinction matters

For ADP06 natural circulation, the article gives 25,400 W across the heated length and a 130.1 K rise. The benchmark imposes 26,786 W. Holding mass flow and mean heat capacity fixed gives **130.1 × 26,786 / 25,400 = 137.20 K**. This 7.10 K shift comes from changing the heat input alone. It is a sensitivity example, not a corrected measurement.

The Modelica study [R18, Table 4] uses a 139.70 K reference. The calculation above does not fully explain the difference. Check the temperature stations, averaging windows, heat partition and material correlations before comparing errors.

## Implementation rule

Key each record by source, case, state, station and whether it is measured, inferred or imposed. Reject cross-source joins by case name alone. In a full-section run, include preheat once upstream. In an active-only run with an established active inlet, omit preheat. Keep residual losses separate. Never use the same inferred heat as both a predictor input and independent validation evidence.

---

# What the sensors can miss

## Test 1 · A correct average can hide the wrong field

Take the five measured plane C coolant values on page 6. Create a synthetic copy, add 10 K at S2 and subtract 10 K at S5. Both weights are 0.058. The shifts cancel exactly in the weighted mean, so the extrapolated rise is unchanged. Yet the largest probe error is **10 K** and the five-probe RMS error is **6.32 K**.

Require the results screen to show a successful bulk check and a separate local error for this fixture. A controller looking only at outlet temperature has no signal to distinguish these fields. Keep a map of residuals with physical sensor IDs.

## Test 2 · Can one temperature represent an entire pin?

At section C, the current pin map associates TC42 and TC43 with two sides of pin 1. Figure 16 of R1 gives **325.6 °C and 320.8 °C**. The best common prediction for minimizing the larger absolute error is their midpoint, 323.2 °C. Even this prediction misses each reading by 2.4 K.

If both readings are scored individually with a tolerance tighter than 2.4 K, a single wall value cannot pass that test. Verify the location and correction convention first. Then either score a declared wall mean or add surface sectors facing adjacent passages. Keep the 2.4 K result specific to this pair of published readings.

## Test 3 · Reproduce the instrument and close the energy balance

Run the thermal solver once and compute two outputs from the same field.

1. **Virtual experiment.** Sample at the five coolant probes, then use the paper's weights and A-to-C extrapolation.
2. **Conservation check.** At each end sum passage mass flow times specific enthalpy. Subtract inlet enthalpy flow from outlet enthalpy flow. Compare this with the net heat deposited in the fluid at steady state. Include storage for a transient.

Report the gap between the sparse estimate and the full-field result in watts. If conservation passes but that gap changes with outage location, investigate sampling bias before tuning the controller. Missing required inputs make the sparse check unavailable.

Run **python research/benchmark_checks.py** to reproduce the heat sensitivity and tests 1–2. Test 3 needs the future passage solver.

---

# When to trust a redistribution rule

The IAEA comparison [R16, Tables 4–6] found substantially larger local errors for nonuniform heating. In ADP06 some codes missed individual readings by over 70 K in natural circulation. A good all-on fit cannot certify an outage map. The uncertainty comparison [R17] also found that different uncertainty methods made direct ranking difficult.

## An experiment that can reject our preferred method

| Stage | Run | Decision |
|---|---|---|
| Fit | All-on assisted and natural, with data sources separated | Freeze heat-loss assumptions and the sensor map. |
| Transfer | ADP06 with seven heated pins | Compare wall and coolant residuals, including pin 3 along its length. If used for tuning, reclassify as training. |
| Challenge | ADP07 at its published asymmetric load | Freeze settings before reading outcomes. If only inputs are available, mark the run unscored. |
| Outages | Centre, edge, corner, adjacent and separated failures | Compare equal, nearest, distance and blend under matched conditions. These are predictions. |

## Sensitivity before optimization

1. Run three model variants with identical input powers. Start with axial transport alone, add symmetric passage exchange, then add directional wire-driven sweep. The first two are diagnostic controls. Compare which changes improve the axial pin 3 profile and the wall errors at the boundary of an unheated region.
2. Vary power and flow over documented uncertainty intervals, then vary flow split, wire orientation and mixing within justified ranges. Apply each scenario to **every** policy. Keep derived heat and its underlying flow correlated. When a range is unknown, label the run exploratory.
3. With fixed total power and H working independent channels, only H−1 redistribution directions remain for H ≥ 1. Check the singular values of the tolerance-scaled response matrix in those directions. Remove unavailable probes and repeat. If a direction is lost in noise, penalize large changes along it or combine controls.
4. Report the paired improvement over equal sharing, worst wall deviation and fraction of cases meeting all limits. If the ranking flips under plausible assumptions, show the competing solutions and retain equal sharing as the baseline. Do not claim a thermal winner.

**Escalation rule** · If a conclusion depends on a disputed flow or mixing assumption, prioritize a measured or high-fidelity check of that specific mask. A full CFD campaign can wait.

---

# Delivery path · first experiments

## 1 · Single-pin electrical response

Use pin 3 as the first component. Test zero, 25%, 50% and 100% of 30,000/19 W and switch off again. Compare normalized voltage, current and duty alternatives with the direct power result on page 2. Keep unknown physical ratings blank.

**Exit** · Check the square law, bounds on duty, the disabled state and watt units. Without a measured on-state power, report duty results as fractions of that power.

## 2 · Single-pin thermal response

Use the step and cooldown checks on page 3, then resolve height. Compare with the 13 plotted readings on page 4 when the coolant boundary is available. Record missing boundary data as an explicit limitation.

**Exit** · Demonstrate energy closure and timestep independence for constant inputs. Keep simulated readings separate from observations. Freeze the target, limits and failure definition before connecting 19 copies.

## 3 · Repeat the paper's processing

Use steady.csv and figure16.csv for article replay. Load benchmark_inputs.csv separately for the six imposed conditions on page 22. Implement weighted means, extrapolation, uncertainty and the energy ledger independently of the predictor. Run study.py and benchmark_checks.py.

**Exit** · Reproduce 71.9733 K, preserve the active-heat residual, and check all four steady states. Report any missing data and invalid definitions. Confirm the professor accepts the measurement convention.

## 4 · Assemble 19 pins and compare allocations

Create 19 copies of the tested pin component. Replace the single pinKW output in legacy/model.js. Keep powersKW as the source of truth. Display maximum and mean separately for unequal settings. Use the five pilot policies, test all failure orders and benchmark against comparisons.csv. Add one method selector. Keep the current default.

**Exit** · Every disabled pin is at zero. Every feasible total is recovered within numeric tolerance. The remaining shortfall is explicit. No thermal superiority is claimed from the map alone.

## 5 · Predict steady useful heat

Add independently specified inlet T, measured flow, property functions and separate heat-loss assumptions. Solve the outlet balance iteratively if cp varies. Check a whole withheld case without plugging in its answer. Test sensitivity to the effective fraction and meter boundary.

**Exit** · Report signed ADP06 residuals with uncertainty and station definitions. Test that preheating is counted once. Stop here for bulk recovery if this meets the agreed tolerance.

---

# Delivery path · research extensions

## 6 · From axial temperatures to individual passages

Start with one stream, then coupled passages and walls. Run the three sensor tests on page 23 and the mixing comparison on page 24. Check A/B/C, the pin 3 line and the cold inactive wall by S22. Require energy closure and mesh refinement. Add angular sectors if the agreed probe tolerances demand them.

## 7 · Fit a reduced model and optimize

Build independent response columns and check their rank after each outage. Compare constrained least squares, minimum peak and robust optimization with the simple rules in paired scenarios. Use the ADP07 holdout and the decision rule on page 24.

## 8 · Add actual time response

Replay measured flow and inlet histories before predicting buoyancy. If only endpoints are available, label interpolation synthetic. Check storage, flow minimum and outlet spike separately. OpenModelica is optional for the loop [R18]. Give each heat source and energy store one owner [R19]. Combine events after single-event checks.

## 9 · Refine hardware limits and feedback

Map commands to the verified channel groups and actuator type. Simulate temperature-dependent resistance, saturation, delayed measurements and quantized duty. Start with a feedforward allocation. Add feedback only if model drift warrants it. Test noise, loss of a sensor, infeasible loads and a second outage during recovery.

## 10 · Independent high-fidelity comparisons

Use selected uncertain masks for external subchannel or CFD calculations if resources permit. Record mesh, boundary and material versions, residual and grid studies and deviations at each sensor. Feed validated summaries back into the fast model. Do not require CFD for ordinary dashboard interaction.

## 11 · Desktop release

Package after the calculation interface stabilizes. Require matching results for the same versioned inputs across the dashboard, batch process and installed build. Test a clean offline Windows account, long jobs, cancellation, export and reopening of saved studies.

---

# Running on a computer

**Keep a calculation library independent of the display.** The existing browser runs on this computer. A native window alone will not improve the physical model.

## Measured feasibility

In local headless Chromium 147, running legacy/model.js for 19 single and 171 double outages across three modes took a median **3.5 ms for 570 simulations**, after two warm-ups and nine timed batches. Each returns 101 samples. There was no drawing, I/O or CFD. The separate Python 3.11 pilot took about 66 ms for 950 allocation and triangle-score evaluations. These different workloads are feasibility checks, not a language speed comparison.

| Stage | Preferred architecture | When to change |
|---|---|---|
| Interactive exploration | Existing HTML, SVG and pure JS functions | Profile calculation and rendering separately |
| Larger sweeps | Run JS in a Web Worker or a local command-line process | Use the CLI if local-file loading restricts workers or jobs need persistence |
| Optimization and numerics | Python library with NumPy, SciPy and a suitable constrained solver | Use sparse matrices, precomputed geometry and factorization reuse first |
| Heavy studies | Background batch process, cached cases, optional compiled kernels or external CFD | Only optimize measured bottlenecks. Save progress and logs |
| Installed interface | Existing UI inside Tauri with a packaged local solver, or PySide6 and Qt for a native widget interface | Tauri preserves the viewer. Qt simplifies a Python-centred stack but requires more UI work |

Use JSON requests and responses for small runs. Save large time histories separately. Include model version, input checksum, solver status and source IDs. Keep one authoritative solver per model level. Validate any port with identical fixtures. A local executable can run a batch without opening the dashboard. [R15]

## Decisions for the professor

1. Which result should match, where should it be measured, and what deviation is acceptable?
2. Should the reference follow the assisted-to-natural transition or stay fixed at one set point?
3. Are individual channels variable or only switchable? What resistance curves, grouping and power limits are available?
4. Can we obtain synchronized data for each case, with sensor corrections, flow, geometry, sampling rates and uncertainties?
5. Would the internship be judged on a reproducible comparison, a validated local model, or a controller? Which is the first deliverable?

---

# New evidence and implementation notes

## What to run on the current laptop

Keep Python, NumPy and SciPy for the passage model. Start with 20 axial slices and repeat with 50 and 100. With one wall value per pin and one coolant value per passage this gives 1,460, 3,650 and 7,300 temperature variables. Resolve the measurement heights consistently at every refinement. Compare changes at the probes, in peak wall temperature and in the preferred policy.

The fixed-matrix test in **research/pc_check.py** used under 70 MiB of peak process memory on the 8 GiB laptop. It tests sparse arithmetic only. Recheck cost with real connectivity and property updates. Reuse a factorization only while its matrix is unchanged. Run one simulation at a time and save probe histories plus selected field snapshots.

## Which solver owns which physics?

For a one-way replay, the loop supplies mass flow and inlet temperature. The bundle reports outlet enthalpy and local temperatures. For a later two-way model, define the interface at named physical stations. Return pressure drop and outlet enthalpy, iterate to matching boundary conditions and verify that reducing the coupling interval does not change the predicted spike. Remove duplicate heater, meter and fluid-volume terms.

Ren and Wu used prescribed flow in a Modelica study and observed a smoother simulated response than the measured peak [R18]. Their work supports starting with replay. It does not demonstrate a validated distribution across every pin. The IAEA coupled study [R19] provides a precedent for restricting expensive spatial calculations to the bundle.

## Additional benchmark sources

- **R16** · [IAEA FR26-521, subchannel results](https://conferences.iaea.org/event/436/contributions/38356/attachments/22595/39360/FR26-521.pdf). Table 2 supplies the six benchmark inputs. See the preheating discussion and Tables 4–6 for the limits of local prediction.
- **R17** · [IAEA NACIE-UP uncertainty and sensitivity analysis](https://conferences.iaea.org/event/436/contributions/38359/). Power and flow perturbations and limits of comparing different uncertainty methods.
- **R18** · [Ren and Wu, Modelica study](https://conferences.iaea.org/event/436/contributions/38833/attachments/22681/41097/Development%20of%20a%20Thermal-Hydraulic%20Model%20for%20Lead-Bismuth%20Fast%20Reactor%20Based%20on%20Modelica%20.pdf). See §3, Table 4 and the conclusions.
- **R19** · [IAEA FR26-530, coupled calculations](https://conferences.iaea.org/event/436/contributions/38358/attachments/22652/39368/FR26-530.pdf). Division of the loop and bundle calculations.

---

# Sources and reproducibility

The references below distinguish measured evidence from methods proposed for this internship. The additional electrical references are on pages 2–4. The new redistribution policies are independent proposals.

## Experiment and benchmark

- **R1** · [Marinari et al., 2019](https://doi.org/10.1016/j.nucengdes.2018.12.024). Original study, pp. 166–177. See especially Tables 1–8, equations 1–11 and Figures 1–18.
- **R2** · [ENEA campaign report ADPFISS LP2 153](https://www.ricercasistemaelettrico.enea.it/archivio-documenti.html?catid=112&id=3606%3Atest-di-caratterizzazione-termo-fluidodinamica-sullimpianto-nacie&task=download.send). See §§2–3, especially pp. 10–13 for measurement processing.
- **R3** · [Di Piazza et al., IAEA benchmark I31038, FR26](https://conferences.iaea.org/event/436/contributions/38354/attachments/22662/39349/FR26-509.pdf). Geometry, instrumentation and case definitions in §§5–10.
- **R4** · [Batta and Class, open-phase CFD validation](https://link.springer.com/article/10.1007/s13369-024-09480-x). Sensor numbering, conditions and validation.
- **R5** · [OECD/NEA LBE handbook, 2015, Table 2.19.3](https://tdb.oecd-nea.org/upload/docs/application/pdf/2024-01/7268-lead-bismuth-2015.pdf#page=131). Property equations and temperature ranges.
- **R6** · [Ciurluini et al., Table 1](https://conferences.iaea.org/event/239/contributions/19809/attachments/13303/20630/Manuscript_Ciurluini.pdf#page=3). Flow area and wrapper.
- **R7** · [NACIE-UP pre-test analysis](https://glc.ans.org/nureth-16/data/papers/13290.pdf#page=3). Diameter definitions.
- **R8** · [INL MOOSE subchannel theory](https://mooseframework.inl.gov/modules/subchannel/general/subchannel_theory.html). Exchange and wire-driven sweep.
- **R9** · [IAEA subchannel comparison](https://conferences.iaea.org/event/436/contributions/38356/). Multi-code work on NACIE-UP.

## Transferable techniques

- **R10** · [OpenStax electrical power](https://openstax.org/books/physics/pages/19-4-electric-power) and [Tektronix waveform measurement](https://www.tek.com/en/support/faqs/can-i-look-and-measure-instantaneous-power-waveform).
- **R11** · [Nearest-neighbour estimation](https://scikit-learn.org/stable/modules/neighbors.html) and [inverse-distance weighting](https://pro.arcgis.com/en/pro-app/latest/help/analysis/geostatistical-analyst/how-inverse-distance-weighted-interpolation-works.htm).
- **R12** · [Convex quadratic programs](https://www.cvxpy.org/examples/basic/quadratic_program.html) and [OSQP predictive control](https://osqp.org/docs/examples/mpc.html).
- **R13** · [Multizone thermal control example](https://doi.org/10.3182/20080706-5-KR-1001.01840). Analogy from a different application.
- **R14** · [NIST uncertainty propagation](https://www.nist.gov/pml/nist-technical-note-1297/nist-tn-1297-appendix-law-propagation-uncertainty).
- **R15** · [Web Workers](https://developer.mozilla.org/en-US/docs/Web/API/Web_Workers_API/Using_web_workers), [Tauri sidecars](https://v2.tauri.app/develop/sidecar/) and [Qt for Python](https://doc.qt.io/qtforpython-6/).

Run **python research/study.py** from the project root to reproduce the numerical checks. Add **--off 1 2 3 --k 3** for a custom case. Use **--csv new_results.csv** for a new export.
