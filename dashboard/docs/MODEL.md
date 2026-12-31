# Thermal model and evidence

The original [dashboard](../index.html) runs [thermal.js](../src/cooling/thermal.js). The objective for this first demonstration is to redistribute a fixed **electrical input** when pins are disabled. Whether the research objective should instead be coolant pickup, bulk rise or specific wall temperatures remains open. [Test 1](Test%201.html) retains the earlier independent electrical demo and steady-state sweep.

## Experimental reference

Marinari et al. (2019) studied a wire-spaced bundle of 19 electrical heaters cooled by lead–bismuth eutectic (LBE). The nominal bundle input was 30 kW in both tests. ADP00 powered all pins equally. ADP06 powered only pins 1–7. Figure 3 gives the pin IDs below, viewed in the orientation of the published cross-section.

```text
      11  12  13
    10   3   4  14
   9   2   1   5  15
     8   7   6  16
      19  18  17
```

The authors estimated bulk inlet and outlet temperatures by extrapolating weighted subchannel measurements near the ends of the heated section. They calculated the effective power delivered there from an energy balance. The table reproduces the reported steady values from Tables 2 and 3. Only the ADP00 rows determine the model parameters.

| Case | Circulation | LBE flow (kg/s) | Effective heat (kW) | ΔT (K) |
|---|---|---:|---:|---:|
| ADP00 | Gas-assisted | 2.56 | 27.1 | 72.0 |
| ADP00 | Natural | 1.31 | 27.0 | 140.6 |
| ADP06 | Gas-assisted | 2.66 | 26.8 | 68.4 |
| ADP06 | Natural | 1.33 | 25.4 | 130.1 |

## Calculation

Use SI units with absolute temperature readings displayed in °C and differences in K. Inputs stay fixed after the outage. The [specification](../research/FIRST_SHOWABLE_MODEL.md) and Settings CSV give the source of each value.

- **Electrical input.** With N survivors, each receives 30,000/N W and an off pin receives zero. With no survivors, the input is zero. The indicative 1 MW/m² times heated area gives about 12.35 kW per pin. One or two powered pins trigger a warning. The solver applies the full hypothetical power without clipping.
- **Active heat.** The model assigns 90% of each input to the heated length, a rounded ADP00 approximation applied to every case. The remaining 10% is outside this balance. Table 2 estimates upstream pickup of 2,236 and 2,339 W. Assigning the entire gap to ambient heat loss would be unjustified.
- **Thermal storage.** Each wall represents the average of a 600 mm active pin. The assumed capacity C = 67 J/K comes from rough 55% alloy, 35% boron nitride and 10% copper volume fractions. Unverified layer thicknesses and missing temperature histories limit the interpretation of time constants.
- **Coolant.** The prescribed inlet of 231.3 °C comes from the assisted ADP00 reconstruction in Fig. 16. Reusing it at all other flows is a comparison assumption. Use constant cₚ = 147 J/(kg K), rounded from the two ADP00 balances. Use A = π × 0.00655 × 0.600 m². With k = 11.5 W/(m K) and hydraulic diameter 3.84 mm, section B Nu = 4.4 and 5.0 in Tables 5 and 4 imply rounded h = 13,200 and 15,000 W/(m² K). Interpolate linearly between 1.31 and 2.56 kg/s and hold the closer endpoint outside this interval.
- **Initial condition.** In flowing cases, initialize every wall at all-on equilibrium. For an out-of-range flow use the closest reference equilibrium and apply the requested flow at t = 0. Zero flow selects dry heating from 25 °C. Stationary liquid, radiation, air cooling, support losses and material changes are excluded.

For a flowing run, G = 19hA, M = ṁcₚ and K = M[1 − exp(−G/M)]. The initial common wall temperature is Tin + 27,000/K evaluated at the initialization flow. At every integration stage use the following equations, where T̄ is the mean wall temperature. Equal hA makes this the arithmetic mean over **all 19** walls.

```text
Q = K (T̄ − Tin)
Tout = Tin + Q/M
Tcoolant,mean = T̄ − Q/G
qᵢ = hA (Tᵢ − Tcoolant,mean)
C dTᵢ/dt = 0.9 Pᵢ − qᵢ
```

