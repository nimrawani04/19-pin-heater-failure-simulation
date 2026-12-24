# NACIE-UP heater bundle: start here

One project, combining the heater models with the Sim dashboard.

Open | For
---|---
[dashboard/index.html](dashboard/index.html) | Quick live simulator from Sim. Average pin temperatures only
[dashboard/channels.html](dashboard/channels.html) | Saved results of the 54-channel model
[nacie_python/README.md](nacie_python/README.md) | The models, their accuracy and how to run them
[research/ADP07_prediction.md](research/ADP07_prediction.md) | The blind test and its proposed pass limits
[research/PARAMETERS.csv](research/PARAMETERS.csv), [PIN_DATA.md](research/PIN_DATA.md) | Where the numbers come from

## Status

* Best model: nacie_python/channels.py.
* Next: agree the ADP07 pass limits, then open the measured plots and score both predictions.
* Out of date: hotspot_study, mpc_study and nacie_python/sweep_final use an older model. Rerun them after ADP07.

## Checks, from nacie_python

    python verify.py
    python test_model.py
    python test_channels.py

## Kept from Sim

The dashboard, its Python model and tests, its power-sharing study, the INL ADP10 inputs and the development plan are in dashboard. Its instant model still uses 67 J/K per pin. Its JavaScript and browser tests need Node.js and Playwright and were not run here. The power-sharing rules are not used in the channel model, because the real pins share one supply voltage.
