# 19-Pin Heater Failure Simulation

Reduced-order models of the NACIE-UP heater bundle: 19 pins, 54 coolant channels, the lead-bismuth loop, failure sweeps, control studies and a dashboard. Open the [four-phase workbench](dashboard/workbench.html) for presentations or see [START_HERE.md](START_HERE.md) for the project map.

Use Python 3.11.9 (`.python-version`). On Windows:

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
cd nacie_python
python verify.py
python test_model.py
python test_channels.py
```

On Linux or macOS, activate with `source .venv/bin/activate`. The three checks need no packages and take about six minutes. To use the dashboard, open `dashboard/index.html` in a browser.

The papers used as sources are not included, for copyright reasons. [research/SOURCES.md](research/SOURCES.md) lists them.

## Limits

Research models with fitted values. Do not use them to set equipment ratings or as a safety tool. [research/ASSUMPTIONS.md](research/ASSUMPTIONS.md) lists what they assume.
