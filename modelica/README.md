# OpenModelica studies

See [RUN_MODELS.txt](RUN_MODELS.txt) for simulation settings. Run each script from its own study folder so relative paths resolve correctly. Regenerating results can replace saved exports.

Study | Model and notes
---|---
Electrical comparison | [Heater19](electrical/Heater19.mo), [study](electrical/study.md), [offline calculator](electrical/heater.html)
Fixed resistance | [NACIE19](resistance/NACIE19.mo), [notes](resistance/NACIE19_notes.md)
Prescribed temperature | [NACIEthermal](thermal/NACIEthermal.mo), [notes](thermal/thermal_notes.md)
Coupled response | [Coupled19](coupled/Coupled19.mo), [notes](coupled/coupled_notes.md)
Pin field | [PinField](field/PinField.mo), [notes](field/PinField_readme.md), [pin maps](field/PinMaps.html)
Loop and channels | [FullLoop19](loop/FullLoop19.mo), [ChannelLoop54](loop/ChannelLoop54.mo)

The [Python generator](../nacie_python/write_modelica54.py) reads FullLoop19 and writes ChannelLoop54 in the loop folder. The [presentation workbench](../dashboard/workbench.html) has its own [Phase 1 assumptions](../documentation/PHASED_DASHBOARD.md).
