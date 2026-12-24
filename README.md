# 19-Pin Heater Failure Simulation

A first-order scenario model for pin outages in a 19-pin electrically heated bundle. It compares the nominal all-pins-on case with 1–18 failed-pin scenarios and an idealized compensation strategy that holds nominal bundle input at 30 kW.

## Experimental reference and what it actually tested

Reference: R. Marinari et al., “Experimental tests and post-test analysis of non-uniformly heated 19-pins fuel bundle cooled by Heavy Liquid Metal,” *Nuclear Engineering and Design* 343 (2019), 166–177. DOI: https://doi.org/10.1016/j.nucengdes.2018.12.024

The paper describes the NACIE-UP 19-pin Fuel Pin Simulator (FPS):
- 19 electrically heated pins in a hexagonal, wire-spaced bundle.
- Active heated length 600 mm; pin diameter 6.55 mm.
- Nominal total FPS electrical power 30 kW.
- ADP00: all 19 pins switched on with uniform nominal power distribution.
- ADP06: the seven central pins (pins 1–7 in the paper's numbering/diagram) switched on, with the other 12 off; total nominal power remains 30 kW.

The paper reports nominal wall heat flux about 127.9 kW/m² for ADP00 and 347.1 kW/m² for ADP06. These values are reproduced by the average cylindrical-surface formula:
q'' = Qnom / (Nactive × π × D × Lactive).
Using 30,000 W, D=0.00655 m and L=0.600 m gives 127.89 kW/m² for 19 active pins and 347.12 kW/m² for 7 active pins.

The paper's Table 2 reports ADP00 effective power released in the active region Qeff = 27.1 kW initially and 27.0 kW finally, versus nominal electrical power Qnom = 30 kW. Table 3 reports ADP06 Qeff = 26.8 kW initially and 25.4 kW finally. The paper also reports power released outside the active region (pre-active and other losses). Thus nominal electrical input and effective active-region heat are not interchangeable.

## What this repository simulates

For f failed pins, n = 19 - f active pins:
- Uncompensated: each surviving pin stays at the baseline 30,000/19 W; total power falls to 30,000 × n/19 W.
- Idealized compensation: surviving pins are assumed to share the 30 kW target equally, so each receives 30,000/n W.
- Average nominal wall heat flux: Qnom/(n × π × D × Lactive).

The electrical ratio columns use a deliberately conditional circuit model: identical, independent, constant-resistance parallel branches. Under that assumption, to raise each surviving pin from baseline power P0 to Ppin, branch voltage and branch current both scale as √(Ppin/P0)=√(19/n); total supply current scales as √(n/19) relative to the original 19-branch baseline. Voltage and current ratios are therefore identical in this simplified constant-R model.

## Critical differences from the real experimental setup

This is not a circuit-level reconstruction of NACIE-UP. The paper establishes that individual pins were switched on/off and that the bundle retained a 30 kW nominal power in ADP00 and ADP06, but it does not provide the pin resistance, pin-level voltage/current, electrical wiring topology, or controller strategy. Therefore:
- No absolute voltage or current in volts/amperes can be inferred.
- Independent parallel branches and constant resistance are assumptions, not facts verified from the paper.
- The paper's ADP06 is a specific spatial pattern (central pins 1–7 on), not simply any arbitrary choice of seven survivors.
- The current 0–18 outage sweep is count-based and assumes identical pins. It does not yet model which physical pin fails, local flow/wire effects, or nonuniform pin-to-pin heat transfer.
- Maintaining 30 kW total input does not guarantee the same active-region heat or temperature field. Effective heat depends on heat losses and the coolant/structure thermal-hydraulics.

## Run

```bash
pip install pandas matplotlib
python pin_failure_simulation.py
```

The script generates a CSV and four PNG graphs.

## Full thermal and loop models

This repository also holds the detailed models: 19 pins, 54 coolant channels, the lead-bismuth loop, failure sweeps, control studies and a dashboard. Read [START_HERE.md](START_HERE.md) first.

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

## Disclaimer

Educational/research scenario model only. It is not a validated representation of the facility's electrical controls or a thermal-hydraulic safety tool. Do not use it to set equipment ratings, protection thresholds, or operating limits.
