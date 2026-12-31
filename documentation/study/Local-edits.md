# Local edits against 960a204

Review only. Includes 11 modifications and 21 probable moves with edits. Context is abbreviated. See Change-review.csv for the full inventory.
## README.md

```diff
--- README.md
+++ README.md
@@ -2,3 +2,3 @@

-Reduced-order models of the NACIE-UP heater bundle: 19 pins, 54 coolant channels, the lead-bismuth loop, failure sweeps, control studies and a dashboard. Read [START_HERE.md](START_HERE.md) first.
+Reduced-order models of the NACIE-UP heater bundle: 19 pins, 54 coolant channels, the lead-bismuth loop, failure sweeps, control studies and a dashboard. Open the [four-phase workbench](dashboard/workbench.html) for presentations or see [START_HERE.md](START_HERE.md) for the project map.

```

## START_HERE.md

```diff
--- START_HERE.md
+++ START_HERE.md
@@ -6,2 +6,4 @@
 ---|---
+[dashboard/workbench.html](dashboard/workbench.html) | Four-phase presentation with fullscreen run data
+[documentation](documentation/PHASED_DASHBOARD.md) | Phase plan and scope of the Phase 1 compensation example
 [dashboard/index.html](dashboard/index.html) | Quick live simulator from Sim. Average pin temperatures only
@@ -13,2 +15,9 @@
 [research/PARAMETERS.csv](research/PARAMETERS.csv), [PIN_DATA.md](research/PIN_DATA.md) | Where the numbers come from
+
+## Files and tools
+
+- [Modelica studies](modelica/README.md) group each model with its scripts, plots and saved data.
+- [Research](research/SOURCES.md) lists the sources. [Comparison](comparison/) covers the two original projects.
+- [Browser checks](tools/browser/) contains the Firefox checks for the Python pages, sweeps and controlled model. Dashboard tests remain in [dashboard/tests](dashboard/tests/).
+- [Archives](archives/) contains the original ZIP snapshots. These may predate the working files.

```

## modelica/field/check_maps.py

```diff
--- check_maps.py
+++ modelica/field/check_maps.py
@@ -1,3 +1,3 @@
 import sys,json,pathlib
-sys.path.insert(0,'.browser')
+sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[2]/'.browser'))
 import websocket
```

## tools/browser/check_python.py

```diff
--- check_python.py
+++ tools/browser/check_python.py
@@ -1,3 +1,3 @@
 import sys,json,pathlib
-sys.path.insert(0,'.browser')
+sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[2]/'.browser'))
 import websocket
@@ -24,3 +24,3 @@
     tab=dict(context=context)
-    root=pathlib.Path('nacie_python').resolve()
+    root=pathlib.Path(__file__).resolve().parents[2]/'nacie_python'
     for name in ['results/viewer','loop_results/viewer','loop_results/graphs']:
```

## tools/browser/check_sweep.py

```diff
--- check_sweep.py
+++ tools/browser/check_sweep.py
@@ -1,3 +1,3 @@
 import sys,json,pathlib
-sys.path.insert(0,'.browser')
+sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[2]/'.browser'))
 import websocket
@@ -24,3 +24,3 @@
     tab=dict(context=context)
-    root=pathlib.Path('nacie_python').resolve()
+    root=pathlib.Path(__file__).resolve().parents[2]/'nacie_python'

```

## dashboard/docs/MODEL.md

