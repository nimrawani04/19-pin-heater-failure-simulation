# NACIE-UP 19-pin bundle simulator

Open [workbench.html](workbench.html) for the four-phase dashboard. Select Run data and expand it to review outputs.

Open [index.html](index.html) directly in a modern browser. The simulator works offline. Keep the src folder next to the HTML file. The [Pin 3 shortcut](pin.html) opens the same dashboard focused on pin 3. For project history and next steps, see [START_HERE](../START_HERE.md) and the [development plan](research/DEVELOPMENT_PLAN.md).

## Run the Python model

Open Command Prompt in this project folder, or open the folder in VS Code and choose **Terminal → New Terminal**. The command uses Python 3.10 or newer and its standard library. On Windows, `py -3` also works in place of `python`.

```console
python -m nacie
python -m nacie --flow 1.31 --duration 10 --off 3 5 --csv outage.csv
python -m nacie --help
```

The first command runs the default 10-second case with all 19 pins powered at 2.56 kg/s. The second switches off pins 3 and 5 at time zero and writes 101 samples to a new CSV in the working directory. Choose a fresh filename for each export. The terminal prints the final outlet temperature, wall temperature for each populated group and energy residual. This example gives a 371.51 °C outlet and a 362.79 °C wall for the two unpowered pins.

Use `--flow 0` for ideal dry heating from 25 °C. Dry samples have empty coolant temperature fields. The CSV records the flow and unpowered pin IDs with each sample. The numeric column names include units. The model assigns the same wall temperature to pins with the same power state. Results include the initial state, samples spaced by 0.1 s and the exact requested end time.

To use the solver in a Python script or notebook launched from the project folder, import the sample generator directly.

```python
from nacie import simulate

for sample in simulate(flow=1.31, duration=10, off=[3, 5]):
    print(sample["time_s"], sample["off_wall_C"])
```

The Python implementation lives in [nacie/model.py](nacie/model.py). The offline browser uses [src/cooling/thermal.js](src/cooling/thermal.js). When changing model equations or constants, update both implementations and run `python tests/numerical/python_model.test.py` with Node.js installed to compare their outputs.

## Demonstrate a pin outage

1. Open **Run setup** and select **Reset inputs**. The dashboard computes a 10 s all-on reference at 2.56 kg/s with a 30 kW electrical setting. The initial straight line shows all 19 calculated average walls at equilibrium.
2. In **Detail**, click or tap the orange cap marked **3**. Keyboard users can Tab to a cap and press Space or Enter. It turns grey. The 18 survivors now request 1.667 kW each. A second outage increases that to 1.765 kW.
3. Press **Run**. The model applies the outages at time zero. The selected pins receive no further electrical power. They continue to heat the flowing coolant as they cool. The surviving pins warm slightly. Choose **Walls & coolant** to see why the outlet remains almost unchanged. At the reference flow the model holds total active power at 27 kW.
4. Drag the time slider or click the plot. Hover over the plot or focus the time slider to inspect the wall readings. Switch to **Run data** to see the completed run summary and its highlighted sample. Selecting a row moves the shared time cursor. In **Pin history**, select a pin to inspect its signed heat transfer and stored energy. Scroll across the tables for more columns. Pin 3 view focuses its trace. Choose **All pins** in the trace menu to restore the group.
5. Choose **Gas off** for natural circulation at 1.31 kg/s. **No coolant** sets flow to zero and starts a separate loss-free dry calculation at 25 °C. Enter another positive rate for custom flow. Press **Run** after edits. The caption in **Run data** identifies the completed result and its exports. Switch tabs with a click or focus a tab and use the left and right arrow keys.

Equal sharing is a hypothetical comparison. The warning above the indicative 12.35 kW per pin leaves the requested power intact. With all pins off, delivered power is zero. This demo cannot predict local hot spots or establish safe electrical settings. See [MODEL.md](docs/MODEL.md) for equations, assumptions and measured differences.

## One dashboard, four scales

