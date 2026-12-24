# ADP07 blind prediction

## Result, scored 24 December 2026: both models pass

Mean error, °C | Gas on | Gas off | Hottest sensor at the peak
---|---|---|---
Limit | 15 | 23 | 30
19 cells | **10.4** | **15.1** | +9 (551 against 542)
54 channels | **9.9** | **14.2** | −2 (540 against 542)
Best of 11 published codes | 12.6 | 17.8 | –
19 cells, no edge flow | 12.3 | 19.3 | +36, fails
19 cells, edge flow reversed | 16.6 | 26.1 | −6, fails

51 sensors, read from ENEA LP2-153 Figs. 42–45 to about 1 °C (nacie_python/reference/adp07_measured.csv). Run nacie_python/score_adp07.py to repeat it. The published codes were scored on all sensors, including S5, which ENEA does not plot, so that row is only a guide.

* **The wires do turn clockwise on the sensor map.** The reversed cases fail and miss single sensors by over 100 °C.
* **Heat spreads too easily in the models.** With gas off, S2 on the hot side is 12–13 °C too cold on average and S22 on the cold side 23–26 °C too hot. The largest single error is 56 °C, on the cold side.
* **The hottest place is only roughly right.** The models put it on the surface of pin 9 or pin 1. It was the coolant in S2, close to pins 2 and 7.
* **Flow shifting to hot channels would not fix this.** It would cool the hot side, which is already too cold.

No constant was changed after the plots were opened. Everything below was written before.

Locked 24 December 2026, 14:45 UTC, before the measured ADP07 plots were opened.

ADP07 heats nine pins on one side of the bundle (1, 2, 6–9, 17–19) at 38 kW. Gas lift stops at time zero. It tests what ADP06 and ADP10 cannot: how heat crosses the bundle from a hot side to a cold side.

## Prediction

Values as ENEA would plot them, in °C, with one standard deviation. All 67 sensors are in [ADP07_prediction.csv](ADP07_prediction.csv).

Coolant at plane C (562 mm) | Gas on | Peak after shutdown | Gas off
---|---|---|---
S2, centre of the hot side | 371 ± 14 | 518 ± 30 | 450 ± 24
S26, edge between pins 18 and 19 | 337 ± 17 | 483 ± 33 | 412 ± 27
S33, corner at pin 9 | 363 ± 14 | 531 ± 27 | 454 ± 21
S5, next to the hot side | 308 ± 11 | 404 ± 21 | 350 ± 16
S22, cold side | 300 ± 11 | 390 ± 21 | 338 ± 16
**Hottest sensor** | **392 (TC42)** | **551 (TC51)** | **476 (TC51)**

Lowest flow 1.26 kg/s about 58 s after shutdown. Peaks at plane C about 70 s after shutdown.

The spread combines the ADP06 error for the same state (11, 19 and 15 °C) with changes of the fitted and published constants. It does not cover a wrong edge-flow direction.

## Two alternatives, locked in the same file

Gas off, plane C | S2 | S26 | S33 | S22
---|---|---|---|---
**Main: edge flow clockwise** | 450 | 412 | 454 | 338
No edge flow | 454 | 477 | 438 | 363
Edge flow anticlockwise | 435 | 440 | 343 | 405

S33 and S22 will show which one is right. The file also holds a steady prediction from a second model that resolves the wire position (wire_direction.py). It fits ADP06 slightly better (9 and 13 °C instead of 11 and 15 °C). If the main model fails and this one passes, the wires are the missing part.

## Inputs

Input | Gas on | Gas off | Source
---|---|---|---
LBE flow, kg/s | 3.07 | 1.60 | IAEA FR26-521, Table 2
Inlet before preheating, °C | 237.16 | 217.90 | same
Heat in the active length, W | 33,935 | 33,935 | same
Preheating, W | 2,873 | 2,873 | same
Flowmeter heating, W | 2,026 | 1,707 | extrapolated from ADP00

Drag, gas lift and exchanger conductance are set so that the loop gives these flows and inlets, exactly as for ADP06 and ADP10. No bundle constant was changed for ADP07.

Bundle constant | Value | Basis
---|---|---
Conduction between neighbouring cells | 13 W/(m K) | fitted to ADP06 and ADP10
Gas-lift decay | 55 s | fitted to their peak times
Flow-driven mixing | 0.0655 per 0.2 m | Cheng-Todreas, not fitted
Edge flow speed | 0.135 of axial speed | Cheng-Todreas, not fitted. ADP06 and ADP10 cannot check it

## Why clockwise

The direction matters more than any other choice here. It is given on the ENEA sensor map, with increasing height.

