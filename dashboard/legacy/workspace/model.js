// Steady energy balance for the 19-pin NACIE-UP electrical heater bundle.
// The browser loads this file directly. The same functions run in the Node tests.
(function () {
  "use strict";

  const pinCount = 19;
  const nominalKW = 30;
  const referencePinKW = nominalKW / pinCount;

  // Marinari et al. (2019), §2. Use the approximate 1 MW/m² wall flux
  // as a nominal power ceiling for this model. It is not a qualified rating.
  const surfaceM2 = Math.PI * 0.00655 * 0.6;
  const limitKW = 1000 * surfaceM2;

  // Table 2, ADP00. Infer a mean heat capacity (J/kg/K) using Eq. 1
  // to reproduce each reported steady state despite rounded source data.
  function reference(flow, effectiveKW, rise) {
    return { flow, effectiveKW, cp: 1000 * effectiveKW / (flow * rise) };
  }

  const forced = reference(2.56, 27.1, 72.0);
  const natural = reference(1.31, 27.0, 140.6);

  function sample(t, mode, rawKW, calibratedKW, auto) {
    // §3 reports a one-second gas cutoff. The coolant settles much later.
    // This sweeps steady conditions without predicting thermal inertia.
    const fraction = mode === "shutoff" ? t : Number(mode === "natural");
    const interpolate = (a, b) => a + (b - a) * fraction;
    const gas = interpolate(10, 0);
    const flow = interpolate(forced.flow, natural.flow);
    const cp = interpolate(forced.cp, natural.cp);
    const baselineEffectiveKW = interpolate(forced.effectiveKW, natural.effectiveKW);

    // Assume unchanged conversion efficiency at a given circulation condition.
    const rawEffectiveKW = baselineEffectiveKW * (rawKW / nominalKW);
    const calibratedEffectiveKW = baselineEffectiveKW * (calibratedKW / nominalKW);
    const temperatureRise = kw => 1000 * kw / (flow * cp);
    const uncompensated = temperatureRise(rawEffectiveKW);
    const calibrated = temperatureRise(calibratedEffectiveKW);

    return {
      t, gas, flow, cp, baselineEffectiveKW, rawEffectiveKW,
      effectiveKW: auto ? calibratedEffectiveKW : rawEffectiveKW,
      target: temperatureRise(baselineEffectiveKW),
      uncompensated, calibrated,
      rise: auto ? calibrated : uncompensated
    };
  }

  // Pin IDs are 1–19. Each selected pin stays off throughout the comparison.
  // The required setting is per working pin. Feasibility is independent of auto.
  function simulate({ off = [], mode = "forced", auto = true } = {}) {
    if (!["forced", "natural", "shutoff"].includes(mode)) {
      throw new RangeError("Choose forced, natural or shutoff circulation.");
    }
    if (typeof auto !== "boolean") {
      throw new TypeError("Auto calibration must be true or false.");
    }
    const disabled = new Set(off);
    for (const id of disabled) {
      if (!Number.isInteger(id) || id < 1 || id > pinCount) {
        throw new RangeError("Pin IDs must be integers from 1 to 19.");
      }
    }

    const activeCount = pinCount - disabled.size;
    const requiredKW = activeCount ? nominalKW / activeCount : null;
    const rawKW = referencePinKW * activeCount;
    const calibratedKW = Math.min(nominalKW, activeCount * limitKW);
    const totalKW = auto ? calibratedKW : rawKW;
    const pinKW = activeCount ? totalKW / activeCount : 0;
    const powersKW = Array.from({ length: pinCount }, (_, i) =>
      disabled.has(i + 1) ? 0 : pinKW
    );
    const series = Array.from({ length: 101 }, (_, i) =>
      sample(i / 100, mode, rawKW, calibratedKW, auto)
    );

    return {
      off: [...disabled].sort((a, b) => a - b),
      mode, auto, activeCount, pinKW, totalKW, requiredKW, limitKW,
      feasible: calibratedKW === nominalKW,
      powersKW, series, final: series[series.length - 1]
    };
  }

  const model = Object.freeze({ simulate, pinCount, nominalKW, limitKW });
  if (typeof window !== "undefined") window.RodModel = model;
  if (typeof module !== "undefined") module.exports = model;
})();
