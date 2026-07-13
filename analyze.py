#!/usr/bin/env python3
"""Consistency check of the battery measurements: flag anomalous deviations."""

# (power_W, capacity_Ah, time_min)
data = [
    (10, 4.5, 97),
    (25, 4.5, 79),
    (50, 4.5, 75),
    (60, 4.5, 76),
    (70, 4.5, 75),
    (100, 7, 56),
    (50, 9, 200),
    (75, 9, 170),
    (100, 9, 150),
    (100, 36, 430),
]

print("== Per-measurement derived values ==")
print(f"{'P(W)':>5} {'Cap':>5} {'t(min)':>7} {'Wh':>8} {'Wh/Ah':>7} {'min/Ah':>7}")
rows = []
for p, cap, t in data:
    wh = p * t / 60
    wh_ah = wh / cap
    min_ah = t / cap
    rows.append((p, cap, t, wh, wh_ah, min_ah))
    print(f"{p:>5} {cap:>5} {t:>7} {wh:>8.1f} {wh_ah:>7.1f} {min_ah:>7.2f}")

# ---------------------------------------------------------------------------
print("\n== Wh/Ah should be ~constant at equal voltage (proxy for nominal V) ==")
whs = [r[4] for r in rows]
mean = sum(whs) / len(whs)
print(f"range {min(whs):.1f}..{max(whs):.1f}  mean {mean:.1f}  spread x{max(whs)/min(whs):.1f}")

# ---------------------------------------------------------------------------
print("\n== Same POWER = 100 W across capacities (should share min/Ah) ==")
grp = [r for r in rows if r[0] == 100]
for p, cap, t, wh, wh_ah, min_ah in grp:
    print(f"  {cap:>4} Ah -> {t} min, {min_ah:.2f} min/Ah, {wh_ah:.1f} Wh/Ah")
# anchor on 36 Ah (largest, least relative measurement error)
anchor = next(r for r in grp if r[1] == 36)
anchor_min_ah = anchor[5]
print(f"  anchor (36 Ah): {anchor_min_ah:.2f} min/Ah")
for p, cap, t, wh, wh_ah, min_ah in grp:
    expected = anchor_min_ah * cap
    dev = (t - expected) / expected * 100
    flag = "  <-- ANOMALY" if abs(dev) > 20 else ""
    print(f"  {cap:>4} Ah: measured {t} min vs expected {expected:.0f} min "
          f"({dev:+.0f}%){flag}")

# ---------------------------------------------------------------------------
print("\n== 4.5 Ah series: runtime vs power (should drop strongly as P rises) ==")
s = sorted([r for r in rows if r[1] == 4.5])
base_p, _, base_t = s[0][0], s[0][1], s[0][2]
print(f"  reference: {base_p} W -> {base_t} min")
for p, cap, t, wh, wh_ah, min_ah in s:
    # ideal energy-limited model: t proportional to 1/P (constant energy)
    ideal_t = base_t * base_p / p
    dev = (t - ideal_t) / ideal_t * 100
    flag = "  <-- far from energy-limited" if abs(dev) > 30 else ""
    print(f"  {p:>3} W: measured {t} min vs energy-limited {ideal_t:.0f} min "
          f"({dev:+.0f}%){flag}")

print("\n  Note: measured runtime is nearly flat (75-97 min) from 10 to 70 W,")
print("  while an energy-limited battery at 10 W should last ~7x longer than at 70 W.")
