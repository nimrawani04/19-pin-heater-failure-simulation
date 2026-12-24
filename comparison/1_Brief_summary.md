# Brief summary: Sim and the heater project

Both projects model the same facility, NACIE-UP: 19 electrically heated pins cooled by lead-bismuth. Both rely on the same 2019 paper by Marinari et al. "Heater project" means the work in this folder, done in the session "Model validation for simulations".

- **Sim** is an interactive teaching and planning tool. It shows what happens to total heat and average pin temperature when pins fail. It is backed by a careful research plan.
- **The heater project** is a predictive simulation. It calculates local temperatures, loop flow and control behaviour during pin failures and gas shutdown.

| Question | Verdict |
|---|---|
| More rigorous | **Split.** The heater project has the stronger model validation. Sim has the stronger process: sources, tests and separation of measured from assumed values |
| Better results | **Heater project.** Average wall temperature error is 4 °C against 37 °C for all pins heated, and 15 °C against 47 °C for seven pins heated |
| Better documentation | **Sim, clearly** |

Sim says openly that it cannot predict local temperatures, so its errors are a known limit. They are not a defect in its stated purpose. For total heat with all pins on, the two are equally good. With seven pins on, both overestimate the final coolant temperature rise by 6 to 8%.

**Recommendation:** keep one project. Use the heater project as the calculation engine and Sim as the front end, documentation standard and test plan. Before adding more control work, test the engine on ADP07, a nine-pin case that neither project has used for fitting. Also find out whether the real pins can be controlled individually, because the two projects assume different things.
