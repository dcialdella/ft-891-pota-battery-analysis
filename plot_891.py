#!/usr/bin/env python3
"""Plot battery autonomy: time vs power, grouped by capacity (from 891.md)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# (power_W, time_min) grouped by battery capacity
data = {
    "4.5 Ah": [(25, 79), (60, 76), (70, 75)],
    "9 Ah": [(50, 200), (75, 170), (100, 150)],
}

fig, ax = plt.subplots(figsize=(9, 6))

for label, points in data.items():
    points = sorted(points)
    xs = [p for p, _ in points]
    ys = [t for _, t in points]
    ax.plot(xs, ys, marker="o", linewidth=2, label=f"Batería {label}")
    for x, y in points:
        ax.annotate(f"{x} W\n{y} min", (x, y),
                    textcoords="offset points", xytext=(6, 8), fontsize=8)

# Empirical linear model for 9 Ah: t = 250 - P
p_line = list(range(40, 110, 5))
ax.plot(p_line, [250 - p for p in p_line], "--", color="gray",
        label="Modelo 9 Ah: t ≈ 250 − P")

ax.set_xlabel("Potencia (W)")
ax.set_ylabel("Tiempo (min)")
ax.set_title("Autonomía medida: tiempo vs potencia por capacidad")
ax.grid(True, linestyle=":", alpha=0.6)
ax.legend()
fig.tight_layout()

out = "autonomia_891.png"
fig.savefig(out, dpi=130)
print(f"Saved {out}")
