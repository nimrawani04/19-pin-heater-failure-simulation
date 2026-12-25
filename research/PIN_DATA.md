# NACIE-UP 6.55 mm heater pin: sourced data

Compiled 24 December 2026, boron nitride data extended 25 December 2026. Each value is marked **Published**, **Calculated** (from published values) or **Similar** (from a comparable heater, not this pin). The 54-channel model uses these values.

## Construction

Published in Del Moro et al., *Nuclear Engineering and Design* 429 (2024) 113676, Table 3, p. 6 [1]. The table credits ENEA's Di Piazza et al. (2022). It was checked against the PDF.

| Layer, centre to outside | Inner diameter (mm) | Outer diameter (mm) |
|---|---:|---:|
| Copper conductor | – | 2.31 |
| Boron nitride | 2.31 | 3.35 |
| Inconel 600 heating tube | 3.35 | 3.53 |
| Boron nitride | 3.53 | 5.08 |
| AISI 316L cladding | 5.08 | 6.55 |

The heated length is 600 mm and the total length 2000 mm. The maker is Thermocoax. Its nuclear brochure lists fuel pin simulators as electrically isolated, up to 240 W/cm², with no composition given [2].

## Material properties

| Material | Property | Value | Type | Source |
|---|---|---|---|---|
| Steel | Density, kg/m³ | 8015.93 − 0.48 T (K) | Published for 1.4571 steel | [3] Table 16 |
| Steel | Specific heat, J/(kg K) | 464.34 + 0.0933 T (K) | Published for 1.4571 steel | [3] Table 16 |
| Copper | Density, specific heat | 8940; 385 at room temperature, 416.7 at 600 K | Published | [3] p. 36, [4] p. 7 |
| Inconel 600 | Specific heat, resistivity | 444 J/(kg K); 103 µΩ cm | Published, one value each | [4] p. 7 |
| Inconel 600 | Density | 8470 kg/m³ | **No source opened.** Affects the total by under 0.1 J/K per 3% | – |
| Boron nitride | Specific heat | See equation below | Published for solid material | [5] |
| Boron nitride | Solid density | about 2.25 g/cm³ | Calculated from 1.91 g/cm³ = 85% | [6] |
| Boron nitride | Packed density after swaging | **2.1 g/cm³** suggested, 1.9 to 2.15 possible | **Similar** heaters, see below | [6], [7], [10] |
| Boron nitride | Conductivity | 10.6 to 67 W/(m K) at 500 °C | **Conflict**, see below | [3], [10], [11] |

Boron nitride specific heat from NIST, valid 298 to 1100 K, with t = T/1000 and molar mass 24.818 g/mol:

    Cp [J/(mol K)] = -1.626426 + 101.9817 t - 81.52482 t² + 25.65093 t³ - 0.223052/t²

This gives 794 J/(kg K) at 25 °C, 1063 at 127 °C, 1416 at 327 °C and 1635 at 527 °C.

The RBHT heater project measured 1377 J/(kg K) at 300 °C and 1594 at 500 °C on its own sample [11, Table 2]. The equation gives 1378 and 1611, so the two agree within about 1%.

### Boron nitride density

No value was found for these exact pins. All values below come from similar heaters or their materials.

| Boron nitride | Density (g/cm³) | Type | Source |
|---|---:|---|---|
| Compacted powder in 10.71 mm heater rods | 2.1 | Assumed by the authors | [10] printed p. 3 |
| Swaged 6.6 mm steel pin with an Inconel element | 2.00, then 2.12 | Reported as 89% and 94% of solid, converted | [6] |
| Swaged heater rods | 2.14 | Target of 95% of solid, converted | [7] |
| Solid AX05 sample tested for the RBHT heater rods | 1.918 | Measured | [11] Table 1, p. H-7 |
| Pressed pieces for a fuel pin simulator, before swaging | 1.91 | Reported | [12] PDF p. 7 |

**Suggested value: 2.1 g/cm³.** ENEA's later 10 mm pins hold strongly compacted, swaged powder [3, pp. 35-36], so the swaged heaters are the closest match. The 1.91 and 1.918 values are for material that was not swaged into a pin, so they serve as a lower limit.

### Boron nitride conductivity

The models do not use this value. The sources disagree:

| Value at 500 °C, W/(m K) | Type | Source |
|---:|---|---|
| 10.6 | Suggested for the similar 10 mm pin | [3] p. 36 |
| about 21 | Table formula, identical to steel. Looks like a copying error | [3] Table 17 |
| 20 | Assumed by the authors, no temperature given | [10] printed p. 3 |
| 66.6 (128 at 23 °C) | Measured on the solid RBHT sample | [11] Table 4, p. H-9 |