```diff
--- dashboard/MODEL.md
+++ dashboard/docs/MODEL.md
@@ -2,3 +2,3 @@

-The original [dashboard](index.html) runs [thermal.js](src/thermal.js). The objective for this first demonstration is to redistribute a fixed **electrical input** when pins are disabled. Whether the research objective should instead be coolant pickup, bulk rise or specific wall temperatures remains open. [Test 1](Test%201.html) retains the earlier independent electrical demo and steady-state sweep.
+The original [dashboard](../index.html) runs [thermal.js](../src/cooling/thermal.js). The objective for this first demonstration is to redistribute a fixed **electrical input** when pins are disabled. Whether the research objective should instead be coolant pickup, bulk rise or specific wall temperatures remains open. [Test 1](Test%201.html) retains the earlier independent electrical demo and steady-state sweep.

@@ -27,3 +27,3 @@

-Use SI units with absolute temperature readings displayed in °C and differences in K. Inputs stay fixed after the outage. The [specification](research/FIRST_SHOWABLE_MODEL.md) and Settings CSV give the source of each value.
+Use SI units with absolute temperature readings displayed in °C and differences in K. Inputs stay fixed after the outage. The [specification](../research/FIRST_SHOWABLE_MODEL.md) and Settings CSV give the source of each value.

@@ -60,3 +60,3 @@

-See [test results and implementation decisions](research/SHOWABLE_LOG.md). The measured gas command took about one second. The coolant response took longer. These fixed-flow runs do not reconstruct a gas shutoff transient.
+See [test results and implementation decisions](../research/SHOWABLE_LOG.md). The measured gas command took about one second. The coolant response took longer. These fixed-flow runs do not reconstruct a gas shutoff transient.

@@ -64,3 +64,3 @@

-The origin for height is the start of heating. In the top view, x points right and y down, matching the orientation of the pin numbers in Figure 2. [Geometry data](src/viewer/geometry.js) uses millimetres. Orthographic projection is the dimensional reference. Perspective uses a depth-dependent pinhole scale for the rod ends, wire paths, wrapper, sensors and loop geometry. Fitting diameters, cap ellipses and wire stroke widths use illustrative approximations. The wheel adjusts the camera without changing dimensions. Exploded Detail multiplies the pin centre offsets by 1.78. Exploded Loop offsets whole components from their pipe connections. The alternate FPS uses the earlier 0.615 drawing units/mm axially and 61/8.4 units/mm transversely. The lead, stations and hardware use a shared axial conversion. All physical dimensions refer to the assembled model. Dimension labels and sensor inspection use assembled geometry.
+The origin for height is the start of heating. In the top view, x points right and y down, matching the orientation of the pin numbers in Figure 2. [Geometry data](../src/viewer/geometry.js) uses millimetres. Orthographic projection is the dimensional reference. Perspective uses a depth-dependent pinhole scale for the rod ends, wire paths, wrapper, sensors and loop geometry. Fitting diameters, cap ellipses and wire stroke widths use illustrative approximations. The wheel adjusts the camera without changing dimensions. Exploded Detail multiplies the pin centre offsets by 1.78. Exploded Loop offsets whole components from their pipe connections. The alternate FPS uses the earlier 0.615 drawing units/mm axially and 61/8.4 units/mm transversely. The lead, stations and hardware use a shared axial conversion. All physical dimensions refer to the assembled model. Dimension labels and sensor inspection use assembled geometry.

@@ -90,4 +90,4 @@

-The loop uses approximately 7.7 m vertical and 2.4 m horizontal runs, a 62.68 mm bore and 5.5 m between the heated-section and exchanger centers. Earlier descriptions round the height to 8 m. Shell diameters, terminal fittings, bends, injection tube extent and probe offsets are schematic. The camera projects pipe and fitting axes and sorts components by depth. Branch offsets and fitting radii serve illustration only. Component-level sorting can give approximate occlusion near end-on views. See [Pin 3 geometry](research/SINGLE_PIN.md#pin-geometry) for the true-scale spacer. TP101, TP102, TP104, TP105 and TP106 match Figure 1. TP103, TP107 and TP310 come from the supplemental instrumentation description. These loop probes are separate from the 67 bundle sensors. [Loop dimensions, p. 2](https://conferences.iaea.org/event/436/contributions/38354/attachments/22662/39349/FR26-509.pdf#page=2) · [Loop instrumentation, pp. 2–3](https://conferences.iaea.org/event/239/papers/19792/files/9477-NACIE_Transient_Paper27_rev02.pdf#page=2)
+The loop uses approximately 7.7 m vertical and 2.4 m horizontal runs, a 62.68 mm bore and 5.5 m between the heated-section and exchanger centers. Earlier descriptions round the height to 8 m. Shell diameters, terminal fittings, bends, injection tube extent and probe offsets are schematic. The camera projects pipe and fitting axes and sorts components by depth. Branch offsets and fitting radii serve illustration only. Component-level sorting can give approximate occlusion near end-on views. See [Pin 3 geometry](../research/SINGLE_PIN.md#pin-geometry) for the true-scale spacer. TP101, TP102, TP104, TP105 and TP106 match Figure 1. TP103, TP107 and TP310 come from the supplemental instrumentation description. These loop probes are separate from the 67 bundle sensors. [Loop dimensions, p. 2](https://conferences.iaea.org/event/436/contributions/38354/attachments/22662/39349/FR26-509.pdf#page=2) · [Loop instrumentation, pp. 2–3](https://conferences.iaea.org/event/239/papers/19792/files/9477-NACIE_Transient_Paper27_rev02.pdf#page=2)

-**Source** — R. Marinari et al., “Experimental tests and post-test analysis of non-uniformly heated 19-pins fuel bundle cooled by Heavy Liquid Metal,” *Nuclear Engineering and Design* 343 (2019), 166–177, [doi:10.1016/j.nucengdes.2018.12.024](https://doi.org/10.1016/j.nucengdes.2018.12.024). [Local paper, §§2–5 and 8](research/sources/1-s2.0-S0029549318301705-main.pdf)
+**Source** — R. Marinari et al., “Experimental tests and post-test analysis of non-uniformly heated 19-pins fuel bundle cooled by Heavy Liquid Metal,” *Nuclear Engineering and Design* 343 (2019), 166–177, [doi:10.1016/j.nucengdes.2018.12.024](https://doi.org/10.1016/j.nucengdes.2018.12.024). [Local paper, §§2–5 and 8](../research/sources/1-s2.0-S0029549318301705-main.pdf)
```

