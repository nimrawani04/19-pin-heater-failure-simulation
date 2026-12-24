// One ideal heater, constant DC power, no cooling. Values are demonstration assumptions.
const SinglePin = (() => {
  const resistance=4, initial=25, capacity=80, seconds=1;
  function temperature(power, t=seconds) {
    return initial + power*t/capacity;
  }
  function drive(key, value) {
    const power={voltage:value**2/resistance, current:value**2*resistance, power:value}[key];
    if(!Number.isFinite(value) || value<0 || !Number.isFinite(power)) throw RangeError("Enter a finite, non-negative input.");
    return {voltage:Math.sqrt(power*resistance),current:Math.sqrt(power/resistance),power};
  }
  return {drive,temperature,initial,capacity,seconds};
})();
if(typeof module!=="undefined") module.exports=SinglePin;
