#!/usr/bin/env python3
"""Analysis chart: inferred TX duty cycle + current-based 20 Ah model."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

I_RX = 2.0
tx = [(5, 5.7), (10, 6.9), (20, 8.3), (40, 10.45), (50, 11.5),
      (60, 12.2), (70, 12.9), (80, 13.7), (90, 14.4), (100, 15.2)]


def i_tx(power):
    if power <= tx[0][0]:
        return tx[0][1]
    if power >= tx[-1][0]:
        return tx[-1][1]
    for (p0, i0), (p1, i1) in zip(tx, tx[1:]):
        if p0 <= power <= p1:
            return i0 + (i1 - i0) * (power - p0) / (p1 - p0)
    return tx[-1][1]


def fmt_hm(minutes):
    h, m = divmod(round(minutes), 60)
    return f"{h}h{m:02d}"


data = [
    (10, 4.5, 97), (25, 4.5, 79), (50, 4.5, 75), (60, 4.5, 76), (70, 4.5, 75),
    (100, 7, 56), (50, 9, 200), (75, 9, 170), (100, 9, 150), (100, 36, 430),
]

fig, (axL, axR) = plt.subplots(1, 2, figsize=(15, 6))

# --- Left: inferred duty cycle per measurement, grouped by capacity ---------
colors = {4.5: "tab:blue", 7: "tab:orange", 9: "tab:green", 36: "tab:red"}
seen = set()
for p, cap, t in data:
    i_avg = cap / (t / 60)
    duty = (i_avg - I_RX) / (i_tx(p) - I_RX) * 100
    lbl = f"{cap} Ah" if cap not in seen else None
    seen.add(cap)
    axL.scatter(p, duty, s=90, color=colors[cap], label=lbl, zorder=3)
    axL.annotate(f"{duty:.0f}%", (p, duty), textcoords="offset points",
                 xytext=(6, 5), fontsize=8)
axL.set_xlabel("Potencia RF (W)")
axL.set_ylabel("Ciclo de trabajo TX inferido (%)")
axL.set_title("Ciclo de trabajo TX implícito por medición (RX≈2 A)")
axL.grid(True, linestyle=":", alpha=0.6)
axL.legend(title="Batería")

# --- Right: current-based 20 Ah runtime vs power for several duty cycles -----
p_range = list(range(10, 101, 5))
for dpct, style in [(10, "-"), (20, "--"), (30, ":")]:
    d = dpct / 100
    ys = [60 * 20 / (d * i_tx(p) + (1 - d) * I_RX) for p in p_range]
    axR.plot(p_range, ys, style, linewidth=2, label=f"ciclo TX {dpct}%")
for p in (25, 50, 75, 100):
    d = 0.20
    y = 60 * 20 / (d * i_tx(p) + (1 - d) * I_RX)
    axR.annotate(fmt_hm(y), (p, y), textcoords="offset points",
                 xytext=(4, 6), fontsize=8, color="tab:orange")
axR.set_xlabel("Potencia RF (W)")
axR.set_ylabel("Tiempo estimado 20 Ah (min)")
axR.set_title("Modelo físico 20 Ah: t = 60·20 / (d·I_tx + (1−d)·I_rx)")
axR.grid(True, linestyle=":", alpha=0.6)
axR.legend()

fig.suptitle("FT-891 POTA — análisis de consumo y ciclo de trabajo", fontsize=13)
fig.tight_layout()
fig.savefig("analisis_consumo.png", dpi=130)
print("Saved analisis_consumo.png")