## dashboard/README.md

```diff
--- dashboard/README.md
+++ dashboard/README.md
@@ -2,3 +2,5 @@

-Open [index.html](index.html) directly in a modern browser. The simulator works offline. Keep the src folder next to the HTML file. The [Pin 3 shortcut](pin.html) opens the same dashboard focused on pin 3. For project history and next steps, see [START_HERE](START_HERE.md), the [development plan](research/DEVELOPMENT_PLAN.md) and the [implementation record](research/SHOWABLE_LOG.md).
+Open [workbench.html](workbench.html) for the four-phase dashboard. Select Run data and expand it to review outputs.
+
+Open [index.html](index.html) directly in a modern browser. The simulator works offline. Keep the src folder next to the HTML file. The [Pin 3 shortcut](pin.html) opens the same dashboard focused on pin 3. For project history and next steps, see [START_HERE](../START_HERE.md) and the [development plan](research/DEVELOPMENT_PLAN.md).

@@ -27,3 +29,3 @@

-The Python implementation lives in [nacie/model.py](nacie/model.py). The offline browser uses [src/thermal.js](src/thermal.js). When changing model equations or constants, update both implementations and run `python tests/python_model.test.py` with Node.js installed to compare their outputs.
+The Python implementation lives in [nacie/model.py](nacie/model.py). The offline browser uses [src/cooling/thermal.js](src/cooling/thermal.js). When changing model equations or constants, update both implementations and run `python tests/numerical/python_model.test.py` with Node.js installed to compare their outputs.

@@ -37,3 +39,3 @@

-Equal sharing is a hypothetical comparison. The warning above the indicative 12.35 kW per pin leaves the requested power intact. With all pins off, delivered power is zero. This demo cannot predict local hot spots or establish safe electrical settings. See [MODEL.md](MODEL.md) for equations, assumptions and measured differences.
+Equal sharing is a hypothetical comparison. The warning above the indicative 12.35 kW per pin leaves the requested power intact. With all pins off, delivered power is zero. This demo cannot predict local hot spots or establish safe electrical settings. See [MODEL.md](docs/MODEL.md) for equations, assumptions and measured differences.

@@ -74,3 +76,3 @@

-From the project root, run all three Node.js tests, the research benchmark checks and all four Chromium tests with one command.
+Run commands from the dashboard folder. The full suite includes historical tests for Test 1.html, which is absent from this checkout. To check the four-phase dashboard independently, run python tests/browser/workbench.test.py.

@@ -82,20 +84,24 @@

-For a quick numerical check, run `node tests/thermal.test.js`. Individual test commands and offline studies are listed in [START_HERE](START_HERE.md#reproduce-from-the-project-root).
+For a quick numerical check, run `node tests/numerical/thermal.test.js`.

-## Repository guide
+## Dashboard connections

-| Location | Contents |
+The pages work offline. The browser loads local scripts and saved data. Running Python is optional for viewing results. Keep the HTML files beside the src directory.
+
+| Page | Dependencies |
 |---|---|
-| [index.html](index.html) | Main offline dashboard |
-| [src/](src/) | [Thermal solver](src/thermal.js), run controls, plots and exports |
-| [src/viewer/](src/viewer/) | Shared 3D renderer, geometry, navigation and base styles |
-| [tests/](tests/) | Numerical and browser regression tests |
-| [legacy/](legacy/) | Scripts and styles for [Test 1](Test%201.html) and an early Python heater example |
-| [research/](research/) | Development plan, implementation log, study scripts, figures and data |
-| [research/sources/](research/sources/) | Local paper, INL inputs and provenance notes |
-| [research/references/](research/references/) | Visual references for viewport navigation |
-| [archives/](archives/) | Previous simulator ZIP and separate 13-point pin prototype |
+| [Four-phase workbench](workbench.html) | Electrical and Thermal calculations in the page, Cooling and Coupled scripts, shared viewer |
+| [Cooling](index.html) and [Pin 3 shortcut](pin.html) | [Cooling solver and controls](src/cooling/) and [viewer](src/viewer/) |
+| [Coupled simulator](test.html) | [Channel engine and saved data](src/coupled/) plus viewer and shared styles |
+| [Saved channel results](channels.html) | Standalone export from [channel_map.py](../nacie_python/channel_map.py) |

-[The experimental Test 1](Test%201.html) retains the old perspective startup, splitter, one-second sweep and separate electrical demo. Its local source checkpoint is `test-1`. The previous original dashboard was tagged `perspective-1`. The old ZIP and revision 3 PDF predate this build.
+[dashboard_data.py](../nacie_python/dashboard_data.py) generates [data.js](src/coupled/data.js) for the coupled engine. The [Python package](nacie/) provides a separate command-line model.

-The assembly uses original orthographic geometry drawn in JavaScript. The visual reference was the academic figure sheet in `IITB/output/twin-figures/plates/check.jpg`. Detail illustrates the winding with two turns inside a compact cutaway. Full FPS uses equal scales along and across the 2,000 mm assembly. Choose Side view and ⓘ to read axial dimensions or Top view to see pin spacing. The 670 mm terminal region is inferred and its shape is schematic. The thermal calculations use the 600 mm heated length. See [drawing dimensions and sources](MODEL.md#geometry-and-instrumentation) for the assumptions.
+## Directory guide
+
+- [Docs](docs/) contains design, model and test notes. [Examples](examples/) contains a sample outage export.
+- [Research](research/) contains study scripts, [input tables](research/data/), [results](research/results/) and [source data](research/sources/).
+- [Tests](tests/) separates [browser checks](tests/browser/) from [numerical comparisons](tests/numerical/).
+- [Legacy](legacy/) preserves the older electrical and workspace code. The current pages load their assets from src.
+
+The assembly uses original orthographic geometry drawn in JavaScript. The visual reference was the academic figure sheet in `IITB/output/twin-figures/plates/check.jpg`. Detail illustrates the winding with two turns inside a compact cutaway. Full FPS uses equal scales along and across the 2,000 mm assembly. Choose Side view and ⓘ to read axial dimensions or Top view to see pin spacing. The 670 mm terminal region is inferred and its shape is schematic. The thermal calculations use the 600 mm heated length. See [drawing dimensions and sources](docs/MODEL.md#geometry-and-instrumentation) for the assumptions.
```

