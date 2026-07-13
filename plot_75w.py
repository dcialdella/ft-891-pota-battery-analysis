#!/usr/bin/env python3
"""Chart: reported TX consumption + all 20 Ah estimation lines, focus on 75 W."""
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


def fmt_hm(m):
    h, mm = divmod(round(m), 60)
    return f"{h}h{mm:02d}"


# 20 Ah estimation models -----------------------------------------------------
def t_adjusted(p):      # capacity anchor (100 W) + 9 Ah shape
    return 241.54 * (248.3 - p) / (248.3 - 100)


def t_optimistic(p):    # 9 Ah linear fit scaled by capacity
    return (248.3 - p) * (20 / 9)


def t_current(p, d):    # physical current-based model
    return 60 * 20 / (d * i_tx(p) + (1 - d) * I_RX)


FOCUS = 75
p_range = list(range(10, 101, 5))

fig, ax = plt.subplots(figsize=(11, 7))

# --- 20 Ah estimation lines (left axis, minutes) ---------------------------
ax.plot(p_range, [t_optimistic(p) for p in p_range], ":", color="gray",
        linewidth=2, label="20 Ah OPTIMISTA (por potencia)")
ax.plot(p_range, [t_adjusted(p) for p in p_range], "--", color="tab:green",
        linewidth=2.5, label="20 Ah AJUSTADA (capacidad + forma 9 Ah)")
for dpct, col in [(10, "tab:blue"), (20, "tab:orange"), (30, "tab:red")]:
    ax.plot(p_range, [t_current(p, dpct / 100) for p in p_range], "-",
            color=col, linewidth=1.6, alpha=0.9,
            label=f"20 Ah por corriente (ciclo TX {dpct}%)")

# --- Focus on 75 W ----------------------------------------------------------
ax.axvline(FOCUS, color="black", linestyle="-.", linewidth=1, alpha=0.6)
marks = [
    ("OPTIMISTA", t_optimistic(FOCUS), "gray"),
    ("AJUSTADA", t_adjusted(FOCUS), "tab:green"),
    ("corriente 10%", t_current(FOCUS, 0.10), "tab:blue"),
    ("corriente 20%", t_current(FOCUS, 0.20), "tab:orange"),
    ("corriente 30%", t_current(FOCUS, 0.30), "tab:red"),
]
for name, y, col in marks:
    ax.plot(FOCUS, y, "o", color=col, markersize=8, zorder=5)
    ax.annotate(f"{name}: {fmt_hm(y)}", (FOCUS, y),
                textcoords="offset points", xytext=(8, 0), fontsize=9,
                color=col, fontweight="bold", va="center")

ax.set_xlabel("Potencia RF de salida (W)")
ax.set_ylabel("Tiempo estimado 20 Ah (min)")
ax.set_title("20 Ah: líneas de estimación + consumo TX informado (foco 75 W)")
ax.grid(True, linestyle=":", alpha=0.6)

# --- Reported TX consumption (right axis, amps) ----------------------------
axb = ax.twinx()
axb.plot([p for p, _ in tx], [i for _, i in tx], "^-", color="tab:purple",
         linewidth=2, markersize=6, label="Consumo TX informado (A) @13.8 V")
axb.plot(FOCUS, i_tx(FOCUS), "D", color="tab:purple", markersize=9, zorder=5)
axb.annotate(f"{i_tx(FOCUS):.1f} A", (FOCUS, i_tx(FOCUS)),
             textcoords="offset points", xytext=(8, -12),
             fontsize=9, color="tab:purple", fontweight="bold")
axb.set_ylabel("Corriente TX (A)", color="tab:purple")
axb.tick_params(axis="y", labelcolor="tab:purple")
axb.set_ylim(0, 20)

h1, l1 = ax.get_legend_handles_labels()
h2, l2 = axb.get_legend_handles_labels()
ax.legend(h1 + h2, l1 + l2, fontsize=8, loc="upper right")

fig.tight_layout()
fig.savefig("estimacion_75w_20ah.png", dpi=130)
print("Saved estimacion_75w_20ah.png")

print(f"\n20 Ah at {FOCUS} W:")
for name, y, _ in marks:
    print(f"  - {name}: {round(y)} min ({fmt_hm(y)})")
print(f"  TX current at {FOCUS} W: {i_tx(FOCUS):.1f} A")
