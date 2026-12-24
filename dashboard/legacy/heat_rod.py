"""Steady-state heat output for one ideal electric heater rod."""

from math import isfinite


def heat_output_w(electrical_power_w: float) -> float:
    """Return the heat output in watts for the supplied power in watts."""
    if not isfinite(electrical_power_w) or electrical_power_w < 0:
        raise ValueError("Electrical power must be finite and nonnegative.")
    return electrical_power_w


if __name__ == "__main__":
    input_powers_w = [0, 500, 1000, 1500, 2000]

    print("Electrical input (W) | Heat output (W)")
    for power_w in input_powers_w:
        print(f"{power_w:20g} | {heat_output_w(power_w):15g}")