## dashboard/index.html

```diff
--- dashboard/index.html
+++ dashboard/index.html
@@ -7,3 +7,3 @@
   <link rel="stylesheet" href="src/viewer/style.css">
-  <script src="src/thermal.js" defer></script>
+  <script src="src/cooling/thermal.js" defer></script>
   <script src="src/viewer/geometry.js" defer></script>
@@ -14,6 +14,6 @@
   <link rel="stylesheet" href="src/viewer/pin.css">
-  <link rel="stylesheet" href="src/run.css">
-  <script src="src/run-data.js" defer></script>
-  <script src="src/temperature.js" defer></script>
-  <script src="src/run.js" defer></script>
+  <link rel="stylesheet" href="src/cooling/run.css">
+  <script src="src/cooling/run-data.js" defer></script>
+  <script src="src/cooling/temperature.js" defer></script>
+  <script src="src/cooling/run.js" defer></script>
 </head>
@@ -223,3 +223,3 @@
   <p>Detail shortens the rods and illustrates two spacer turns. Full FPS uses true proportions unless representative mode is active. Pin 3 labels show heights. Probe markers indicate locations only.</p>
-  <p>See <a href="https://doi.org/10.1016/j.nucengdes.2018.12.024" target="_blank" rel="noopener">Marinari et al. (2019), Tables 2–5</a> and <a href="MODEL.md" target="_blank" rel="noopener">model notes</a>.</p>
+  <p>See <a href="https://doi.org/10.1016/j.nucengdes.2018.12.024" target="_blank" rel="noopener">Marinari et al. (2019), Tables 2–5</a> and <a href="docs/MODEL.md" target="_blank" rel="noopener">model notes</a>.</p>
 </dialog>
```

