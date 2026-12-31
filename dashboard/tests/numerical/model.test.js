// Run with node tests/numerical/model.test.js. No browser or npm dependencies are needed.
const assert = require("node:assert/strict");
const { simulate, limitKW } = require("../../legacy/workspace/model.js");

function close(actual, expected) {
  assert.ok(Math.abs(actual - expected) < 1e-9, `${actual} differs from ${expected}`);
}

// Compare both ADP00 endpoints to Table 2 and check the one-second sweep.
const sweep = simulate({ mode: "shutoff" });
assert.equal(sweep.series.length, 101);
assert.equal(sweep.final.t, 1);
assert.equal(sweep.series[50].gas, 5);
close(sweep.series[50].flow, 1.935);
for (const [mode, i, gas, flow, effectiveKW, rise] of [
  ["forced", 0, 10, 2.56, 27.1, 72],
  ["natural", 100, 0, 1.31, 27.0, 140.6]
]) {
  const endpoint = sweep.series[i];
  close(endpoint.gas, gas);
  close(endpoint.flow, flow);
  close(endpoint.effectiveKW, effectiveKW);
  close(endpoint.rise, rise);
  for (const point of simulate({ mode }).series) {
    close(point.rise, rise);
    close(point.gas, gas);
  }
}

// Every single-pin switch must map to precisely that pin in the 19 outputs.
for (let id = 1; id <= 19; id++) {
  const calibrated = simulate({ off: [id] });
  assert.equal(calibrated.activeCount, 18);
  assert.equal(calibrated.powersKW[id - 1], 0);
  close(calibrated.pinKW, 30 / 18);
  close(calibrated.final.rise, 72);
  const raw = simulate({ off: [id], auto: false });
  close(raw.pinKW, 30 / 19);
  close(raw.final.rise, 72 * 18 / 19);
  close(raw.final.effectiveKW, 27.1 * 18 / 19);
}

const ids = Array.from({ length: 19 }, (_, i) => i + 1);
for (let count = 0; count <= 19; count++) {
  const run = simulate({ off: ids.slice(count), mode: "shutoff" });
  assert.equal(run.feasible, count >= 3);
  assert.equal(run.activeCount, count);
  close(run.totalKW, Math.min(30, count * limitKW));
  close(run.powersKW.reduce((sum, power) => sum + power, 0), run.totalKW);
  assert.equal(run.requiredKW, count ? 30 / count : null);
  for (const point of run.series) {
    close(point.rise, point.target * (run.totalKW / 30));
    close(point.uncompensated, point.target * (count / 19));
    close(point.rise * point.flow * point.cp, point.effectiveKW * 1000);
  }
}
assert.deepEqual(simulate({ off: [4, 2, 4] }).off, [2, 4]);
assert.throws(() => simulate({ off: [0] }), RangeError);
assert.throws(() => simulate({ off: [20] }), RangeError);
assert.throws(() => simulate({ mode: "other" }), RangeError);

// Table 3, ADP06. These are independent measurements, not fitting targets.
// Check the known residuals of the uniform-efficiency ADP00 approximation.
for (const [mode, measuredKW, measuredK, errorKW, errorK] of [
  ["forced", 26.8, 68.4, 0.3, 3.6],
  ["natural", 25.4, 130.1, 1.6, 10.5]
]) {
  const seven = simulate({ off: ids.slice(7), mode });
  close(seven.pinKW, 30 / 7);
  close(seven.final.effectiveKW - measuredKW, errorKW);
  close(seven.final.rise - measuredK, errorK);
}
console.log("Passed ADP00, pin switching, power limits, energy balance and ADP06 residual checks.");
