# NACIE-UP heater bundle: start here

One project, combining the heater models with the Sim dashboard.

Open | For
---|---
[dashboard/workbench.html](dashboard/workbench.html) | Four-phase presentation with fullscreen run data
[documentation](documentation/PHASED_DASHBOARD.md) | Phase plan and scope of the Phase 1 compensation example
[dashboard/index.html](dashboard/index.html) | Quick live simulator from Sim. Average pin temperatures only
[dashboard/test.html](dashboard/test.html) | Test version of the new dashboard: live 54-channel model, loop to pin, studies and accuracy
[dashboard/channels.html](dashboard/channels.html) | Saved results of the 54-channel model
[research/ASSUMPTIONS.md](research/ASSUMPTIONS.md) | Everything the model assumes, and what is planned
[nacie_python/README.md](nacie_python/README.md) | The models, their accuracy and how to run them
[research/ADP07_prediction.md](research/ADP07_prediction.md) | The blind test: predictions, limits and result
[research/PARAMETERS.csv](research/PARAMETERS.csv), [PIN_DATA.md](research/PIN_DATA.md) | Where the numbers come from

## Files and tools

- [Modelica studies](modelica/README.md) group each model with its scripts, plots and saved data.
- [Research](research/SOURCES.md) lists the sources. [Comparison](comparison/) covers the two original projects.
- [Browser checks](tools/browser/) contains the Firefox checks for the Python pages, sweeps and controlled model. Dashboard tests remain in [dashboard/tests](dashboard/tests/).
- [Archives](archives/) contains the original ZIP snapshots. These may predate the working files.

## Status

* Best model: nacie_python/channels.py.
* The blind test ADP07 is scored. Both models pass: mean error 10 °C with gas on, 14–15 °C with gas off, hottest sensor within 9 °C.
* Out of date: hotspot_study, mpc_study and nacie_python/sweep_final use an older model. Use the reruns on the 54-channel model: [results](nacie_python/control54_results/README.md).

## Checks, from nacie_python

    python verify.py
    python test_model.py
    python test_channels.py

## Kept from Sim

The dashboard, its Python model and tests, its power-sharing study, the INL ADP10 inputs and the development plan are in dashboard. Its instant model still uses 67 J/K per pin. Its JavaScript and browser tests need Node.js and Playwright and were not run here. The power-sharing rules are not used in the channel model, because the real pins share one supply voltage.

## Phase 1 study materials

Read the [study guide](documentation/study/SimCollab-study-guide.pdf) and use the [pilot log](documentation/study/Phase-1-pilot.csv) for the ten proposed cases. The predictions are analytical. Observation columns are blank. The [project handoff](PROJECT_HANDOFF.md) records the review, test results and remaining issues.