## dashboard/research/DEVELOPMENT_PLAN.md

```diff
--- dashboard/research/DEVELOPMENT_PLAN.md
+++ dashboard/research/DEVELOPMENT_PLAN.md
@@ -2,3 +2,3 @@

-> **New chat** — Read [the current handoff](../START_HERE.md) first. The first showable build is implemented in [index.html](../index.html). Older defaults and research phases below describe earlier work or future options.
+> **New chat** — Read [the current handoff](../../START_HERE.md) first. The first showable build is implemented in [index.html](../index.html). Older defaults and research phases below describe earlier work or future options.

@@ -39,3 +39,3 @@
 - [x] Apply the follow-up UI revision. Run setup and Run data use separate folder tabs aligned to the viewport. Keep the nominal setting in Settings & sources, the summary in Run data and interactive readings on inspection. Test camera fit, matched cap styling, FPS morph reversal, keyboard tab selection and fixed layout when annotations change.
-- [x] Test six flows × 20 outage counts at 10.037 s. Peak residual ≤ 3.28 × 10⁻⁹ J. Reducing RK4 steps from 0.01 to 0.005 s changed wall values by ≤ 2.37 × 10⁻⁷ K. Three Node suites, four Chromium suites, the offline study and benchmark checks passed. See [test log](SHOWABLE_LOG.md) and [model notes](../MODEL.md).
+- [x] Test six flows × 20 outage counts at 10.037 s. Peak residual ≤ 3.28 × 10⁻⁹ J. Reducing RK4 steps from 0.01 to 0.005 s changed wall values by ≤ 2.37 × 10⁻⁷ K. Three Node suites, four Chromium suites, the offline study and benchmark checks passed. See [test log](SHOWABLE_LOG.md) and [model notes](../docs/MODEL.md).
 - [ ] Confirm the target and validate response times, spatial effects and power limits independently before optimization.
@@ -55,3 +55,3 @@
 - [x] Add a representative FPS toggle, orange spacer wires, smoother end views and an exploded loop. These are display changes only.
-- [x] Default Full FPS uses the same scale on all axes. Side and top projections are checked with rendered measurements in tests/viewer.test.py. The 670 mm terminal allocation remains an estimate. See [geometry notes](../MODEL.md#fps-and-loop).
+- [x] Default Full FPS uses the same scale on all axes. Side and top projections are checked with rendered measurements in tests/browser/viewer.test.py. The 670 mm terminal allocation remains an estimate. See [geometry notes](../docs/MODEL.md#fps-and-loop).
 - [x] Retain rotation about the pin centre, staged isolation, orange 262 mm lead, information labels and three marker positions.
```

