# Sources for NACIE-UP parameters

Search date: 24 December 2026, with a boron nitride search on 25 December. The values were later used in nacie_python/channels.py. Values are in [PARAMETERS.csv](PARAMETERS.csv). The constants both projects use now are in [CONSTANTS.csv](CONSTANTS.csv). Heater pin data are collected in [PIN_DATA.md](PIN_DATA.md). Draft requests are in [DATA_REQUESTS.md](DATA_REQUESTS.md).

"PDF p" means the page of the PDF file, not the printed number. "Similar pin" marks data from the later 10 mm NACIE-UP pins, not the 6.55 mm pins.

## Opened and read

Files are in research/sources, except those with a link or marked as read online. Long reports were read in the relevant sections, not cover to cover.

| Source | Used for |
|---|---|
| ENEA RdS/2012/059, power supply, with Thermocoax EC2732D017 | Resistance curve and spread, supply layout, fuses, ramp limit |
| ENEA ADPFISS-LP2-153, 2017 tests | ADP06, ADP07, ADP10 results, protocol, transient plots |
| ENEA ADPFISS-LP2-108, 2014 tests | Geometry, thermocouples, 550 °C limit, automatic trip |
| ENEA RdS/2012/201, heat exchanger | Exchanger layout and design limits |
| ENEA RdS/PAR2014/218, pre-test CFD | Wrapper, pressure drop correlation |
| ANSELMUS D2.1 (Zenodo 23608424) | Layers and materials of the similar 10 mm pin |
| IAEA FR26-509, -521, -530 | Benchmark definition, heat split, code errors |
| IAEA FR22 paper 9477 and Ciurluini | Hydraulic diameters, Nusselt advice, failed sensor |
| Ren and Wu, FR26-552 | Powder conductivity, unclear 3.55 mm figure |
| NURETH-16 13292 | Wire direction, sensor accuracy |
| IAEA facility profile LFR-46 | LBE inventory |
| arXiv 2612.24924 and 2612.31400 | Powder conductivity, loop model |
| INL Virtual Test Bed input files (GitHub) | Pipe lengths, gas-lift head and decay |
| MOOSE source, SCMMixingChenTodreas.C | Cheng-Todreas mixing formula |
| [MOOSE source, SCMFrictionChenTodreas.C](https://github.com/idaholab/moose/blob/next/modules/subchannel/src/scmclosures/SCMFrictionChenTodreas.C) | Friction formulas used to calculate the interior, edge and corner flow split |
| [Heinzel et al. 2014](https://www.osti.gov/etdeweb/biblio/22337042), abstract only | 316L corrosion in LBE at 400 to 500 °C |
| [ORNL/NUREG/TM-205](https://www.osti.gov/biblio/7098315), abstract only | THTF tests run with inactive heater rods (similar facility) |
| [US patent 4326122](https://patents.google.com/patent/US4326122A/en) | Insulation faults in similar heaters |
| ANL Cardinal documentation | LBE property equations |
| Del Moro et al. 2024 (PDF supplied by the user) | Layer sizes of the 6.55 mm pin, model heat loss settings |
| NIST Chemistry WebBook | Boron nitride specific heat |
| US patents 4,106,186 and 4,326,122 | Packed boron nitride density in similar heaters |
| [KfK 3416 B, 1982](https://publikationen.bibliothek.kit.edu/270017802/3812473) | Boron nitride density and conductivity assumed for similar heater rods |
| [NUREG/CR-6976, RBHT facility](https://www.nrc.gov/docs/ML1022/ML102290227.pdf), Appendix H (read online) | Measured boron nitride density, specific heat and conductivity |
| [Morgan and McCulloch 1977, Oak Ridge](https://www.osti.gov/servlets/purl/5271842) | Density of pressed boron nitride, how it is packed into pins |
| Thermocoax guides E013 and E046 (read online) | Inconel and copper properties, product description |
| Marinari et al. 2019 | Already in Sim's sources |

Downloaded but not read: ENEA RdS/2012/058 (its text could not be extracted). NURETH-16 13290 was only searched by keyword.

## Not reached

| Source | Reason |
|---|---|
| ENEA NA-I-R-542, any revision | Cited only. No public copy found |
| Thermocoax fuel pin drawing | Not found |
| OECD/NEA LBE handbook 2015 | NEA server did not respond, and the IAEA copy gave error 404 |
| University of Pisa and Sapienza repositories, Politecnico di Torino, INL web page | Bot check. Not bypassed |
| ENEA IRIS, including LP2-109, -122, -138 and NNFISS-LP3-026 | Refused (403) |
| Springer benchmark paper (Batta and Class) | Site returned error 503 on every attempt |
| ScienceDirect papers | Paywalled. Not opened |
| Zenodo 24307869, 2026 test data | Access restricted. Not requested |

## Searches that found nothing useful

- Zenodo, GitHub and general search for ADP06, ADP07 or ADP10 raw data
- English and Italian search for heater pin failures or replacement
- YouTube search for NACIE-UP
- Theses in Italian: several exist, but the full texts are behind the blocked repositories
- SESAME and MYRTE reports with pin internals
- Boron nitride density in the 6.55 mm pins, or any published by Thermocoax
- OSTI and NURETH beyond the papers listed were only covered through general search

## Conflicts

| Item | Values | Suggested handling |
|---|---|---|
| Lowest pin resistance at 20 °C | 0.489 (ENEA text), 0.498 (Thermocoax) | Use Thermocoax |
| Heat outside the active length | 3% (Thermocoax), about 10% (2017 tests) | Use the 2017 tests |
| ADP07 heat | Active plus preheat is 39.9 kW against 38 kW supplied | Use benchmark inputs and state the uncertainty |
| Pin heating element | Copper wire (FR26-521), Inconel 600 tube (Del Moro et al. 2024) | Use the Inconel tube |
| Pin resistance at 20 °C | 0.64 Ω from nominal tube size, 0.498-0.573 Ω measured | Use the measured values |
| Sheath steel, similar pin | 316L, 304L, 1.4571 | Ask Thermocoax |
| Boron nitride density | 2.1 assumed (KfK), 2.00-2.14 swaged (patents), 1.91-1.92 not swaged (Oak Ridge, RBHT) | Use 2.1 g/cm³, test 1.9 to 2.15 |
| Boron nitride conductivity | ANSELMUS: 10.6 in text, about 21 from the table, at 500 °C. KfK: 20 assumed. RBHT: 66.6 measured on a solid sample at 500 °C | Not used in the models. Do not use the ANSELMUS table |
| LBE inventory | 1600, 2000, 2200 kg | Use pipe dimensions |
| Thermocouple accuracy | 0.1 K and 1.5 K | Use 1.5 K |
| Flowmeter accuracy | 5%, 5-7%, 11% | Test a range |
| Exchanger powder conductivity | Two different formulas | Check Rozzia et al. 2015 |
| Wire direction | Anticlockwise and clockwise | Clockwise on the ENEA sensor map, from ADP06 and ADP10 data (wire_direction.py). ENEA could confirm it |
| Loss coefficient, exchanger length, LBE density slope | See PARAMETERS.csv | Minor |

## Checks made here

- **Resistance curve.** Digitised from the Thermocoax scan. It agrees with ours within 0.002 ohm.
- **Hydraulic diameter.** The bare lattice gives 5.328 mm and the lattice with wire gives 3.836 mm. Ours left out the wire.
- **Mixing after gas shutdown.** The existing model was run unchanged to its natural-circulation steady state and compared with pin 3 in ADP10 (5000 s) and ADP06 (9000 s).

| Mixing | ADP10 RMS °C | ADP06 RMS °C | ADP06 with measured heat split |
|---|---:|---:|---:|
| 0.20 (now) | 3.6 | 35.1 | 26.8 |
| 0.30 | 3.0 | 14.9 | 8.8 |
| 0.35 | 3.4 | 9.0 | 6.6 |
| 0.40 | 3.9 | 6.5 | 9.4 |

These used the earlier 5.33 mm hydraulic diameter. The model was updated on 24 December 2026: one flow-driven part from Cheng-Todreas plus 13 W/(m K) of conduction now fits both states. See nacie_python/README.md.

- **ADP07 kept blind.** The predictions were locked in ADP07_prediction.md before the temperature plots (LP2-153, PDF p34-37) were opened and scored on 24 December 2026. The report's text and its table of overall flow, heat and temperature rise were read, so the test is blind for local temperatures only, apart from a few general remarks in the text.
