# One bundle, four questions

Presentation and implementation plan for the 19-pin dashboard. These are proposed modes. The current live 54-channel simulator is the starting point for Phase 4.

## Scope of the compensation PDF

[19_heater_power_compensation.pdf](19_heater_power_compensation.pdf) is exclusively a Phase 1 electrical teaching example. Its 2 kW at 240 V AC rating, constant 28.8 ohm equivalent resistance, uniform duty and illustrative two-second delay do not specify the NACIE-UP pins or their controller. Full-length, homogeneous stainless steel with uniformly distributed heating is an additional presentation assumption. The PDF does not establish that material or derive resistance from a solid steel rod. Material and length do not affect this fixed-resistance power calculation.

## Presentation sequence

Keep the same numbered bundle, select pin 1 and use a 30 kW electrical target throughout. Each phase adds one question. Show the model name and assumptions beside the phase selector.

### 1. Electrical power — Can we recover the missing kilowatts?

Show 19 identical rods, shaded by average power in kW. Show working count, actual versus requested power, power per working rod and available headroom. A failed rod remains visible at zero power. No coolant, temperatures or thermal limits.

- Manual mode adjusts common RMS on-voltage and duty. Compensation mode solves for duty at fixed voltage or voltage at full duty. Lock the solved field. Use P = N D V²/R in watts with D between 0 and 1. Use unrounded values internally.
- Show the power trace with a target line, failure marker and correction marker. Allow instant correction or an assumed delay. At 240 V, start at 78.95% duty, fail pin 1, show 28.42 kW, then apply 83.33% to recover 30 kW. Each survivor moves from 1.579 to 1.667 kW. Two seconds at the deficit misses 3.16 kJ. Recovery stops further loss.
- Show the linear duty and quadratic voltage curves as a secondary view. At full duty the corresponding voltages are about 213.25 and 219.09 V.
- Test the boundary. At 240 V, 15 working rods just meet demand. At 230 V, 16 can only give 29.39 kW. Clamp at the available output and display the shortfall. With none working, show zero and disable compensation. Distinguish average from simultaneous on-state power.

### 2. Thermal storage — How quickly do the rods warm up?

Keep the idealized full-length rods. Give each one a single average temperature. Add starting temperature, duration and a documented mass and specific heat or a directly specified heat capacity C. Until C is supported, show energy in kJ instead of numerical temperatures. Do not borrow the existing composite pin capacity.

Integrate C dT/dt = P for each rod with no heat removal. Show temperature versus time and the spread across all 19 rods. A failed rod holds its last temperature. The remaining slopes increase by 5.56% after one failure is compensated. Check that total stored energy equals integrated electrical input. There is no steady temperature in this mode.

### 3. Fixed-flow cooling — Where does the heat go?

Explicitly switch to the NACIE-UP reference pin and supply assumptions. Show a cross-section and distinguish 600 mm heated from 2000 mm total length. Use effective pin properties, not a claim of resolving individual material layers. Start from the average-pin model in [dashboard/MODEL.md](../dashboard/docs/MODEL.md) and [thermal.js](../dashboard/src/cooling/thermal.js).

Prescribe positive LBE flow and inlet temperature. Compare unchanged input per survivor with ideal redistribution. Label the latter as a demand calculation and flag infeasible cases. Plot average wall temperatures, coolant rise and coolant pickup separately from electrical input. Under the 90% assumption, 30 kW supplies 27 kW to the active region. During a transient some energy stays in the walls. Check the energy balance and reproduce the all-on reference case. A failed hot rod can now cool. Equal-count failures can still look identical because this model lacks local channel geometry.

### 4. Coupled loop — Which location gets hottest?

Reuse [test.html](../dashboard/test.html) and [engine.js](../dashboard/src/coupled/engine.js). Keep 19 pins, 12 axial cells per pin, 54 coolant channels, mixing, temperature-dependent resistance, common voltage, wrapper and loop dynamics. Reveal slices, channels, sensors, loop, gas shutdown, response rate, temperature control, Studies and Accuracy.

Replay the same fault with gas assistance retained first. Compare centre and outer failures at equal count, then introduce gas shutdown separately. Report peak wall temperature, pin, height, time and delivered power. Keep saved predictive-control studies distinct from live controls. Compare against [current studies](../nacie_python/control54_results/README.md) and [assumptions](../research/ASSUMPTIONS.md). Experimental comparisons do not validate every simulated failure or establish equipment limits.

## Dashboard and build order

1. Add a four-position selector above the existing workspace. Keep phase separate from camera zoom. Keep the assembly, settings, plot, playback and Method locations stable. Show only valid controls, legends, units and tables. Include phase and assumptions in exports.
2. Share failed pin IDs and scenario intent. Preserve event timing only when compatible. Store model-specific settings separately. On a switch, stop playback, clear stale results, show changed assumptions and recompute from that model's starting state. Never carry 240 V, duty or temperatures into the research solver. The live model has its own 30 kW target.
3. Implement Phase 1 separately and preserve Phase 4 as a regression reference. Replace the unconditional 30/N preview in panel.js with actual phase output. Add Phase 2 from the same electrical trace, then adapt Phase 3. Check pin numbering, labels, reset and exports after switching both ways.
4. For today's presentation, use the PDF for the first demonstration and the existing live dashboard for the last. Explain the two middle steps as proposed models. Close with the distinction between restoring power and controlling local temperatures.
