# Assumptions in the 54-channel model

Applies to nacie_python/channels.py, ChannelLoop54.mo and dashboard/test.html. "Assumed" means no measurement of this rig supports it.

## Pins

Assumption | Reality | Effect
---|---|---
All 19 pins are identical | At one voltage, power differs from +7.6% to −6.5%. Which position holds which pin is unknown | The real hottest pin may be hotter than predicted
A failed pin goes dead at once | A pin could also short-circuit | Short surges and damage to other pins are not covered. Left out on purpose
Heat capacity is fixed at 70 J/K per pin | About 57 when cold and 75 when very hot | Fair at normal temperatures, less so for a cold start
Heat spreads evenly around each pin | It follows the cooler side | Local wall temperatures can be off by several degrees
Boron nitride density is about 2.1 g/cm³ | Taken from similar heaters, which give 1.9–2.15 | About 2% of the pin heat capacity
90% of the power reaches the heated length | Measured for all pins together, 85–90% | Not known for single pins

## Coolant

Assumption | Reality | Effect
---|---|---
Metal rises at the same speed in every channel | Hot channels run faster, mostly after gas shutdown | Kept simple on purpose. The published split fitted worse
Wires push metal sideways at 6.5% of the upward speed | Fitted to ADP10 and ADP06 | –
Wires turn clockwise on the sensor map | Fitted, then confirmed by the blind test ADP07 | –
Edge flow is 13.5% of the upward speed | Published formula. ADP10 and ADP06 cannot check it | Large for one-sided heating
Conduction between channels is 21.3 W/(m K) | Fitted, includes heat through the pins | –

## Loop

Assumption | Reality | Effect
---|---|---
Gas lift fades in a straight line over 40 s | Fitted to peak times | Timing of the peak
Pipes and exchanger are a few mixed tanks | Metal moves as a front | Flow recovery is smoother than measured
Hot-leg heat loss is 10 W/K | Assumed | Small
Each water stage holds 8 kg | Assumed | Small
The wrapper is a 60 mm round bar with a hexagonal bore | Outside size published, exact shape not | Height of the peak

## Control

Assumption | Reality
---|---
Studies use instant power changes | The maker recommends at most +10% per minute. The dashboard has a Realistic choice, the saved studies do not
The supply has no delay of its own | Not published
500 °C is the study limit | ENEA states 550 °C for safe pin operation. The dashboard offers both

## Future release

* Heat stored in the spacer wires, about 6 J/K per pin.
* Pin heat capacity that changes with temperature.
* Less heat spreading between channels under one-sided heating, seen in ADP07.
* The realistic response in the Python studies.
