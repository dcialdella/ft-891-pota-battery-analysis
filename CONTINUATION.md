# Continuation notes

Quick handoff to resume the FT-891 POTA battery-autonomy analysis another day.

## Current state

- Source docs: `README.md` (English, canonical) and `891.md` (Spanish twin), kept in sync.
- All measured data and the 20 Ah estimations live in both docs.
- Charts are reproducible from the `.venv` (matplotlib 3.11.0).

## Scripts

| Script | Output | Purpose |
|---|---|---|
| `analyze.py` | console | Consistency check of raw measurements (flags anomalies). |
| `analyze_duty.py` | console | Infers TX duty cycle per measurement; current-based 20 Ah model. |
| `plot_estimaciones.py` | `estimaciones_20ah.png`, `estimacion_capacidad_100w.png`, `estimacion_70w_20ah.png` | Main charts: measured data + adjusted 20 Ah estimate. |
| `plot_analisis.py` | `analisis_consumo.png` | Duty-cycle analysis + current-based 20 Ah model. |
| `plot_75w.py` | `estimacion_75w_20ah.png` | 20 Ah estimation lines, focus 75 W (line chart). |
| `plot_75w_focus.py` | `estimacion_75w_20ah_focus.png` | 20 Ah @ 75 W focused bar comparison (latest work). |

## Reproduce everything

```bash
python3 -m venv .venv
.venv/bin/pip install matplotlib
.venv/bin/python plot_estimaciones.py
.venv/bin/python plot_75w_focus.py
```

## Latest result: 20 Ah @ 75 W

- Recommended central value: **~4h42** (ADJUSTED model and current model at ~20% TX duty agree).
- Full band across methods: **3h43 – 6h25**; median **4h42**.
- TX draw at 75 W: 13.3 A (~184 W DC at 13.8 V).

## Open follow-ups (not done yet)

- Optionally add TX duty 15% and 25% lines to the focused chart.
- Consider adding more measured points at other capacities to tighten the band
  (the raw data does not fit a single coherent physical model yet).
- Nothing is committed to git; no branch/PR created.
