# Battery Autonomy Estimation

Analysis of real runtime measurements as a function of RF output power (W) and battery
capacity (Ah), plus estimations for a 20 Ah battery.

## Measurement context

- All measurements are **real**, taken during **POTA** (Parks On The Air) activations
  **outdoors**.
- Radio used in every case: **Yaesu FT-891** (HF transceiver).
- **Continuous use** throughout each activation.
- Important: the **"Power" column is RF output power**, **not** the DC draw from the
  battery. Actual current draw depends on the **TX/RX duty cycle** and **mode** (SSB, CW,
  FT8…), not only on output watts. The FT-891 draws roughly ~2 A on RX and up to ~23 A on
  TX at 100 W output (13.8 V). This is why runtime is nearly flat across output-power
  settings: RF output is not the dominant drain factor. As a result, autonomy scales
  essentially with **capacity (Ah)**, and the capacity-based fit is the preferred
  estimator (see below).

## Measured data

| Power | Capacity | Time | min per Ah | Energy (P×t) | Wh per Ah |
|---|---|---|---|---|---|
| 10 W | 4.5 Ah | 97 min (1h37) | 21.56 | 16.2 Wh | 3.6 |
| 25 W | 4.5 Ah | 79 min (1h19) | 17.56 | 32.9 Wh | 7.3 |
| 50 W | 4.5 Ah | 75 min (1h15) | 16.67 | 62.5 Wh | 13.9 |
| 60 W | 4.5 Ah | 76 min (1h16) | 16.89 | 76 Wh | 16.9 |
| 70 W | 4.5 Ah | 75 min (1h15) | 16.67 | 87.5 Wh | 19.4 |
| 100 W | 7 Ah | 56 min (0h56) | 8.00 | 93.3 Wh | 13.3 |
| 50 W | 9 Ah | 200 min (3h20) | 22.22 | 166.7 Wh | 18.5 |
| 75 W | 9 Ah | 170 min (2h50) | 18.89 | 212.5 Wh | 23.6 |
| 100 W | 9 Ah | 150 min (2h30) | 16.67 | 250 Wh | 27.8 |
| 100 W | 36 Ah | 430 min (7h10) | 11.94 | 716.7 Wh | 19.9 |

## Reference: constant TX current draw (FT-891)

FT-891 current draw in **continuous TX** (reference data, at 13.8 V nominal). DC power is
computed as `P_DC = I × 13.8 V`.

| RF power | TX current | DC power (13.8 V) |
|---|---|---|
| 5 W | 5.7 A | 78.7 W |
| 10 W | 6.9 A | 95.2 W |
| 20 W | 8.3 A | 114.5 W |
| 40 W | 10.45 A | 144.2 W |
| 50 W | 11.5 A | 158.7 W |
| 60 W | 12.2 A | 168.4 W |
| 70 W | 12.9 A | 178.0 W |
| 80 W | 13.7 A | 189.1 W |
| 90 W | 14.4 A | 198.7 W |
| 100 W | 15.2 A | 209.8 W |

Note: this is TX current at 100% duty cycle. A real POTA activation mixes TX/RX (the
FT-891 draws roughly ~2 A on RX), so the average draw is considerably lower and depends on
mode and operating pace. This table bounds the maximum draw and helps infer the real duty
cycle by comparing against the measured runtimes.

## Observations

- **Correct direction within each battery:** higher power, shorter runtime.
  - 4.5 Ah: 10 W → 97 min, 25 W → 79 min, 50 W → 75 min, 60 W → 76 min, 70 W → 75 min (nearly flat).
  - 7 Ah: 100 W → 56 min.
  - 9 Ah: 50 W → 200 min, 75 W → 170 min, 100 W → 150 min.
  - 36 Ah: 100 W → 430 min.
- **Empirical model for the 9 Ah battery:** the three points fit almost perfectly on
  the line:

  **time (min) ≈ 250 − power (W)**

  - 50 W → 250 − 50 = 200 (exact)
  - 75 W → 250 − 75 = 175 (measured 170, off by 5 min)
  - 100 W → 250 − 100 = 150 (exact)

  This is a local linear approximation: it is not valid at the extremes (very low power
  would give far more time, and near 250 W it would tend to zero).

- **Underlying inconsistency:** the "Wh per Ah" column (which should be constant at the
  same voltage) ranges from 7.3 to 27.8, almost 4×. The 25 W measurement makes it worse:
  dropping from 60 W to 25 W (less than half the power) only adds 3 min (76 → 79), so the
  4.5 Ah battery delivers much less total energy at low power (32.9 Wh vs 76 Wh), the
  opposite of what is expected. Also, within each battery more total energy is delivered
  at higher power (32.9 → 76 → 87.5 Wh and 166.7 → 250 Wh), the opposite of real battery
  behaviour (Peukert effect). Conclusion: each measurement is plausible in isolation, but
  together they do not follow a single coherent physical model.

## Estimations for 20 Ah

### Adjusted estimate (capacity-based, preferred)

Because RF output power is not the main drain driver (continuous FT-891 use), autonomy
scales with capacity. The only condition measured across several capacities is **100 W
(7, 9, 36 Ah)**, so a fit through the origin is used:

