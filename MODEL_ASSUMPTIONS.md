# Simulation methodology and assumptions

## Reference parameters
- 19-pin bundle
- Nominal total electrical power: 30 kW
- Active length: 600 mm
- Pin diameter: 6.55 mm

## Model
For f failed pins, active pins n = 19 - f:
- Uncompensated total power = 30,000 × n/19 W.
- Compensated power per active pin = 30,000/n W.
- Average uniform cylindrical wall heat flux = P/(nπDL).
- For identical independent constant-resistance parallel branches, relative compensated branch voltage and current = √(19/n); relative total current = √(n/19).

## Assumptions / limitations
The paper does not provide individual pin resistance, pin voltage, or branch current. Voltage/current outputs are relative to unknown healthy-pin baseline values, not absolute V/A. Independent parallel branches and constant resistance are modelling assumptions, not confirmed circuit topology. Heat is assumed uniform over the active cylindrical pin surface. The model does not solve coolant flow, local temperature fields, thermal conduction, or temperature-dependent resistance. Holding total power constant does not guarantee the original temperature distribution. This is an educational first-order model, not a validated safety or engineering tool.

## Reproduction
```bash
pip install pandas matplotlib
python pin_failure_simulation.py
```