Positive qᵢ heats the coolant. Negative qᵢ heats the pin. Equal initial temperatures, h and electrical powers give identical histories by symmetry. The solver advances the powered and unpowered groups with their multiplicities and maps each ID back to its group. Instantaneous coolant response omits transport delay, flow feedback and full-loop heat rejection. Dry runs set qᵢ = 0 and use Tᵢ = 25 + 0.9 Pᵢ t/C directly.

Wet runs use fourth-order Runge–Kutta with steps up to 0.01 s. The final interval is subdivided to end at the requested time. Integrate qᵢ independently with the same stage weights and compute each stored change as C(Tᵢ − Tinitial). All energy counters start at zero. The residual is 0.9 Eelectrical − Ecoolant − ΣΔEstored. A negative stored change is expected during cooldown.

## Interpretation and checks

| Case at measured flow | Calculated pickup (kW) | Calculated rise (K) | Pickup difference (kW) | Rise difference (K) |
|---|---:|---:|---:|---:|
| ADP00 assisted | 27.0 | 71.747 | −0.1 | −0.253 |
| ADP00 natural | 27.0 | 140.209 | 0.0 | −0.391 |
| ADP06 assisted | 27.0 | 69.050 | +0.2 | +0.650 |
| ADP06 natural | 27.0 | 138.100 | +1.6 | +8.000 |

Differences are simulated minus reported at 120 s for comparison with steady data. ADP06 uses pins 1–7 and its own measured rates. The assisted case starts from 2.56 kg/s equilibrium. Holding 90% active heat forces 27 kW at steady state whenever any pin remains powered. The ADP06 natural discrepancy shows the limitation. At unchanged reference flow, redistribution keeps the mean wall and outlet constant from the start even as individual pin histories diverge. Two outage patterns with the same count are indistinguishable in bulk. This model cannot rank spatial compensation, predict hot spots or resolve the A/B/C temperature profiles.

See [test results and implementation decisions](../research/SHOWABLE_LOG.md). The measured gas command took about one second. The coolant response took longer. These fixed-flow runs do not reconstruct a gas shutoff transient.

## Geometry and instrumentation

The origin for height is the start of heating. In the top view, x points right and y down, matching the orientation of the pin numbers in Figure 2. [Geometry data](../src/viewer/geometry.js) uses millimetres. Orthographic projection is the dimensional reference. Perspective uses a depth-dependent pinhole scale for the rod ends, wire paths, wrapper, sensors and loop geometry. Fitting diameters, cap ellipses and wire stroke widths use illustrative approximations. The wheel adjusts the camera without changing dimensions. Exploded Detail multiplies the pin centre offsets by 1.78. Exploded Loop offsets whole components from their pipe connections. The alternate FPS uses the earlier 0.615 drawing units/mm axially and 61/8.4 units/mm transversely. The lead, stations and hardware use a shared axial conversion. All physical dimensions refer to the assembled model. Dimension labels and sensor inspection use assembled geometry.

### Detail

