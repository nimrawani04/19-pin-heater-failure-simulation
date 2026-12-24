# NACIE-UP 6.55 mm heater pin: sourced data

Compiled 24 December 2026. Each value is marked **Published**, **Calculated** (from published values) or **Similar** (from a comparable heater, not this pin). The 54-channel model uses these values.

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
| Boron nitride | Packed density after swaging | 89 to 95% of solid, 2.00 to 2.14 g/cm³ | **Similar** heaters | [6], [7] |

Boron nitride specific heat from NIST, valid 298 to 1100 K, with t = T/1000 and molar mass 24.818 g/mol:

    Cp [J/(mol K)] = -1.626426 + 101.9817 t - 81.52482 t² + 25.65093 t³ - 0.223052/t²

This gives 794 J/(kg K) at 25 °C, 1063 at 127 °C, 1416 at 327 °C and 1635 at 527 °C.

The packed density comes from US 4,106,186. Its test heater was a 0.260 inch (6.6 mm) steel tube with an Inconel element, close to this pin. Swaging raised the density to 89% and then 94%. US 4,326,122 gives about 95% as the target for swaged heaters. ENEA reports that the boron nitride in its later 10 mm pins was swaged [3, p. 36].

## Heat capacity of one pin, 600 mm heated length

Calculated as the sum of volume × density × specific heat.

| Temperature | Metals (J/K) | Total with boron nitride at 2.00 to 2.15 g/cm³ (J/K) |
|---|---:|---:|
| 25 °C | 42.1 | 56.5 to 57.5 |
| 327 °C | 44.0 | **69.6 to 71.5** |
| 527 °C | 44.7 | 74.3 to 76.6 |

**Suggested value: 70 J/K, tested at 65 and 75.** At 80% packing it would be about 67 J/K at 327 °C. channels.py uses 70. loop.py still uses 80 and Sim 67. The spacer wire adds about 6 J/K and is not included.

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

- Packed density of the boron nitride in these exact pins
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