## dashboard/research/study.py

```diff
--- dashboard/research/study.py
+++ dashboard/research/study.py
@@ -4,3 +4,3 @@
 python study.py --off 1 2 3 --k 4       # custom counterfactual
-python study.py --csv comparisons.csv   # 19 singles, 171 pairs and selected masks
+python study.py --csv results/new_comparisons.csv   # 19 singles, 171 pairs and selected masks

@@ -16,3 +16,3 @@

-ROOT = Path(__file__).resolve().parent
+ROOT = Path(__file__).resolve().parent / "data"
 W = dict(zip(("S2", "S5", "S22", "S26", "S33"), (.058, .058, .346, .179, .359)))
```

## dashboard/src/coupled/bundle.js

```diff
--- dashboard/src/test/bundle.js
+++ dashboard/src/coupled/bundle.js
@@ -805,2 +805,10 @@
     }
+    // A viewer without axial data uses the four-stop camera path.
+    if(svg.hasAttribute("data-direct-pin") && (here===PIN || goal===PIN)){
+      const destination=goal;
+      goal=null;
+      place(destination);
+      fly(here===PIN?3:here,destination===PIN?3:destination);
+      return;
+    }
     const next=here+Math.sign(goal-here),first=!chained,last=next===goal,named=next===2 || next===4;
```

## dashboard/test.html

```diff
--- dashboard/test.html
+++ dashboard/test.html
@@ -8,15 +8,15 @@
   <link rel="stylesheet" href="src/viewer/pin.css">
-  <link rel="stylesheet" href="src/run.css">
-  <link rel="stylesheet" href="src/test/test.css">
-  <script src="src/test/data.js" defer></script>
-  <script src="src/test/engine.js" defer></script>
+  <link rel="stylesheet" href="src/cooling/run.css">
+  <link rel="stylesheet" href="src/coupled/coupled.css">
+  <script src="src/coupled/data.js" defer></script>
+  <script src="src/coupled/engine.js" defer></script>
   <script src="src/viewer/geometry.js" defer></script>
   <script src="src/viewer/fps.js" defer></script>
-  <script src="src/test/slices.js" defer></script>
-  <script src="src/test/loop.js" defer></script>
+  <script src="src/coupled/slices.js" defer></script>
+  <script src="src/coupled/loop.js" defer></script>
   <script src="src/viewer/zoom.js" defer></script>
-  <script src="src/test/flow.js" defer></script>
-  <script src="src/test/bundle.js" defer></script>
-  <script src="src/test/plot.js" defer></script>
-  <script src="src/test/panel.js" defer></script>
+  <script src="src/coupled/flow.js" defer></script>
+  <script src="src/coupled/bundle.js" defer></script>
+  <script src="src/coupled/plot.js" defer></script>
+  <script src="src/coupled/panel.js" defer></script>
 </head>
```

## dashboard/tests/check.py

```diff
--- dashboard/tests/check.py
+++ dashboard/tests/check.py
@@ -11,6 +11,6 @@
     tests = ROOT / "tests"
-    for script in sorted(tests.glob("*.test.js")):
+    for script in sorted(tests.rglob("*.test.js")):
         subprocess.run(["node", script], cwd=ROOT, check=True)

-    for script in [ROOT / "research" / "benchmark_checks.py", *sorted(tests.glob("*.test.py"))]:
+    for script in [ROOT / "research" / "benchmark_checks.py", *sorted(tests.rglob("*.test.py"))]:
         subprocess.run([sys.executable, "-B", "-X", "utf8", script], cwd=ROOT, check=True)
```

## dashboard/tests/numerical/engine.html

```diff
--- dashboard/tests/engine.html
+++ dashboard/tests/numerical/engine.html
@@ -1,3 +1,3 @@
 <!doctype html><meta charset="utf-8"><title>Engine check</title><pre id="out">Running</pre>
-<script src="../src/test/data.js"></script><script src="../src/test/engine.js"></script>
+<script src="../../src/coupled/data.js"></script><script src="../../src/coupled/engine.js"></script>
 <script>
```