Evidence | Points to
---|---
ADP06 and ADP10 sensors, wire_direction.py. Misfit 677 against 737, better in 8 of 9 data selections and equal in one | clockwise
Same fit: pin 3 alone and all other sensors give the same wire angle for clockwise (216° and 207°), but not for anticlockwise (85° and 183°) | clockwise
RELAP5 paper, FR22 Ciurluini, Fig. 2b | anticlockwise
NURETH-16 13292: "wrapped anticlockwise, if viewed from the top" | unclear, up or down is not stated
FR26-521 Fig. 1: "wire rotates clockwise" | unclear, same reason

The data also place the wires on the left of the pins at the sensor planes. ENEA draws them on the right. One mirrored drawing would explain both conflicts. I trusted the data because ADP07 uses the same sensor map as ADP06.

## What was already known about ADP07

The test is blind to the measured curves, not to everything. During the source search I had read these in the text and tables of the ENEA report, and none was used to set a value:

* Overall results: rise 79.4 and 146.6 K, active heat 35.7 and 34.2 kW, preheating 4.2 and 4.6 kW, bundle outlet about 320 to 384 °C, exchanger outlet 233 to 211 °C.
* Remarks: S2 at plane B is about 100 °C hotter than S22 at plane C. S26 and S33 are slightly below S2. S22 is mostly colder, with pin 6 its hottest wall. TC29 is colder than TC31, TC37 and TC6. TC11 is hotter than TC42, TC44 and TC50. More than 200 °C across a section after shutdown.
* Published code errors for ADP07 (FR26-521 Table 6).

The remark on S26 and S33 also fits clockwise better than anticlockwise. The direction was chosen from ADP06 and ADP10, but I knew the remark at the time, so agreement at S33 is weaker evidence than agreement elsewhere. The measured heat is about 5 % (gas on) and 1 % (gas off) above the benchmark input used here, so the model may read low with gas on.

Not opened: ENEA LP2-153 PDF pages 34–37 (Figs. 40–45), FR26-521 pages 7–9 figures, FR26-530 pages 5–8 figures.

## Pass limits, agreed 24 December 2026, 17:41 UTC, before the plots were opened

1. Mean absolute error over all readable sensors at most 15 °C with gas on and 23 °C with gas off. That is the median of the 11 published subchannel codes (15.4 and 22.9 °C).
2. Hottest sensor at the peak within 30 °C.

The model passes only if it meets both. If it fails, improve the mixing model before any more control work.

## Second model, locked 24 December 2026, 15:37 UTC

The 54-channel model (nacie_python/channels.py) was built after the first prediction, using ADP10 and ADP06 only. Its own prediction is in ADP07_prediction_channels.csv. The first prediction above is unchanged.

Plane C, gas off, °C | S2 | S26 | S33 | S5 | S22 | Hottest sensor at the peak
---|---|---|---|---|---|---
54 channels | 450 | 414 | 433 | 343 | 344 | 540 (TC42)
19 cells, first prediction | 450 | 412 | 454 | 350 | 338 | 551 (TC51)
54 channels, anticlockwise wires | 444 | 428 | 325 | 357 | 392 | 532 (TC42)

Expected error, from ADP06: 11 °C gas on, 18 °C at the peak, 13 °C gas off. The same pass limits apply.

**Seen in between:** a side chat looked at a computed (CFD) flow map for ADP07 in FR26-521 Fig. 6, cropped to hide the temperatures. It shows flow shifting to the heated side. Neither model includes that effect, and it was not used here.

    b7e7c9eaf72c7955d026ce870fc091f0e2b8251735ade3c36fcf4a309574ca6d  research/ADP07_prediction_channels.csv
    57a2d89a9424ad3d190574bf73d5269205c920a18dc7aa8b89a1f750c695ded6  nacie_python/channels.py
    9c3a23644a67f7d6de2a7b8baea9a022d1b9ad1db778060611c638338222186d  nacie_python/predict_adp07_channels.py

## Checksums (SHA-256)

    a42558a1cac1f8a7a354fc40892d9a6a56cf4d9abe5686b60548186e66ef0c2c  research/ADP07_prediction.csv
    c765490449bb67b4924ae3d0adaf74a8a8b882d5806bc98ca219302f032dd076  nacie_python/loop.py
    19fb9cd384fb5778f9746fa33fdb55944cb7b8fc5526fa4386ff33171c894f32  nacie_python/nacie.py
    44c2523a9bf7963c2be1b48194d356e60ef11b4dd1520cdea59a04c26056e749  nacie_python/compare_tc.py
    8d0e2579b07ef25bfb808b88281b6c50d3f2f5f6a8d85ffff7818f334302e4ee  nacie_python/predict_adp07.py
    a84d11e4bc347bc8bd407fea9510b11d6d60be313aa158a6dd1dfe6dd818a2f7  research/wire_direction.py
    568affb1d28a7e752d2b6b92afc2d3f74639f6731a73336dc015a77c8afa0b56  nacie_python/reference/enea_thermocouples.csv

nacie_python/predict_adp07.py made the CSV and refuses to overwrite it.
