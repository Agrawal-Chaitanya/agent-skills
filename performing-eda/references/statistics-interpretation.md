# Statistics Interpretation Guide

Use this guide when reading `summary.json` / `summary.txt` to form meaningful observations for the user.

---

## Descriptive Statistics

| Statistic | What to look for |
|-----------|-----------------|
| **mean vs median** | Large gap (>20%) signals right- or left-skew — usually caused by outliers or seasonal spikes |
| **std / mean** (CV) | CV > 1 means the variable is highly volatile relative to its average — worth flagging |
| **skew** | >1 or <-1 is notable. Positive skew = long right tail (a few very large values). Negative = long left tail |
| **min / max** | Extreme min/max relative to p25–p75 range indicate outliers. Negative values in spend/count columns are almost always data errors |
| **p25, p75 (IQR)** | IQR = p75 − p25. Values beyond 1.5× IQR are mild outliers; beyond 3× IQR are extreme outliers |

---

## Missing Values

| null_pct | Interpretation |
|----------|----------------|
| 0% | Complete data |
| 1–5% | Minor, likely safe to impute or drop |
| 5–30% | Moderate — investigate whether missingness is random or systematic (e.g., missing only for certain channels or date ranges) |
| >30% | High — column may be unreliable; flag to user before using in modelling |

---

## Anomaly Flags (`anomalies.json`)

### `high_null_columns`
Columns with >30% missing values. These should be discussed with the user before including in any downstream analysis.

### `constant_columns`
Columns where std = 0 — the value never changes. These carry no information for modelling (zero variance) and should typically be dropped.

### `outlier_rows`
Rows where at least one numeric column falls beyond 3× IQR from the median. These rows may be:
- Genuine extreme events (e.g., a one-time promotional spike)
- Data entry errors
- Always show these to the user before excluding them

---

## Marketing Mix Context

For marketing channel data, pay particular attention to:

- **Zero-spend weeks**: `_spends` columns with min = 0 indicate channels that went dark. Check whether this aligns with campaign calendars.
- **Click-through anomalies**: If `_clicks` is high but `_spends` is low (or zero), this can indicate organic/earned traffic being mislabelled as paid.
- **GRP outliers**: TV GRP ratings vary seasonally. A spike in GRP without a corresponding sales lift is worth noting.
- **Target column YoY growth**: Compare yearly totals in `summary.txt`. Healthy CPG brands typically grow 2–5% YoY; anything above 15% or below -5% warrants investigation.
