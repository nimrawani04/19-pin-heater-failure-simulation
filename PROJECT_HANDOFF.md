# SimCollab project handoff

The initial review on 31 December 2026 recorded the local state before publication. The saqib branch includes the workbench, reorganization and [study materials](documentation/study/). These changes were prepared on top of 866e8bf, which added boron nitride data after the review. The inventory and study guide describe the earlier working tree at 960a204.

## Repository snapshot before this handoff

- main at 960a204 tracks the local origin/main reference at the same commit. Both origin URLs are https://github.com/nimrawani04/19-pin-heater-failure-simulation.git. This was a local check without fetching or verifying remote write access.
- Local and remote-tracking branch pairs also exist for gods-work (ebc7e45), seventh-day (fa86358) and smooth-views (1d7d753). Recent history includes the pin 3 thermocouple display, merged smooth views and coolant-flow work.
- 789 tracked files. No staged edits. There were 11 modified paths, 120 unstaged deleted paths and 125 untracked files before adding this handoff. Use git status --short -uall to see individual files. git diff alone omits untracked destinations.
- All 120 old paths have plausible destinations. 99 matched content after normalizing CRLF for text. 21 had matching names with edits. The review files in documentation/study/ map every path and show abbreviated diffs. The inventory is a review aid, not a backup.

## Change groups

1. Eleven ZIP snapshots moved under archives. Modelica studies, runners and saved results are grouped under modelica by electrical, thermal, resistance, coupled, field and loop study. Three browser helpers moved under tools/browser.
2. Dashboard moves cover docs, examples, legacy electrical and workspace, research data/results/sources, cooling, coupled, viewer and browser/numerical tests. The 21 edited moves mostly update paths or test roots. The coupled bundle renderer also changes direct pin navigation for views without axial data.
3. The 11 existing modified paths comprise README.md, START_HERE.md, dashboard/README.md, dashboard/index.html, dashboard/test.html, dashboard/research/DEVELOPMENT_PLAN.md, dashboard/research/study.py, dashboard/tests/check.py, nacie_python/dashboard_data.py, nacie_python/write_modelica54.py and requirements.txt. They update navigation, imports, data locations, recursive test discovery and generator paths.
4. Five new paths beyond the likely moves are dashboard/workbench.html, dashboard/tests/browser/workbench.test.py, documentation/19_heater_power_compensation.pdf, documentation/PHASED_DASHBOARD.md and modelica/README.md.

## Current architecture and evidence

Open dashboard/workbench.html. Keep the existing charcoal/light interface, segmented controls, default plan camera, transitions, 3D assets and expandable Run data. Selection is shared. The first two models are inline. Phase 1 is a fixed 28.8 ohm illustrative circuit. Phase 2 integrates energy from 25 degrees C with an illustrative 100 J/K default. The compensation PDF belongs only to the electrical example. Never apply its rating to the research pins.

Phase 3 adapts dashboard/src/cooling/thermal.js with 67 J/K, 90% active heat and prescribed flow. Phase 4 uses dashboard/src/coupled/data.js and engine.js with the viewer, axial cells, 54 channels and a common supply. nacie_python/channels.py is the research reference. nacie_python/dashboard_data.py writes the browser data. nacie_python/write_modelica54.py generates modelica/loop/ChannelLoop54.mo from FullLoop19.mo. Avoid overwriting saved outputs during review.

Read research/ASSUMPTIONS.md, SOURCES.md, PARAMETERS.csv and ADP07_prediction.md. Distinguish loop.py calibration from channels.py. The latter uses 40 s gas decay and 21.3 W/(m K) conduction. Use nacie_python/control54_results over older hotspot_study, mpc_study and sweep_final results. Saved predictive control is separate from live feedback. ADP07 passed the recorded criteria on held-back curves but showed local errors up to 56 degrees C. It does not establish physical performance of the hypothetical failure controller.

## Verification and open issues

- Passed in this review using the existing environment: dashboard/tests/browser/workbench.test.py, all three numerical JS tests, numerical/python_model.test.py, dashboard/research/benchmark_checks.py, nacie_python/verify.py and test_model.py.
- nacie_python/test_channels.py passed geometry, energy, flow, timing and temperature checks. RMS errors for gas on, peak and gas off were 3.2, 6.6 and 3.5 degrees C for ADP10 and 10.8, 18.1 and 12.8 for ADP06. ADP06 S2 minus S5 at plane C was +14 degrees C versus +24 measured. Passing thresholds still leaves local error.
- Fresh Chromium export from the expanded Phase 1 report had 501 data rows. Pin 8 at 4 s, 28.421064 kW after opening, 30 kW at 6 s, 296.842176 kJ delivered and 3.157872 kJ unmet at 10 s. Input duty is rounded to 78.9474%. This is a software check.
- The main reorganization appears intact for the paths exercised. The workbench link at line 900 points to MODEL.md instead of docs/MODEL.md. dashboard/docs/MODEL.md also references absent Test 1.html, FIRST_SHOWABLE_MODEL.md, SHOWABLE_LOG.md, SINGLE_PIN.md and a local paper PDF named 1-s2.0-S0029549318301705-main.pdf.
- dashboard/tests/browser/workspace.test.py and part of pin_viewer.test.py expect dashboard/Test 1.html. No such entry appeared in the local tree, local all-branch history for that path or top-level archive ZIP listings. Preserve both tests. Recover the historical HTML if available or review the historical selectors against a separately restored fixture. Pointing them at workbench.html would change their contract.
- Python 3.11.9 and Node 24.14.0 were available. Python lacks websocket-client and the local .browser folder was absent. Check that dependency before using historical Firefox scripts. Installed Playwright 1.59.0, NumPy 2.4.2, pandas 2.3.3 and Matplotlib 3.10.8 differ from requirements.txt. SciPy 1.17.1 matches. No packages changed.
- This was a scoped review. No full browser suite, Modelica generation, fresh full coupled parity comparison, new experimental validation or controller sweeps were performed. Prior session reports of generator and coupled parity checks remain historical.

## Next work after review

Start with the study guide page 11 and the companion pilot CSV. Predict and compare fixed duty, instantaneous and delayed correction, boundary, saturation, all-off, endpoint and identity cases. Use the expanded export. Keep the case inputs separately. The existing controller intervenes at 40% of duration plus delay even with an empty failure set. Manual means unchanged duty.

After the pilot, prioritize settings capture, signed target margin and an independent analytical reference before batch sweeps. The guide proposes 1,124 block entries before deduplication. Do not count them as executed runs. Keep the electrical controls separate from the research solver. No simulation physics, dashboard code or existing files were edited for this review.
