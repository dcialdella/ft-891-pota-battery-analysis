#!/usr/bin/env python3
"""Reconcile the FT-891 POTA runtimes using the measured TX current curve.

For each measurement we compute the average current actually drawn
(I_avg = capacity / time) and infer the TX duty cycle d from:
    I_avg = d * I_tx(P) + (1 - d) * I_rx
assuming a nominal RX draw I_rx. This exposes whether the "anomalies" are
just different operating styles (duty cycle) rather than battery physics.
"""

I_RX = 2.0  # FT-891 nominal RX draw (A); typical ~1.5-2.0 A

# TX continuous current (RF_W, A) at 13.8 V
tx = [(5, 5.7), (10, 6.9), (20, 8.3), (40, 10.45), (50, 11.5),
      (60, 12.2), (70, 12.9), (80, 13.7), (90, 14.4), (100, 15.2)]


def i_tx(power):
    """Linear interpolation of TX current for a given RF power."""
    if power <= tx[0][0]:
        return tx[0][1]
    if power >= tx[-1][0]:
        return tx[-1][1]
    for (p0, i0), (p1, i1) in zip(tx, tx[1:]):
        if p0 <= power <= p1:
            return i0 + (i1 - i0) * (power - p0) / (p1 - p0)
    return tx[-1][1]


# (power_W, capacity_Ah, time_min)
data = [
    (10, 4.5, 97), (25, 4.5, 79), (50, 4.5, 75), (60, 4.5, 76), (70, 4.5, 75),
    (100, 7, 56),
    (50, 9, 200), (75, 9, 170), (100, 9, 150),
    (100, 36, 430),
]

print(f"Assumed RX draw: {I_RX} A\n")
print(f"{'P(W)':>5} {'Cap':>5} {'t(min)':>7} {'I_avg(A)':>9} {'I_tx(A)':>8} "
      f"{'duty%':>7}")
duties = {}
for p, cap, t in data:
    t_h = t / 60
    i_avg = cap / t_h
    itx = i_tx(p)
    duty = (i_avg - I_RX) / (itx - I_RX)
    duties.setdefault(cap, []).append(duty)
    print(f"{p:>5} {cap:>5} {t:>7} {i_avg:>9.2f} {itx:>8.2f} {duty*100:>6.0f}%")

print("\nImplied duty cycle by battery (mean):")
for cap, ds in duties.items():
    print(f"  {cap:>4} Ah: {', '.join(f'{d*100:.0f}%' for d in ds)}  "
          f"(mean {sum(ds)/len(ds)*100:.0f}%)")

# ---------------------------------------------------------------------------
print("\n== 20 Ah runtime from a current-based model (physical) ==")
print("t(min) = 60 * 20Ah / (d*I_tx(P) + (1-d)*I_rx)\n")
print(f"{'P(W)':>5} " + " ".join(f"d={d}%".rjust(9) for d in (10, 20, 30)))
for p in (25, 50, 75, 100):
    row = [f"{p:>5}"]
    for dpct in (10, 20, 30):
        d = dpct / 100
        i_avg = d * i_tx(p) + (1 - d) * I_RX
        t = 60 * 20 / i_avg
        h, m = divmod(round(t), 60)
        row.append(f"{h}h{m:02d}".rjust(9))
    print(" ".join(row))
