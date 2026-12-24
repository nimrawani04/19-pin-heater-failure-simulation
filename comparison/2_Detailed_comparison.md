# Detailed comparison and recommendation

24 December 2026. "Sim" is the uploaded Sim.zip. "Heater project" is this folder and the session "Model validation for simulations".

**How this was checked.** I read all of Sim's Markdown documents, its Python solver, its solver tests and its reference data. I read all of the heater project's documents. I then scored both models against the same 52 wall thermocouples. I ran Sim's Python solver and its two research scripts. I did not run its JavaScript and browser tests, because Node.js and Playwright are not installed here. I did not open Sim's PDF plan (an older revision of the Markdown one), its two archived ZIPs or its dashboard.

## 1. What each project is trying to do

| | Sim | Heater project |
|---|---|---|
| Main question | How does sharing the lost power among surviving pins affect total heat and coolant temperature? | How hot does each part of the bundle get after pins fail, and can control keep it below a limit? |
| Audience | Internship discussion with a professor | Simulation and control study |
| Main product | Offline 3D dashboard with plots and exports | Python and OpenModelica models, failure sweeps, controller studies |
| Stated limits | No local hot spots, no loop transient, no controller ranking | Reduced-order estimates, not validated for safe operation |

They are complementary. Sim's research plan describes a passage model, loop model and predictive control as later phases. The heater project has already built versions of these.

## 2. Methods and workflows

| | Sim | Heater project |
|---|---|---|
| Wall temperature | One average per pin, two distinct values (on and off) | 12 heights on each of 19 pins, 228 values |
| Heat mixing between channels | None | Neighbour exchange, fitted to 13 thermocouples |
| Coolant flow | Fixed by the user | Calculated from buoyancy, gas lift and drag |
| Heat exchanger and return loop | None | Included, two exchanger cells |
| Heater resistance | Not modelled | Depends on temperature, up to 550 °C |
| Power control | Equal split. Four other sharing rules studied offline | Common voltage, thermal feedback and predictive control (MPC) with a 2 s delay |
| Run time | Instant in a browser | Minutes to hours for controller studies |
| Languages | JavaScript and Python, cross-checked | Python and OpenModelica, cross-checked |
| Workflow | Specification, build, tests, log, handoff note | Build, compare with data, refit, rerun, write up |

## 3. Which is more rigorous?

There is no single winner.

**Sim is stronger on process**

- Every number is labelled as measured, derived or assumed, with its source table or figure.
- It keeps conflicting datasets apart. For example, it does not merge the paper's ADP00 with the benchmark's ADP10.
- It reproduced the paper's own data processing: a 71.97 K rise against the published 72.0 K. It also showed that a plain average would give 78.3 K.
- It has a single command for all tests and a written log of what was and was not tested.
- It plans in advance which cases to fit and which to hold back.

**The heater project is stronger on validating the model**

- It is compared with local thermocouples, not only total heat.
- It checks grid size, time step, and agreement between Python and OpenModelica.
- It tests its most uncertain assumption. Changing the mixing value moves the allowed power at 12 failures from 22.2 kW to 16.9 or 29.8 kW.
- It tests its controller with a wrong model. That overturned the earlier, more favourable result.

**Weak points**

- Sim's energy and time-step checks are excellent, but they test the arithmetic, not the physics. With all pins on, its good match in total heat follows from constants taken from the same test.
- The heater project fitted its key value to one pin, in one state, before gas shutdown. It then studied controllers at conditions where that value is untested. Sim's plan warns against exactly this order of work.

## 4. Which produces better results?

The heater project, for anything local or time-dependent. For total heat they are about equal.

**Wall temperatures at the initial steady state** (average error, RMS, °C)

| Thermocouples | Number | Sim | Heater project |
|---|---:|---:|---:|
| ADP00, all 19 pins on | 52 | 36.9 | **4.0** |
| ADP06, seven pins on | 52 | 46.9 | **15.0** |
| ADP06, pin 3 (used for fitting) | 13 | 42.6 | 4.6 |
| ADP06, everything not used for fitting | 39 | 48.2 | **17.2** |

For scale, the paper reports about 5 °C for ADP00 and 15 °C for ADP06 with its own detailed flow simulation (CFD). The heater project is at a similar level, but the sensor sets differ and part of its ADP06 result is fitted.

The largest single error in ADP06 is 103 °C for Sim and 51 °C for the heater project.

This comparison is hard on Sim, which was not designed to give temperature by height. A fairer test is the average along pin 3, since those sensors are spread evenly:

| Pin 3 average | Sim error | Heater project error |
|---|---:|---:|
| ADP00 | +19.4 °C | −0.2 °C |
| ADP06 | −23.5 °C | +0.4 °C (fitted) |

So even Sim's average wall is about 19 °C too hot in the healthy case. The likely cause is that it treats each wall as one uniform temperature along its length. The real pins are heated evenly, so the wall warms with height. This can be corrected without changing Sim's interface.

