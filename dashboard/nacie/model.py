"""Yield bundle readings and the two distinct pin wall temperatures in SI units."""
import math


def simulate(*, flow=2.56, duration=10.0, off=(), step=0.01):
    """Yield samples every 0.1 s and at the exact final time. Pin IDs start at 1."""
    failed = set(off)
    if any(type(pin) is not int or not 1 <= pin <= 19 for pin in failed):
        raise ValueError("Pin IDs must be integers from 1 to 19.")
    if not math.isfinite(flow) or flow < 0:
        raise ValueError("Flow must be finite and nonnegative.")
    if not 0 < duration <= 10000 or not 0 < step <= 0.1 or duration / step > 1e7:
        raise ValueError("Use duration in (0, 10000] s, step in (0, 0.1] s and at most 10 million steps.")
    n = 19 - len(failed)
    off_ids = "|".join(map(str, sorted(failed))) or "none"
    power = 30000 if n else 0
    heat = 0.9 * power / n if n else 0
    reference = min(2.56, max(1.31, flow))
    h = 13200 + 1800 * (reference - 1.31) / 1.25
    conductance = h * (math.pi * 0.00655 * 0.6)
    total = 19 * conductance

    def pickup_factor(rate):
        capacity_rate = rate * 147
        return total if math.isinf(capacity_rate) else -capacity_rate * math.expm1(-total / capacity_rate)

    factor = pickup_factor(flow) if flow else 0
    initial = 231.3 + 27000 / pickup_factor(reference) if flow else 25

    def exchange(on, off):
        wall = initial + (n * on + len(failed) * off) / 19
        pickup = factor * (wall - 231.3)
        mean = wall - pickup / total
        q_on = conductance * (initial + on - mean) if n else 0
        q_off = conductance * (initial + off - mean) if failed else 0
        return pickup, mean, q_on, q_off

    def rates(state):
        _, _, q_on, q_off = exchange(*state[:2])
        return ((heat - q_on) / 67, -q_off / 67, q_on, q_off)

    def advance(state, dt):
        def trial(slope, interval):
            return [v + interval * k for v, k in zip(state, slope)]
        a = rates(state)
        b = rates(trial(a, dt / 2))
        c = rates(trial(b, dt / 2))
        d = rates(trial(c, dt))
        return [v + dt / 6 * (i + 2*j + 2*k + l)
                for v, i, j, k, l in zip(state, a, b, c, d)]

    state = [0.] * 4
    t = 0.
    sample = 0
    while True:
        on, off_wall, on_j, off_j = state
        pickup, mean, _, _ = exchange(on, off_wall)
        rise = pickup / (flow * 147) if flow else None
        coolant_j = n * on_j + len(failed) * off_j
        stored = 67 * (n * on + len(failed) * off_wall)
        yield dict(time_s=t, electrical_W=power, active_W=0.9*power,
                   coolant_W=pickup, rise_K=rise, outlet_C=231.3+rise if flow else None,
                   mean_coolant_C=mean if flow else None, powered_wall_C=initial+on if n else None,
                   off_wall_C=initial+off_wall if failed else None, coolant_J=coolant_j,
                   stored_change_J=stored, residual_J=0.9*power*t-coolant_j-stored,
                   flow_kg_s=flow, off_ids=off_ids)
        if t == duration:
            return
        sample += 1
        end = min(sample / 10, duration)
        if flow:
            steps = max(1, math.ceil((end-t)/step - 1e-10))
            for _ in range(steps):
                state = advance(state, (end-t)/steps)
        else:
            state[0] = heat * end / 67
        t = end