Boron nitride conducts very differently along and across its crystal layers [12], so a solid sample does not stand for swaged powder.

## Heat capacity of one pin, 600 mm heated length

Calculated as the sum of volume × density × specific heat.

| Temperature | Metals (J/K) | Total at 1.91 g/cm³ | Total at 2.1 g/cm³ | Total at 2.15 g/cm³ |
|---|---:|---:|---:|---:|
| 25 °C | 42.1 | 55.8 | 57.2 | 57.6 |
| 327 °C | 44.0 | 68.5 | **70.9** | 71.6 |
| 527 °C | 44.7 | 73.0 | 75.8 | 76.6 |

**Suggested value: 70 J/K, tested at 65 and 75.** The suggested density gives 70.9 J/K at 327 °C, and the whole density range stays within about 2% of 70. At 80% packing it would be about 67 J/K at 327 °C. channels.py uses 70. loop.py still uses 80 and Sim 67. The spacer wire adds about 6 J/K and is not included.

## Electrical data

Published by Thermocoax in EC2732D017, inside ENEA RdS/2012/059 [8].

| Item | Value | PDF page |
|---|---|---|
| Average resistance, 20 to 550 °C | 0.537 to 0.635 Ω, digitised curve | 15 |
| Range over 19 pins at 20 °C | 0.498 to 0.573 Ω | 15 |
| Power spread at one shared voltage | +7.63% to −6.46% | 16 |
| Recommended fastest power increase | 10% per minute | 17 |

**Mismatch:** the nominal tube size gives about 0.64 Ω at 20 °C, above the measured range. The wall is only 0.09 mm thick. A wall of about 0.107 mm would give the measured average. Use the measured resistance.

## Other values from Del Moro et al.

| Item | Value | Page |
|---|---|---|
| Heat released before the heated length | about 8 to 10% of total power | 3 |
| Thermocouple accuracy | ±1.5 °C | 3 |
| Outside heat transfer and room temperature | 8 W/(m² K), 10 °C (their model settings) | 7 |

## Still unknown

- Packed density of the boron nitride in these exact pins. Estimated at 2.1 g/cm³ from similar heaters
- Raw data from the 67 thermocouples. Del Moro et al. state that the data are confidential. Two 2026 papers say their authors do not have permission to share data
- ENEA report NA-I-R-542. No public copy was found. The IAEA project page lists India as a participant and is closed to new proposals [9]
- Power supply response time, pin failure history and resistance drift

## Sources

1. [Del Moro et al. 2024](https://doi.org/10.1016/j.nucengdes.2024.113676). PDF in research/sources
2. [Thermocoax nuclear brochure E046](https://www.thermocoax.com/content/uploads/2026/12/E046-12-Nuclear-BD.pdf), p. 6
3. [ANSELMUS D2.1](https://zenodo.org/records/23608424), pp. 31 and 35-36. PDF in research/sources
4. [Thermocoax heating element guide E013](https://www.thermocoax.com/content/uploads/2026/12/E013-16-THERMOCOAX-HE-BD.pdf), p. 7. Read online
5. [NIST Chemistry WebBook, boron nitride](https://webbook.nist.gov/cgi/cbook.cgi?ID=C10043115&Mask=2), from Chase 1998
6. [US 4,106,186](https://patents.google.com/patent/US4106186A/en), assigned to the US Department of Energy
7. [US 4,326,122](https://patents.google.com/patent/US4326122A/en), assigned to the US Department of Energy
8. [ENEA RdS/2012/059](https://www.ricercasistemaelettrico.enea.it/archivio-documenti/send/373-report-2011-progetto-1-3-1-linea-progettuale-3/1954-sistema-di-alimentazione-e-controllo-potenza-impianto-nacie.html). PDF in research/sources
9. [IAEA project I31038](https://www.iaea.org/projects/crp/i31038)
10. [KfK 3416 B, 1982](https://publikationen.bibliothek.kit.edu/270017802/3812473), printed p. 3 (PDF p. 8)
11. [NUREG/CR-6976, RBHT facility](https://www.nrc.gov/docs/ML1022/ML102290227.pdf), Appendix H, pp. H-7 and H-9 (PDF pp. 181 and 183). Read online
12. [Morgan and McCulloch 1977, Oak Ridge](https://www.osti.gov/servlets/purl/5271842), PDF pp. 4 and 7
