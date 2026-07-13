#!/usr/bin/env python3
"""Focused chart for the 20 Ah @ 75 W operating point.

Collects every estimation that can be derived from the existing FT-891 POTA
measurements (891.md / README.md) and compares them side by side for a single
operating point: 20 Ah battery, 75 W RF output.

Why 75 W is a good focus point: it is one of the few powers actually measured
across the reliable 9 Ah series (50/75/100 W), so a real anchor exists at
exactly this power (170 min @ 9 Ah).

Output: estimacion_75w_20ah_focus.png
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

FOCUS_P = 75      # RF output power (W)
CAP = 20          # target capacity (Ah)
I_RX = 2.0        # FT-891 nominal RX draw (A)

# FT-891 continuous-TX current curve (rf_W, A) at 13.8 V.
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


def fmt_hm(minutes):
    h, m = divmod(round(minutes), 60)
    return f"{h}h{m:02d}"


# --- Shared model constants (same as plot_estimaciones.py) ------------------
hundred_w = [(7, 56), (9, 150), (36, 430)]                 # (Ah, min) @100 W
K_100 = sum(c * t for c, t in hundred_w) / sum(c * c for c, t in hundred_w)
EST20_100 = K_100 * CAP                                    # 20 Ah @100 W anchor
FIT_INTERCEPT, FIT_SLOPE = 248.3, -1.0                     # 9 Ah linear fit
MEAS_9AH_75W = 170                                         # real 9 Ah @75 W

itx75 = i_tx(FOCUS_P)


def t9(power):
    return FIT_INTERCEPT + FIT_SLOPE * power


# --- Estimation methods for 20 Ah @ 75 W ------------------------------------
# name, minutes, color, short note
methods = [
    ("Medida 9 Ah @75 W\nescalada x20/9",
     MEAS_9AH_75W * CAP / 9, "tab:cyan",
     "real anchor at 75 W scaled by capacity"),
    ("OPTIMISTA\n(recta 9 Ah x cap.)",
     t9(FOCUS_P) * CAP / 9, "gray",
     "9 Ah linear fit scaled by capacity"),
    ("AJUSTADA\n(cap. @100 W + forma 9 Ah)",
     EST20_100 * t9(FOCUS_P) / t9(100), "tab:green",
     "capacity anchor + 9 Ah power shape (preferred)"),
    ("Corriente ciclo TX 10%",
     60 * CAP / (0.10 * itx75 + 0.90 * I_RX), "tab:blue",
     "physical current model, low duty"),
    ("Corriente ciclo TX 20%",
     60 * CAP / (0.20 * itx75 + 0.80 * I_RX), "tab:orange",
     "physical current model, typical duty"),
    ("Corriente ciclo TX 30%",
     60 * CAP / (0.30 * itx75 + 0.70 * I_RX), "tab:red",
     "physical current model, high duty"),
    ("Ancla capacidad @100 W\n(drenaje ~cte.)",
     EST20_100, "tab:brown",
     "capacity-only floor reference"),
]

# Sort by time so the chart reads as a spectrum of outcomes.
methods_sorted = sorted(methods, key=lambda m: m[1])
labels = [m[0] for m in methods_sorted]
values = [m[1] for m in methods_sorted]
colors = [m[2] for m in methods_sorted]

# Central estimate = median of the methods; band = min..max.
vals_only = sorted(values)
n = len(vals_only)
median = (vals_only[n // 2] if n % 2 else
          (vals_only[n // 2 - 1] + vals_only[n // 2]) / 2)
band_lo, band_hi = vals_only[0], vals_only[-1]

# ============================================================================
# Chart: horizontal bars, one per estimation method
# ============================================================================
fig, ax = plt.subplots(figsize=(11, 7))
ypos = range(len(labels))
bars = ax.barh(list(ypos), values, color=colors, height=0.62, zorder=3)
ax.set_yticks(list(ypos))
ax.set_yticklabels(labels, fontsize=9)
ax.invert_yaxis()  # shortest at top

for bar, v in zip(bars, values):
    ax.annotate(f"{round(v)} min  ({fmt_hm(v)})",
                (v, bar.get_y() + bar.get_height() / 2),
                textcoords="offset points", xytext=(6, 0),
                va="center", fontsize=9, fontweight="bold")

# Recommended band + median line.
ax.axvspan(band_lo, band_hi, color="tab:green", alpha=0.06, zorder=0)
ax.axvline(median, color="black", linestyle="--", linewidth=1.3, zorder=4,
           label=f"Mediana de métodos: {round(median)} min ({fmt_hm(median)})")

ax.set_xlabel("Tiempo estimado a 20 Ah / 75 W (min)")
ax.set_title(f"20 Ah @ {FOCUS_P} W — comparativa de estimaciones (FT-891 POTA)\n"
             f"Consumo TX informado a {FOCUS_P} W: {itx75:.1f} A "
             f"({itx75 * 13.8:.0f} W DC a 13.8 V)")
ax.grid(True, axis="x", linestyle=":", alpha=0.6, zorder=0)
ax.set_xlim(0, max(values) * 1.25)
ax.legend(loc="lower right", fontsize=9)

fig.tight_layout()
fig.savefig("estimacion_75w_20ah_focus.png", dpi=130)
print("Saved estimacion_75w_20ah_focus.png")

# --- Console summary --------------------------------------------------------
print(f"\n=== 20 Ah @ {FOCUS_P} W: estimation methods ===")
print(f"TX current @{FOCUS_P} W: {itx75:.1f} A "
      f"({itx75 * 13.8:.0f} W DC @13.8 V)\n")
for name, v, _, note in sorted(methods, key=lambda m: m[1]):
    label = name.replace(chr(10), " ")
    print(f"  {round(v):>4} min ({fmt_hm(v)})  <- {label}  [{note}]")
print(f"\n  Band (min..max): {round(band_lo)}-{round(band_hi)} min "
      f"({fmt_hm(band_lo)}-{fmt_hm(band_hi)})")
print(f"  Median across methods: {round(median)} min ({fmt_hm(median)})")