**time (min) ≈ 12.08 × capacity (Ah)**   (at 100 W)

#### 20 Ah estimate by power: ADJUSTED vs OPTIMISTIC

- **ADJUSTED** = 100 W capacity anchor (`t = 12.08 × Ah` → 242 min at 20 Ah) scaled by
  the power-dependence shape of the 9 Ah series (`t ≈ 248.3 − P`). Preferred, drain-based.
- **OPTIMISTIC** = 9 Ah linear fit scaled by capacity, `(248.3 − P) × 2.22`. Upper bound,
  ignores the 100 W cross-capacity evidence.

| Power | ADJUSTED (20 Ah) | OPTIMISTIC (20 Ah) |
|---|---|---|
| 25 W | 364 min ≈ 6 h 04 min | 496 min ≈ 8 h 16 min |
| 50 W | 323 min ≈ 5 h 23 min | 441 min ≈ 7 h 21 min |
| 75 W | 282 min ≈ 4 h 42 min | 385 min ≈ 6 h 25 min |
| 100 W | 242 min ≈ 4 h 02 min | 330 min ≈ 5 h 30 min |

Uncertainty band on the adjusted 100 W anchor (per-point scaling to 20 Ah):
**160–333 min (2 h 40 – 5 h 33)**. The band is wide because the raw measurements disagree
(the 7 Ah point is short and the 9 Ah point is long relative to the 36 Ah anchor).

#### Focused case: 20 Ah @ 75 W

75 W is one of the few powers actually measured on the reliable 9 Ah series
(50/75/100 W), so a real anchor exists at exactly this power (170 min @ 9 Ah).
The FT-891 draws **13.3 A (~184 W DC at 13.8 V)** in continuous TX at 75 W.

Every estimate that can be derived from the existing data at 20 Ah / 75 W:

| Estimation | Time | Basis |
|---|---|---|
| Current model, TX duty 30% | 223 min (3h43) | Physical model, high TX pace |
| Capacity anchor @100 W (≈ constant drain) | 242 min (4h02) | Capacity-only floor reference |
| Current model, TX duty 20% | 282 min (4h42) | Physical model, typical POTA pace |
| **ADJUSTED (capacity @100 W + 9 Ah shape)** | **282 min (4h42)** | **Preferred** |
| Measured 9 Ah @75 W scaled ×20/9 | 378 min (6h18) | Real 75 W anchor scaled by capacity |
| Current model, TX duty 10% | 383 min (6h23) | Physical model, low TX pace |
| OPTIMISTIC (9 Ah fit × capacity) | 385 min (6h25) | Upper bound |

- Full band: **3h43 – 6h25**.
- Median across methods: **4h42**.
- **Recommended central value: ~4h42.** Two independent estimators converge
  there (the preferred ADJUSTED model and the physical current model at ~20% TX
  duty, a realistic POTA pace). The measured 9 Ah anchor scaled by capacity
  (6h18) and the optimistic bound (6h25) mark an achievable ceiling with a calm
  operating pace (~10% TX duty). The low end (3h43) corresponds to intense
  operation (30% TX duty).

### Estimation for 20 Ah by method

| Method | Time |
|---|---|
| Capacity-based fit @ 100 W (drain ≈ constant) — **preferred** | 242 min (4h02) |
| Capacity scaling (4.5 Ah → 20 Ah) | 333 min (5h33) |
| Constant-energy model | 389 min (6h29) |
| Power-based reference (optimistic) | 396 min (6h36) |

The spread across methods (4h02–6h36) reflects the underlying inconsistency of the raw
data, so these figures are first-order approximations only.

## Charts

Measured data plus the adjusted 20 Ah estimate (green dashed) and the optimistic reference
(grey dotted) on the left axis, and the FT-891 continuous-TX current draw (purple, in A)
on the right axis:

![Measured data and adjusted 20 Ah estimate](estimaciones_20ah.png)

Runtime vs capacity at 100 W (the anchored condition) with the capacity fit and 20 Ah
estimate:

![Runtime vs capacity at 100 W](estimacion_capacidad_100w.png)

Estimation methods compared for the 20 Ah case:

![20 Ah estimation methods](estimacion_70w_20ah.png)

Focused comparison of all estimation methods for the 20 Ah @ 75 W operating
point (sorted, with median line and full band):

![20 Ah @ 75 W estimation methods](estimacion_75w_20ah_focus.png)

## Reproducing the charts

The charts are generated with Python (matplotlib) inside a virtual environment:

```bash
python3 -m venv .venv
.venv/bin/pip install matplotlib
.venv/bin/python plot_estimaciones.py
.venv/bin/python plot_75w_focus.py
```

Outputs: `estimaciones_20ah.png`, `estimacion_capacidad_100w.png`,
`estimacion_70w_20ah.png`, and `estimacion_75w_20ah_focus.png` (20 Ah @ 75 W
focused comparison).

## Notes

- The capacity-based estimate at 100 W is the most defensible because it is the only
  operating condition measured across multiple capacities (7, 9, 36 Ah).
- Real autonomy is usually somewhat lower than theoretical due to discharge efficiency,
  cable/connector losses, cold outdoor temperatures, and the discharge-rate (Peukert)
  effect.
