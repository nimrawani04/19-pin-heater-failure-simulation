# 19-Pin Heater Failure Simulation

A reproducible first-order electrical and heat-generation model for a 19-pin resistive heater bundle. It evaluates 0–18 failed pins, with and without compensation to maintain a nominal 30 kW total heater-power target.

## Research reference

R. Marinari, I. Di Piazza, M. Tarantino, M. Angelucci, and D. Martelli, “Experimental tests and post-test analysis of non-uniformly heated 19-pins fuel bundle cooled by Heavy Liquid Metal,” *Nuclear Engineering and Design*, 343 (2019), 166–177. https://doi.org/10.1016/j.nucengdes.2018.12.024

Paper parameters used here: 19 pins, 30 kW nominal power, 600 mm active length, and 6.55 mm pin diameter. ADP00 is the 19-pin uniformly heated reference; ADP06 is a seven-central-pin heating configuration.

## Model

For f failed pins, n = 19 - f active pins:

- Baseline power per pin: P0 = 30000 / 19 W.
- Uncompensated total power: Pu = 30000 × n / 19.
- Compensated power per active pin: Ppin = 30000 / n.
- Per-pin compensation: (Ppin / P0 - 1) × 100%.
- Uniform active-surface heat-flux approximation: q'' = P / (n × π × D × L).
- With identical independent constant-resistance branches, relative compensated branch voltage and current scale as √(19/n). Total supply current scales as √(n/19).

## Assumptions and limitations

- Pins are modelled as identical, independently controlled parallel resistive branches. The paper does not establish this exact electrical topology.
- Failed pins are treated as open circuits with zero heat generation.
- Resistance is assumed constant.
- Individual pin resistance, voltage, and branch current are not provided by the paper. Voltage/current are therefore relative to unknown healthy-pin baseline values, not absolute V or A.
- 30 kW is the nominal input target. The paper discusses effective power released in the active region at around 90% of nominal in relevant tests.
- Uniform heat flux is a simplified average, not a local peak or a validated temperature prediction. Maintaining total power does not preserve the original temperature field.
- No coolant-flow, conduction, material-property, or thermal-hydraulic feedback is modelled.

## Run

Requires Python 3, pandas, and matplotlib.

```bash
pip install pandas matplotlib
python pin_failure_simulation.py
```

The script generates a CSV table and four PNG plots in the current directory.

## Disclaimer

This is an educational/research model, not an engineering design or safety tool. Do not use it to set heater ratings, protection thresholds, or operating limits without validated circuit data and thermal-hydraulic analysis.