Open [the dashboard](index.html). Use the vertical buttons on the right edge of the viewport to select Pin 3, Detail, FPS or Loop. Scroll over the model to zoom about the pointer from 100% to 1200%. The + and − buttons zoom about the viewport centre. Middle-drag to orbit, Shift + middle-drag to pan and Ctrl + middle-drag to zoom. Home or the percentage fits the model. With viewport focus, numpad 2/4/6/8 orbit and numpad +/− zoom. The curved arrow returns to Detail with the existing orthographic **Top view** and fits all 19 pins. By default the other levels open isometrically to show their length. Choosing a camera angle or rotating the model retains that orientation across levels until Reset view. It leaves the selected pins, inputs and results unchanged. [Pin 3](index.html#level3) also opens directly in this dashboard.

| Zoom step | Visual change |
|---|---|
| Detail → Pin 3 | The frame and 18 peers retract. Pin 3 holds at Detail size for 0.28 s, then extends to show the 600 mm heated section with its orange wire. |
| Pin 3 → Detail | The pin returns to Detail proportions before the neighbouring outlines reappear. |
| Detail → FPS | The compact bundle narrows as the full assembly is drawn. |
| FPS → Loop | The assembly contracts into its location on the loop drawing. |

The drawings stay still between changes. The operating system’s reduced-motion setting skips transitions. A new interaction can interrupt the transition. The camera projects fresh geometry during each transition. SVG exports use the settled view.

**Viewport navigation.** Drag the upper-right XYZ gizmo to orbit. Select a solid or hollow handle to face an axis from either direction. Click the facing handle to reverse it. Use the bottom-left zoom controls and Shift + middle-drag to pan. The first button below the gizmo or Numpad 5 with viewport focus switches between orthographic (default) and perspective. The camera angle is independent of projection. The grid button shows a reference plane and X, Y and Z axes through the model centre. It follows the camera, uses adaptive spacing and switches to a vertical plane at low elevations. The grid is a visual guide without physical units and stays out of exports.

**Alternate FPS.** The double arrow switches from true scale to the earlier representative view with a shortened axis. The 720 ms transition interpolates the axial dimensions of rods, terminals, wire and sensor planes together. Click again during the transition to reverse it. Reduced motion skips the animation. Use Side view or Isometric to see the axial change. Reset view restores true proportions.

**Exploded view.** The layers button separates the pins and wrapper in Detail or moves the vessel, exchanger, valves, flow meter and FPS away from the pipes in Loop. Dashed guides mark their assembly locations. The [Anatomy project](https://github.com/wheresryan22/anatomy), [exploded illustration examples](https://github.com/GitToDaChoppa/anatomy-figures) and [SOLIDWORKS radial explode](https://help.solidworks.com/2024/english/SolidWorks/sldworks/t_exploding_about_axis_help.htm) informed the presentation.

**Pin view.** Horizontal middle-button drags spin the wire around the pin axis. Vertical drags tilt about the midpoint. The view menu and reset work at this scale too. The double arrow enlarges only the transverse dimensions by 10×. Press again for true proportions. The eye toggles the three markers. Use ⓘ for labels and assumptions.

Use the eye to inspect the 67 sensor positions in Full FPS or a selected section in Detail. Select a marker or thermocouple from the list. A, B and C on Pin 3 indicate heights. The calculation resolves one average heated wall per pin. The square information button shows drawing labels and opens a closable guide beside the zoom controls. **Method** is beside the workspace tabs. In Loop select the FPS to inspect it. Only Detail changes the powered subset.

## Save a run

Open **Run data** for the three CSV sections. The expand button beside CSV fills the window. Press Escape or click the close button to return. Both the viewport and Run data respect the system reduced-motion setting. **Settings & sources** includes the nominal 30 kW setting as 30,000 W. Plot export controls stay in **Run setup**.

- **Power & energy → Bundle CSV** includes the full active-section power and energy balance, coolant temperatures and flow. Dry coolant temperatures are blank.
- **Pin history → All pins CSV** includes one row per time and pin, regardless of which traces are visible.
- **Settings & sources → Settings CSV** records the outage set, constants, units, classifications, assumptions and references. IDs in lists use a vertical bar. CSVs use UTF-8 with a byte order mark for Excel, decimal points and unrounded numerical values. The on-screen table rounds for readability.
- The **SVG** button beside the plot exports the displayed traces, axes, run caption and legend. **PDF** opens the print dialog for this figure. Select Save as PDF. The download icon inside the viewport saves the current drawing as SVG, including any setup changes.
- The solver samples every 0.1 s and at the exact final time. Tables page after 200 samples. A browser run supports up to 10,000 s. Long pin CSVs can exceed a worksheet's row capacity. The 10 s default exports 101 bundle rows and 1,919 pin rows.

## Verification

Run commands from the dashboard folder. The full suite includes historical tests for Test 1.html, which is absent from this checkout. To check the four-phase dashboard independently, run python tests/browser/workbench.test.py.

```powershell
python tests/check.py
```

The checks use Node.js, Python 3.10+ and Python Playwright with Chromium. To install the browser test dependencies in your Python environment, run `python -m pip install playwright` and `python -m playwright install chromium`. Opening the simulator requires only a browser.

For a quick numerical check, run `node tests/numerical/thermal.test.js`.

## Dashboard connections

The pages work offline. The browser loads local scripts and saved data. Running Python is optional for viewing results. Keep the HTML files beside the src directory.

| Page | Dependencies |
|---|---|
| [Four-phase workbench](workbench.html) | Electrical and Thermal calculations in the page, Cooling and Coupled scripts, shared viewer |
| [Cooling](index.html) and [Pin 3 shortcut](pin.html) | [Cooling solver and controls](src/cooling/) and [viewer](src/viewer/) |
| [Coupled simulator](test.html) | [Channel engine and saved data](src/coupled/) plus viewer and shared styles |
| [Saved channel results](channels.html) | Standalone export from [channel_map.py](../nacie_python/channel_map.py) |

[dashboard_data.py](../nacie_python/dashboard_data.py) generates [data.js](src/coupled/data.js) for the coupled engine. The [Python package](nacie/) provides a separate command-line model.

## Directory guide

- [Docs](docs/) contains design, model and test notes. [Examples](examples/) contains a sample outage export.
- [Research](research/) contains study scripts, [input tables](research/data/), [results](research/results/) and [source data](research/sources/).
- [Tests](tests/) separates [browser checks](tests/browser/) from [numerical comparisons](tests/numerical/).
- [Legacy](legacy/) preserves the older electrical and workspace code. The current pages load their assets from src.

The assembly uses original orthographic geometry drawn in JavaScript. The visual reference was the academic figure sheet in `IITB/output/twin-figures/plates/check.jpg`. Detail illustrates the winding with two turns inside a compact cutaway. Full FPS uses equal scales along and across the 2,000 mm assembly. Choose Side view and ⓘ to read axial dimensions or Top view to see pin spacing. The 670 mm terminal region is inferred and its shape is schematic. The thermal calculations use the 600 mm heated length. See [drawing dimensions and sources](docs/MODEL.md#geometry-and-instrumentation) for the assumptions.