Adjacent pin centers are 8.40 mm apart. The bare clearance is 8.40 − 6.55 = 1.85 mm. A 1.75 mm wire aligned between adjacent centers leaves a nominal 0.10 mm. The 1.755 mm alternative would give 0.095 mm. For this particular drawing the 2019 paper and the instrumentation study agree on 1.75 mm. The hexagon measures 2 × 19.67 = 39.34 mm between opposite inner faces. The visible wall thickness and cap outlines are illustrative. [Facility description, Table 1](https://conferences.iaea.org/event/239/papers/19792/files/9477-NACIE_Transient_Paper27_rev02.pdf#page=6)

Each pin carries its own wire. The wire center follows a helix of radius 4.15 mm and advances 262 mm per turn. A 600 mm active region spans about 2.29 turns. Detail illustrates two full turns in a short frame so the wire is easy to see. The cutaway height is schematic. The wire lies on the right of each pin in the plan view at A, B and C. The chosen winding sense is a drawing assumption.

### Sensor register

| Group | IDs | Count | Position |
|---|---|---:|---|
| Coolant | 01–05, 06–10, 11–15 | 15 | S2, S5, S22, S26, S33 in that order on A, B and C |
| Wall | 16–28, 29–41, 42–54 | 39 | 13 per section, at 38, 300 and 562 mm |
| Axial wall line | 55–67 | 13 | Pin 3, 38 + j × 262/6 mm for j = 0 through 12 |

Each section contains two wall positions on pin 1, three on pin 5 and one each on pins 2, 4, 6, 7, 9, 16, 18 and 19. The dedicated pin 3 line crosses the sections at TC55, TC61 and TC67. Thus each cross-section contains 19 markers including its crossing point. The 10 intermediate axial sensors bring the total to 67. [Instrument layout, Fig. 3](https://arpi.unipi.it/bitstream/11568/827161/4/NED_HEAT%20TRANSFER%20ON%20HLM%20COOLED%20WIRE-SPACED%20FUEL%20PIN%20BUNDLE%20SIMULATOR%20IN%20THE%20NACIE-UP%20FACILITY.pdf#page=6) · [Benchmark, Fig. 4](https://link.springer.com/article/10.1007/s13369-024-09480-x)

Section 2 and Figures 2 and 16 in the local paper give the nominal positions and most IDs. We reconstruct TC09 at B in S26 and TC22, 35 and 48 at pin 5's third position from the repeating layout and 120° spacing. Figure 16 omits readings for these four locations. Wall azimuths, the radial seat, pin 3's angular origin and the two edge-channel coordinates are estimates. The nominal sensor center assumes a 0.35 mm probe seated at the bottom of a 0.38 mm groove. The paper does not specify how the remaining 0.03 mm is filled.

The 0.50 mm coolant probes follow a nearby spacer wire. A spot weld fixes the probe and a small supporting arc helps keep the junction centered in the passage. The wire on pin 1 supports the S5 probe. The drawing shows junction locations with enlarged outlines. Welds, arcs and individual cable routes are omitted. The bulk heat model produces no local probe temperatures. [Instrumentation details, pp. 5–6](https://conferences.iaea.org/event/239/papers/19792/files/9477-NACIE_Transient_Paper27_rev02.pdf#page=6)

### FPS and loop

The full pin assembly measures 2,000 mm including end connections. A facility model reports a 615 mm entrance, 600 mm heated section and 115 mm discharge. The drawing places the remaining 670 mm below the inlet as a schematic terminal region. Full FPS uses one scale for the three axes. Isometric projection foreshortens the length. Side view shows the true axial proportions and Top view shows the cross-section. Wire centreline radius is (6.55 + 1.75)/2 = 4.15 mm. The drawing continues the 262 mm lead over the 1,330 mm flow section as a visualization assumption. The same drawing can be viewed from above or below. The underside and connector profiles are illustrative. [FPS dimensions](https://link.springer.com/article/10.1007/s13369-024-09480-x) · [Entrance and discharge lengths, Fig. 2](https://arpi.unipi.it/bitstream/11568/1058523/1/Manuscript%20pre-print.pdf#page=4)

The loop uses approximately 7.7 m vertical and 2.4 m horizontal runs, a 62.68 mm bore and 5.5 m between the heated-section and exchanger centers. Earlier descriptions round the height to 8 m. Shell diameters, terminal fittings, bends, injection tube extent and probe offsets are schematic. The camera projects pipe and fitting axes and sorts components by depth. Branch offsets and fitting radii serve illustration only. Component-level sorting can give approximate occlusion near end-on views. See [Pin 3 geometry](../research/SINGLE_PIN.md#pin-geometry) for the true-scale spacer. TP101, TP102, TP104, TP105 and TP106 match Figure 1. TP103, TP107 and TP310 come from the supplemental instrumentation description. These loop probes are separate from the 67 bundle sensors. [Loop dimensions, p. 2](https://conferences.iaea.org/event/436/contributions/38354/attachments/22662/39349/FR26-509.pdf#page=2) · [Loop instrumentation, pp. 2–3](https://conferences.iaea.org/event/239/papers/19792/files/9477-NACIE_Transient_Paper27_rev02.pdf#page=2)

**Source** — R. Marinari et al., “Experimental tests and post-test analysis of non-uniformly heated 19-pins fuel bundle cooled by Heavy Liquid Metal,” *Nuclear Engineering and Design* 343 (2019), 166–177, [doi:10.1016/j.nucengdes.2018.12.024](https://doi.org/10.1016/j.nucengdes.2018.12.024). [Local paper, §§2–5 and 8](../research/sources/1-s2.0-S0029549318301705-main.pdf)
