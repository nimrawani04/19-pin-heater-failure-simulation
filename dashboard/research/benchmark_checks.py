"""Reproduce the development plan's sensitivity and sensor-coverage examples.

Run with python research/benchmark_checks.py. Standard library only.
"""
from math import isclose, sqrt
from statistics import fmean

from study import W, read, weighted


def main():
    inputs = read("benchmark_inputs.csv")
    by_case = {(r["case"], r["state"]): r for r in inputs}
    assert len(inputs) == 6 and set(by_case) == {
        (case, state) for case in ("ADP10", "ADP06", "ADP07") for state in ("SS1", "SS2")
    }
    for r in inputs:
        assert r["source"] == "FR26-521_Table2"
        assert float(r["total_W"]) >= float(r["active_W"]) + float(r["preheat_W"])
    ref = next(r for r in read("steady.csv")
               if r["case"] == "ADP06" and r["regime"] == "natural")
    other = by_case["ADP06", "SS2"]
    assert float(ref["flow_kg_s"]) == float(other["flow_kg_s"])
    # Fixed flow and heat capacity. This is a sensitivity, not a new observation.
    ratio = float(other["active_W"]) / float(ref["Qeff_W"])
    rise = float(ref["rise_K"])
    print(f"Active power change {100*(ratio-1):+.2f}%, implied rise "
          f"{rise*ratio:.2f} K, shift {rise*(ratio-1):+.2f} K")

    # Perturb two equally weighted channels in opposite directions at C.
    c = {r["passage"]: float(r["experiment_C"]) for r in read("figure16.csv")
         if r["plane"] == "C" and r["group"] == "coolant"}
    assert set(c) == set(W)
    changed = dict(c)
    changed["S2"] += 10
    changed["S5"] -= 10
    errors = [changed[s]-c[s] for s in W]
    delta = weighted(changed) - weighted(c)
    assert isclose(delta, 0, abs_tol=1e-10)
    print(f"Synthetic C test: mean shift {delta:.2f} K, "
          f"local RMS {sqrt(fmean(x*x for x in errors)):.2f} K, "
          f"largest absolute error {max(map(abs,errors)):.1f} K")

    # Pin 1, section C. One prediction shared by all angles cannot beat this.
    rows = {int(r["tc"]): float(r["experiment_C"]) for r in read("figure16.csv")}
    a, b = rows[42], rows[43]
    assert isclose(abs(a-b), 4.8)
    print(f"TC42/43 separation {abs(a-b):.2f} K, lower bound on worst "
          f"absolute error for one shared value {abs(a-b)/2:.2f} K")


if __name__ == "__main__":
    main()
