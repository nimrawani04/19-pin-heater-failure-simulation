# Test dashboard plan

test.html sits beside index.html so the two can be compared. index.html stays unchanged.

## One rail, overview to detail

Step | Shows | Exploded view | Click
---|---|---|---
Loop | Metal moving round the circuit, coloured by temperature, speed follows the flow | Loop parts apart | Fuel pin simulator opens FPS
FPS | Full bundle, unchanged | Shortened axis | A, B, C open a section
Assembly | 19 pins | Pins and wrapper apart | Switches a pin
Slices | The 12 slices of the model | Slices apart | Pulls out a slice
Channels | One slice: 54 channels, 19 pins, wires, sideways flow | Channels and pins apart | Selects a channel or pin
Pin | Pin 3 and its sensors | The five layers of a pin | –

One camera, one time slider and one selection drive every step and the plot.

## Workspace

Tab | Holds
---|---
Run setup | Failure time, gas lift, duration, power mode, response, temperature limit, plot
Run data | Loop, pins, channels and settings, each with CSV
Studies | Failure sweep, temperature limit, command delay, predictive control
Accuracy | Model against ADP10 and ADP06 sensors

Run solves the 54-channel model in the browser. Studies and Accuracy show saved Python results.

## Instant and realistic response

A **Response** choice in Run setup.

* **Instant:** power reaches its target at once. This is what all studies use.
* **Realistic:** after a failure, power per pin may rise by at most 10% of its old value per minute, the maker's recommendation. Power cuts stay instant.

The supply's own delay is not published, so it is not added. Rerunning the Python studies in realistic mode needs the same rule in control54.py.

## Rules kept

Same fonts, controls, line weights and white page. No new colours: temperature runs through the greys and oranges already in use. Labels appear only when switched on.
