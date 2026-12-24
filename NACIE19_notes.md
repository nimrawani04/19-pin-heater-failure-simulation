# NACIE19 | Firefox OpenModelica run

The 30 kW test operating voltage and current are estimates. I found no simultaneous ADP00 or ADP06 terminal readings. A calibrated value requires DC voltage or total current measured at the heater terminals together with electrical power at the same operating point.

## Source trail

* [Marinari et al., 2019](https://doi.org/10.1016/j.nucengdes.2018.12.024), Fig. 3 and Tables 2–3. ADP00 uses 19 powered pins and ADP06 uses seven central pins at 30 kW. Section 4 supports an approximate active heat fraction of 0.90. Equal electrical power does not imply equal local temperatures.
* [ENEA RdS/2012/059, Tarantino and Sermenghi](https://www.ricercasistemaelettrico.enea.it/archivio-documenti.html?catid=373&id=1954%3Asistema-di-alimentazione-e-controllo-potenza-impianto-nacie&task=download.send). The NACIE upgrade specification matches the 19-element, 600 mm heated length and nominal 1 MW/m² design. It predates the experiment. It does not certify the as-built settings. Pages 5–8 specify 12.35 kW per pin, a 0–100 V DC converter, 2900 A continuous maximum and separately switched branches. I used 152 A as a simplified branch ceiling based on the switching and fuse specification. A fuse rating is not a control setpoint or a trip curve.
* The Thermocoax appendix, pp. 13–14, Fig. 1 provides the approximate average resistance trend. I used the indexed figure description because the ENEA server returned HTTP 500 for the direct PDF download. Fig. 2 describes the full-power design near 235 kW. Applying 100 V to infer the 30 kW test current would confuse a converter rating with a test reading. The specification and appendix differ on the 20 °C minimum (0.489 versus 0.498 Ω). Neither minimum is used. The appendix reports individual extrema of 0.582 and 0.670 Ω at 550 °C.
* [ENEA NACIE-UP experimental report](https://iris.enea.it/retrieve/dd11e37c-db62-5d97-e053-d805fe0a6f04/ADPFISS-LP2-109.pdf) provides additional thermal-hydraulic context. I found no matching ADP00 voltage/current pair there.

## How to read the results

Paste NACIE19.mo into the [OpenModelica web simulator](https://playground.openmodelica.org/1.28/simulator/index.html) and select Run. The archived run used R = 0.590 Ω, an illustrative average at 300 °C. Temperature is held constant and is not inferred from the experimental coolant temperature. Equal parallel resistances, zero lead drops beyond the line resistance and uniform heating along each surviving pin are assumptions. The 20 one-second intervals are separate operating points, without controller dynamics, ramp limits or thermal feedback.

For n live pins the model uses Vfixed = √(30000 R/19), Vtarget = √(30000 R/n), I = nV/R and P = n(V/R)²R. Limited voltage is the minimum of target voltage and the voltage equivalents of the four ratings above. With no pins, the target and limited modes switch off. The fixed bus stays energised without current. The target is unattainable for 17–19 failures. No scenario establishes safe operation or restores spatial uniformity.

NACIE19_cases.csv contains midpoint samples from the browser export. The timeseries includes both sides of switching events. Efixed and Elimited accumulate estimated active heat over the illustrative sequence. The 20 s totals are 270 and 492.345 kJ. NACIE19_sensitivity.csv is a separate analytical sweep of seven approximate Fig. 1 values, recalibrating the healthy voltage to 30 kW at each resistance. It is not a measured dataset or seven additional browser runs.

Run python verify_nacie.py beside the supplied Arrow file to reproduce the CSVs. The reader is specific to this export. Checks cover the voltage-current product, branch Joule heating, total power and energy integrals. The original browser output and screenshot are included.