## dashboard/tests/numerical/model.test.js

```diff
--- dashboard/tests/model.test.js
+++ dashboard/tests/numerical/model.test.js
@@ -1,4 +1,4 @@
-// Run with node tests/model.test.js. No browser or npm dependencies are needed.
+// Run with node tests/numerical/model.test.js. No browser or npm dependencies are needed.
 const assert = require("node:assert/strict");
-const { simulate, limitKW } = require("../legacy/model.js");
+const { simulate, limitKW } = require("../../legacy/workspace/model.js");

```

## dashboard/tests/numerical/pin.test.js

```diff
--- dashboard/tests/pin.test.js
+++ dashboard/tests/numerical/pin.test.js
@@ -1,3 +1,3 @@
 const assert=require("node:assert/strict");
-const {drive,temperature}=require("../legacy/pin-model.js");
+const {drive,temperature}=require("../../legacy/electrical/pin-model.js");
 for(const [key,value] of [["voltage",80],["current",20],["power",1600]]) {
```

## dashboard/tests/browser/pin_viewer.test.py

```diff
--- dashboard/tests/pin_viewer.test.py
+++ dashboard/tests/browser/pin_viewer.test.py
@@ -6,3 +6,3 @@

-ROOT = Path(__file__).resolve().parents[1]
+ROOT = Path(__file__).resolve().parents[2]

```

## dashboard/tests/numerical/python_model.test.py

```diff
--- dashboard/tests/python_model.test.py
+++ dashboard/tests/numerical/python_model.test.py
@@ -9,3 +9,3 @@

-ROOT = Path(__file__).resolve().parents[1]
+ROOT = Path(__file__).resolve().parents[2]
 sys.path.insert(0, str(ROOT))
@@ -14,3 +14,3 @@
 script = """
-const {simulate}=require('./src/thermal.js');
+const {simulate}=require('./src/cooling/thermal.js');
 const run=simulate(JSON.parse(process.argv[1])), s=run.settings;
```

## dashboard/tests/browser/run.test.py

```diff
--- dashboard/tests/run.test.py
+++ dashboard/tests/browser/run.test.py
@@ -6,3 +6,3 @@

-ROOT = Path(__file__).resolve().parents[1]
+ROOT = Path(__file__).resolve().parents[2]

```

## dashboard/tests/numerical/thermal.test.js

```diff
--- dashboard/tests/thermal.test.js
+++ dashboard/tests/numerical/thermal.test.js
@@ -1,3 +1,3 @@
 const assert = require("node:assert/strict");
-const {constants:C, coolant, simulate, exchange, allocate} = require("../src/thermal.js");
+const {constants:C, coolant, simulate, exchange, allocate} = require("../../src/cooling/thermal.js");
 const close = (x,y,tol=1e-8) => assert.ok(Math.abs(x-y)<tol, x+" vs "+y);
```

## dashboard/tests/browser/viewer.test.py

```diff
--- dashboard/tests/viewer.test.py
+++ dashboard/tests/browser/viewer.test.py
@@ -6,3 +6,3 @@

-ROOT = Path(__file__).resolve().parents[1]
+ROOT = Path(__file__).resolve().parents[2]

```

## dashboard/tests/browser/workspace.test.py

```diff
--- dashboard/tests/workspace.test.py
+++ dashboard/tests/browser/workspace.test.py
@@ -4,3 +4,3 @@

-ROOT = Path(__file__).resolve().parents[1]
+ROOT = Path(__file__).resolve().parents[2]

```

## modelica/electrical/firefox_run.py

```diff
--- firefox_run.py
+++ modelica/electrical/firefox_run.py
@@ -1,3 +1,3 @@
 import sys,json,pathlib
-sys.path.insert(0,'.browser')
+sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[2]/'.browser'))
 import websocket
```

## nacie_python/dashboard_data.py