**Coolant temperature rise** (K)

| Case | Measured | Sim | Heater project |
|---|---:|---:|---:|
| ADP00, gas on | 72.0 | 71.7 | 71.7 |
| ADP00, gas off | 140.6 | 140.2 | 140.2 |
| ADP06, gas on | 68.4 | 69.1 | 71.7 |
| ADP06, gas off | 130.1 | 138.1 | 140.2 |

Sim is slightly closer in ADP06 because it is given the measured flow. The heater project calculates the flow. Both assume 90% of the power always heats the measured section, whereas the paper gives 85% for ADP06 with gas off.

**What only the heater project can answer**

- Without temperature control, the 500 °C study limit is first crossed at 4 failed pins.
- With ideal temperature control, 30 kW is recovered for up to 9 failures.
- MPC holds the limit only if it does not overestimate mixing. A correction for this is being tested now.

These are predictions from the model, not measurements.

## 5. Which has better documentation?

Sim.

| | Sim | Heater project |
|---|---|---|
| Entry point | START_HERE.md with status and next steps | None. Notes are spread over about ten files |
| Sources | Numbered register with page references | Good citations, repeated across files |
| Assumptions | One table with status and source | Explained in text, harder to scan |
| Open questions | Explicit list, including a draft data request | Mentioned as follow-ups inside each study |
| Limits stated | Very clearly | Clearly |
| Version history | Git, but the current build is not committed | None. Older results are kept in ZIP files |

Sim's weaknesses are length and age. The research plan is about 74,000 characters, and old and new status are mixed in it. Its PDF is out of date. The heater project's study reports are shorter and easier to act on.

**Risk in Sim to fix first:** its latest commit is older than the current dashboard. The new solver, tests and Python package exist only as uncommitted files.

**Risk in the heater project to fix first:** loop.py exists as three identical copies, in nacie_python, hotspot_study and mpc_study. A change to one will silently miss the others.

## 6. Where the two disagree

These need settling before combining them.

| Item | Sim | Heater project | Why it matters |
|---|---|---|---|
| Pin control | Cites an ENEA report describing separate control of pins | One common voltage for all pins | **Most important.** With individual control, only the hottest pins need less power, so the current power limits may be too pessimistic |
| Channel size used for heat transfer | 3.84 mm | 5.33 mm | Gives a wall-to-coolant difference of about 8 °C against 11 °C when healthy. The mixing value would need refitting after a change |
| Pin heat capacity | 67 J/K | 80 J/K | Both are guesses. It sets how fast pins heat up, which matters for a 2 s control delay |
| Inlet after gas shutdown | Held at 231 °C | Calculated | Affects absolute temperature |

One reassuring result: the two projects read pin 3 temperatures from the paper's graphs separately and agree within 0.6 °C.

## 7. What to take from each

| From Sim | From the heater project |
|---|---|
| Dashboard, 3D views and exports | Loop and 19-pin temperature model |
| START_HERE page and source register | Local thermocouple comparison (compare_tc.py) |
| Measured, derived or assumed label on every input | Grid, time-step and mixing sensitivity checks |
| One-command test suite | Python against OpenModelica check |
| Paper's own averaging method, as a test | Temperature-dependent resistance and electrical limits |
| ADP07 benchmark inputs and hold-back plan | Failure sweeps, thermal feedback and MPC |
| Power-sharing rules: equal, nearest, distance, blend | Testing controllers against a wrong model |

## 8. How to combine them

**One project, three layers:** the heater project's loop model as the engine, a shared data and test layer in Sim's style, and Sim's dashboard on top. The dashboard should show saved results for slow cases and keep its instant model for quick exploration, clearly labelled as such.

**Recommended order**

1. **Protect the work.** Commit Sim's current state. Put both projects in one repository with a single loop.py.
2. **Agree on inputs.** Build one table of constants with source and status. Settle the four disagreements above. Ask the professor or ENEA about individual pin control.
3. **Refit and recheck.** Update the channel size, refit mixing, and rerun the thermocouple comparison. Add it to the one-command test.
4. **Test on ADP07.** Nine pins on one side at 38 kW. Sim already has the power, flow and inlet values. Write down the prediction before looking at any measured temperatures. Agree on an acceptable error first. The measured data still has to be requested.
5. **Compare power-sharing rules** using real temperature predictions, if individual control is confirmed. Sim could not rank them because its model gives the same answer for each.
6. **Return to MPC** with a margin based on the measured model error. The present 5 °C margin is much smaller than the 17 °C error on unfitted sensors.
7. **Connect the dashboard** to the results.

**Decision rule:** if step 4 fails, improve the mixing model before doing any more control work.

## 9. Overall recommendation

Continue with the heater project as the technical base and adopt Sim's way of working. The heater project already answers questions Sim can only plan for, but its conclusions are ahead of its evidence. Sim has the right plan for closing that gap.
