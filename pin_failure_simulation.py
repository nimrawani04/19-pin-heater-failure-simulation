import math
import pandas as pd
import matplotlib.pyplot as plt

N, P_TOTAL = 19, 30000.0
PIN_DIAMETER_M, ACTIVE_LENGTH_M = 6.55e-3, 0.600

rows = []
for failed in range(N):
    active = N - failed
    baseline_per_pin = P_TOTAL / N
    compensated_per_pin = P_TOTAL / active
    rows.append({
        "failed_pins": failed,
        "active_pins": active,
        "uncompensated_total_power_W": P_TOTAL * active / N,
        "compensated_total_power_W": P_TOTAL,
        "baseline_power_per_pin_W": baseline_per_pin,
        "compensated_power_per_active_pin_W": compensated_per_pin,
        "per_pin_power_increase_percent": (compensated_per_pin / baseline_per_pin - 1) * 100,
        "compensated_wall_heat_flux_W_m2": P_TOTAL / (active * math.pi * PIN_DIAMETER_M * ACTIVE_LENGTH_M),
        "relative_voltage_per_active_pin_V_over_V0": math.sqrt(N / active),
        "relative_current_per_active_pin_I_over_I0": math.sqrt(N / active),
        "relative_total_current_I_total_over_I_total0": math.sqrt(active / N),
    })

df = pd.DataFrame(rows)
df.to_csv("pin_failure_simulation_results.csv", index=False)

fig, ax = plt.subplots(figsize=(8, 5))
ax.plot(df.failed_pins, df.uncompensated_total_power_W / 1000, "o-", label="No compensation")
ax.plot(df.failed_pins, df.compensated_total_power_W / 1000, "s-", label="Compensated to 30 kW")
ax.set(xlabel="Failed pins", ylabel="Total electrical power (kW)", title="Total heater power vs. failed pins")
ax.set_xticks(range(N)); ax.grid(True, alpha=.3); ax.legend(); fig.tight_layout()
fig.savefig("total_power_vs_failed_pins.png", dpi=180); plt.close(fig)

fig, ax1 = plt.subplots(figsize=(8, 5))
ax1.plot(df.failed_pins, df.compensated_power_per_active_pin_W, "o-", label="Power per active pin (W)")
ax1.set(xlabel="Failed pins", ylabel="Power per active pin (W)")
ax1.set_xticks(range(N)); ax1.grid(True, alpha=.3)
ax2 = ax1.twinx()
ax2.plot(df.failed_pins, df.compensated_wall_heat_flux_W_m2 / 1000, "s-", label="Average wall heat flux (kW/m²)")
ax2.set_ylabel("Average wall heat flux (kW/m²)")
lines = ax1.get_lines() + ax2.get_lines()
ax1.legend(lines, [line.get_label() for line in lines], loc="upper left")
ax1.set_title("Compensation demand on surviving pins")
fig.tight_layout(); fig.savefig("per_pin_power_and_heat_flux.png", dpi=180); plt.close(fig)

fig, ax = plt.subplots(figsize=(8, 5))
ax.plot(df.failed_pins, df.relative_voltage_per_active_pin_V_over_V0, "o-", label="Branch voltage V/V₀")
ax.plot(df.failed_pins, df.relative_current_per_active_pin_I_over_I0, "s-", label="Branch current I/I₀")
ax.plot(df.failed_pins, df.relative_total_current_I_total_over_I_total0, "^-", label="Total current Iₜ/Iₜ₀")
ax.set(xlabel="Failed pins", ylabel="Relative value", title="Relative voltage and current (constant R)")
ax.set_xticks(range(N)); ax.grid(True, alpha=.3); ax.legend(); fig.tight_layout()
fig.savefig("relative_voltage_current.png", dpi=180); plt.close(fig)

fig, ax = plt.subplots(figsize=(8, 5))
ax.bar(df.failed_pins, df.per_pin_power_increase_percent)
ax.set(xlabel="Failed pins", ylabel="Power increase per surviving pin (%)", title="Required compensation per active pin")
ax.set_xticks(range(N)); ax.grid(axis="y", alpha=.3); fig.tight_layout()
fig.savefig("required_compensation_percent.png", dpi=180); plt.close(fig)

print(df.to_string(index=False))