```diff
--- nacie_python/dashboard_data.py
+++ nacie_python/dashboard_data.py
@@ -1,2 +1,2 @@
-"""Write ../dashboard/src/test/data.js: channel tables, start state, sensor comparison and study results."""
+"""Write ../dashboard/src/coupled/data.js: channel tables, start state, sensor comparison and study results."""
 import csv
@@ -10,3 +10,3 @@
 HERE=Path(__file__).resolve().parent
-OUT=HERE.parent/'dashboard/src/test/data.js'
+OUT=HERE.parent/'dashboard/src/coupled/data.js'
 STUDIES={'sweep':38,'hotspot':36,'delay':12,'mpc':62}   # rows of a finished study. All 19 pins off stops the flow and gives no row
```

## nacie_python/write_modelica54.py

```diff
--- nacie_python/write_modelica54.py
+++ nacie_python/write_modelica54.py
@@ -1,2 +1,2 @@
-"""Write ../ChannelLoop54.mo, the 54-channel model in Modelica, from FullLoop19.mo and the channel geometry.
+"""Write ../modelica/loop/ChannelLoop54.mo, the 54-channel model in Modelica, from FullLoop19.mo and the channel geometry.

@@ -9,3 +9,3 @@

-ROOT=Path(__file__).resolve().parent.parent
+ROOT=Path(__file__).resolve().parent.parent/'modelica'/'loop'
 num=lambda v:f'{v:.10g}'
```

## requirements.txt

```diff
--- requirements.txt
+++ requirements.txt
@@ -2,3 +2,3 @@

-# simulate.py
+# modelica/electrical/simulate.py
 pandas==3.1.2
@@ -10,3 +10,3 @@

-# browser scripts in the main folder
+# browser scripts in tools/browser and modelica
 websocket-client==1.9.2
```

## modelica/coupled/run_coupled.py

```diff
--- run_coupled.py
+++ modelica/coupled/run_coupled.py
@@ -1,3 +1,3 @@
 import sys,json,pathlib
-sys.path.insert(0,'.browser')
+sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[2]/'.browser'))
 import websocket
```

## modelica/field/run_field.py

```diff
--- run_field.py
+++ modelica/field/run_field.py
@@ -1,3 +1,3 @@
 import sys,json,pathlib
-sys.path.insert(0,'.browser')
+sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[2]/'.browser'))
 import websocket
```

## modelica/resistance/run_nacie.py

```diff
--- run_nacie.py
+++ modelica/resistance/run_nacie.py
@@ -1,3 +1,3 @@
 import sys,json,pathlib
-sys.path.insert(0,'.browser')
+sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[2]/'.browser'))
 import websocket
```

## modelica/thermal/run_thermal.py

```diff
--- run_thermal.py
+++ modelica/thermal/run_thermal.py
@@ -1,3 +1,3 @@
 import sys,json,pathlib
-sys.path.insert(0,'.browser')
+sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[2]/'.browser'))
 import websocket
```

## tools/browser/test_control.py

```diff
--- test_control.py
+++ tools/browser/test_control.py
@@ -1,3 +1,3 @@
 import sys,json,pathlib
-sys.path.insert(0,'.browser')
+sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[2]/'.browser'))
 import websocket
@@ -32,3 +32,3 @@
     if 'run' in sys.argv:
-        src=json.dumps(pathlib.Path('hotspot_study/Controlled19.mo').read_text().replace('Boolean compensate=true','Boolean compensate=false') if 'fixed' in sys.argv else pathlib.Path('hotspot_study/Controlled19.mo').read_text())
+        src=json.dumps((pathlib.Path(__file__).resolve().parents[2]/'hotspot_study'/'Controlled19.mo').read_text().replace('Boolean compensate=true','Boolean compensate=false') if 'fixed' in sys.argv else (pathlib.Path(__file__).resolve().parents[2]/'hotspot_study'/'Controlled19.mo').read_text())
         js("(()=>{let e=document.querySelector('#src');e.value="+src+";e.dispatchEvent(new Event('input',{bubbles:true}))})()")
```

## modelica/loop/test_fullmo.py

```diff
--- test_fullmo.py
+++ modelica/loop/test_fullmo.py
@@ -1,3 +1,3 @@
 import sys,json,pathlib
-sys.path.insert(0,'.browser')
+sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[2]/'.browser'))
 import websocket
```
