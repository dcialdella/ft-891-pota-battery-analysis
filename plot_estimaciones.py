#!/usr/bin/env python3
"""Generate battery autonomy charts for the FT-891 POTA runtime data (891.md).

Context: all measurements are real, taken during POTA activations outdoors with
a Yaesu FT-891 in continuous use. The "power" axis is RF output power, NOT the
DC draw from the battery. Because RF output is not the main driver of drain,
autonomy scales essentially with capacity (Ah). The only condition measured
across several capacities is 100 W (7, 9, 36 Ah), so the capacity-based fit at
100 W is the defensible estimator; the power-dependent line is kept only as an
optimistic reference.

Outputs:
  - estimaciones_20ah.png       : measured data + adjusted 20 Ah estimate.
  - estimacion_capacidad_100w.png : runtime vs capacity at 100 W + 20 Ah fit.
  - estimacion_70w_20ah.png     : comparison of estimation methods for 70 W.
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# --- Measured data: (power_W, time_min) grouped by capacity -----------------
measured = {
    "4.5 Ah (medido)": [(10, 97), (25, 79), (50, 75), (60, 76), (70, 75)],
    "7 Ah (medido)": [(100, 56)],
    "9 Ah (medido)": [(50, 200), (75, 170), (100, 150)],
    "36 Ah (medido)": [(100, 430)],
}

# --- Reference: FT-891 continuous-TX current draw at 13.8 V -----------------
# (rf_power_W, tx_current_A). DC power = I * 13.8 V. TX-only, 100% duty cycle.
TX_CURRENT_A = [
    (5, 5.7), (10, 6.9), (20, 8.3), (40, 10.45), (50, 11.5),
    (60, 12.2), (70, 12.9), (80, 13.7), (90, 14.4), (100, 15.2),
]
V_NOMINAL = 13.8


def fmt_hm(minutes):
    h, m = divmod(round(minutes), 60)
    return f"{h}h{m:02d}"


# --- Adjusted estimation: capacity-based fit at 100 W -----------------------
# Only condition with multiple capacities. Fit t = k * Ah through the origin.
hundred_w = [(7, 56), (9, 150), (36, 430)]   # (capacity_Ah, time_min)
K_100 = sum(c * t for c, t in hundred_w) / sum(c * c for c, t in hundred_w)
EST20_100 = K_100 * 20                        # adjusted 20 Ah @ 100 W estimate
# Uncertainty band: scale each measured point individually to 20 Ah.
_scaled20 = sorted(t * 20 / c for c, t in hundred_w)
BAND_LO, BAND_HI = _scaled20[0], _scaled20[-1]

# Optimistic power-dependent reference (old 9 Ah regression scaled to 20 Ah).
SCALE_9_TO_20 = 20 / 9
FIT_INTERCEPT, FIT_SLOPE = 248.3, -1.0        # regression of the 9 Ah series


def t20_optimistic(power):
    return (FIT_INTERCEPT + FIT_SLOPE * power) * SCALE_9_TO_20


# ============================================================================
# Chart 1: measured data + adjusted 20 Ah estimate
# ============================================================================
fig, ax = plt.subplots(figsize=(10, 6))

for label, pts in measured.items():
    pts = sorted(pts)
    xs = [p for p, _ in pts]
    ys = [t for _, t in pts]
    style = "o--" if len(pts) == 1 else "o-"
    ax.plot(xs, ys, style, linewidth=2, markersize=7, label=label)
    for x, y in pts:
        ax.annotate(f"{x} W / {y} min", (x, y),
                    textcoords="offset points", xytext=(6, 6), fontsize=8)

# Optimistic reference line (kept for contrast, dimmed)
p_range = list(range(10, 111, 5))
ax.plot(p_range, [t20_optimistic(p) for p in p_range], ":", color="gray",
        linewidth=1.5, label="20 Ah (ref. optimista: modelo por potencia)")

# Adjusted 20 Ah estimates at several powers:
# anchor the capacity-based 100 W estimate and apply the power-dependence shape
# measured on the 9 Ah series (t_9Ah = 248.3 - P).
def t9(power):
    return FIT_INTERCEPT + FIT_SLOPE * power


def t20_adjusted(power):
    return EST20_100 * t9(power) / t9(100)


est_powers = [25, 50, 75, 100]
est_times = [t20_adjusted(p) for p in est_powers]
ax.plot(est_powers, est_times, "D--", color="tab:green", markersize=9,
        linewidth=2, label="20 Ah ESTIMADO (ajustado: capacidad + forma 9 Ah)")
for p, y in zip(est_powers, est_times):
    ax.annotate(f"{p} W\n{fmt_hm(y)}", (p, y),
                textcoords="offset points", xytext=(6, 8),
                fontsize=9, color="tab:green", fontweight="bold")

# Uncertainty band on the anchored 100 W point
ax.errorbar(100, EST20_100,
            yerr=[[EST20_100 - BAND_LO], [BAND_HI - EST20_100]],
            fmt="none", ecolor="tab:green", capsize=6, linewidth=1.5, alpha=0.7)

ax.set_xlabel("Potencia RF de salida (W)")
ax.set_ylabel("Tiempo (min)")
ax.set_title("FT-891 POTA: autonomía medida y estimación ajustada para 20 Ah")
ax.grid(True, linestyle=":", alpha=0.6)

# Secondary axis: FT-891 continuous-TX current draw (A) vs RF power
axb = ax.twinx()
tx_p = [p for p, _ in TX_CURRENT_A]
tx_i = [i for _, i in TX_CURRENT_A]
line_tx, = axb.plot(tx_p, tx_i, "^-", color="tab:purple", linewidth=2,
                    markersize=6, label="Consumo TX continuo (A) @13.8 V")
for p, i in TX_CURRENT_A:
    axb.annotate(f"{i} A", (p, i), textcoords="offset points",
                 xytext=(4, -10), fontsize=7, color="tab:purple")
axb.set_ylabel("Corriente TX (A)", color="tab:purple")
axb.tick_params(axis="y", labelcolor="tab:purple")
axb.set_ylim(0, max(tx_i) * 1.3)

# Combined legend from both axes
h1, l1 = ax.get_legend_handles_labels()
h2, l2 = axb.get_legend_handles_labels()
ax.legend(h1 + h2, l1 + l2, fontsize=8, loc="upper right")
fig.tight_layout()
fig.savefig("estimaciones_20ah.png", dpi=130)
print("Saved estimaciones_20ah.png")

# ============================================================================
# Chart 2: runtime vs capacity at 100 W (the anchored condition)
# ============================================================================
fig2, ax2 = plt.subplots(figsize=(9, 6))
caps = [c for c, _ in hundred_w]
times = [t for _, t in hundred_w]
ax2.plot(caps, times, "o", markersize=10, color="tab:red", label="Medido @100 W")
for c, t in hundred_w:
    ax2.annotate(f"{c} Ah / {t} min ({fmt_hm(t)})", (c, t),
                 textcoords="offset points", xytext=(8, -4), fontsize=9)

# Fit line through origin
xline = list(range(0, 41))
ax2.plot(xline, [K_100 * x for x in xline], "--", color="tab:blue",
         label=f"Ajuste t = {K_100:.2f} × Ah")

# 20 Ah estimate
ax2.errorbar(20, EST20_100, yerr=[[EST20_100 - BAND_LO], [BAND_HI - EST20_100]],
             fmt="D", color="tab:green", markersize=11, capsize=6, linewidth=2,
             label=f"20 Ah estimado: {fmt_hm(EST20_100)}")
ax2.annotate(f"20 Ah ≈ {round(EST20_100)} min ({fmt_hm(EST20_100)})",
             (20, EST20_100), textcoords="offset points", xytext=(8, 10),
             fontsize=9, color="tab:green", fontweight="bold")

ax2.set_xlabel("Capacidad (Ah)")
ax2.set_ylabel("Tiempo a 100 W (min)")
ax2.set_title("FT-891 POTA @100 W: autonomía vs capacidad y estimación 20 Ah")
ax2.grid(True, linestyle=":", alpha=0.6)
ax2.legend()
fig2.tight_layout()
fig2.savefig("estimacion_capacidad_100w.png", dpi=130)
print("Saved estimacion_capacidad_100w.png")

# ============================================================================
# Chart 3: estimation methods for 70 W / 20 Ah
# ============================================================================
m_linear = t20_optimistic(70)                       # optimistic power model
m_capacity = 75 * (20 / 4.5)                         # scale 4.5 Ah @ 70 W
m_energy = 6 * 60 + 29                               # constant-energy model
m_adjusted = EST20_100                               # capacity fit @100 W (drain-based)

methods = [
    ("Ajustado por capacidad\n(fit 100 W, drenaje ~cte.)", m_adjusted, "tab:green"),
    ("Escalado 4.5 Ah → 20 Ah", m_capacity, "tab:blue"),
    ("Energía constante", m_energy, "tab:orange"),
    ("Ref. optimista\n(modelo por potencia)", m_linear, "gray"),
]

fig3, ax3 = plt.subplots(figsize=(10, 6))
labels = [m[0] for m in methods]
values = [m[1] for m in methods]
colors = [m[2] for m in methods]
bars = ax3.bar(labels, values, color=colors, width=0.6)
for bar, v in zip(bars, values):
    ax3.annotate(f"{round(v)} min\n({fmt_hm(v)})",
                 (bar.get_x() + bar.get_width() / 2, v),
                 textcoords="offset points", xytext=(0, 6),
                 ha="center", fontsize=10, fontweight="bold")
ax3.set_ylabel("Tiempo estimado (min)")
ax3.set_title("Estimación de autonomía para 20 Ah (contexto FT-891 POTA)")
ax3.set_ylim(0, max(values) * 1.2)
ax3.grid(True, axis="y", linestyle=":", alpha=0.6)
fig3.tight_layout()
fig3.savefig("estimacion_70w_20ah.png", dpi=130)
print("Saved estimacion_70w_20ah.png")

# --- Console summary --------------------------------------------------------
print(f"\nAdjusted fit at 100 W: t = {K_100:.2f} min/Ah x Ah")
print(f"20 Ah @100 W adjusted estimate: {round(EST20_100)} min "
      f"({fmt_hm(EST20_100)}), band {round(BAND_LO)}-{round(BAND_HI)} min "
      f"({fmt_hm(BAND_LO)}-{fmt_hm(BAND_HI)})")
print("\n20 Ah adjusted estimates by power (capacity anchor + 9 Ah shape):")
for p in est_powers:
    va = t20_adjusted(p)
    vo = t20_optimistic(p)
    print(f"  - {p:>3} W: ADJUSTED {round(va)} min ({fmt_hm(va)}) | "
          f"OPTIMISTIC {round(vo)} min ({fmt_hm(vo)})")
print("\n20 Ah estimates by method (at 70 W where applicable):")
for name, v, _ in methods:
    print(f"  - {name.replace(chr(10), ' ')}: {round(v)} min ({fmt_hm(v)})")
