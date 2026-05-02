---
name: performing-eda
description: Performs exploratory data analysis (EDA) on marketing mix and campaign datasets containing channel spends, impressions, GRP ratings, and macroeconomic factors. Use this skill whenever the user wants to explore, summarize, or visualize campaign performance data — even if they just say "look at the data", "what's in this file", or "give me an overview". Also trigger for requests about YoY trends, channel correlations, spend patterns, or data quality checks on time-series marketing data.
---

# Exploratory Data Analysis (EDA)

Exploratory analysis toolkit for marketing mix datasets. Produces statistical summaries, anomaly flags, and visualizations to uncover patterns, distributions, and correlations between marketing channels and a target KPI.

## Input Requirements

Expects data in CSV or Excel format. The date column and a numeric target column (e.g. sales, revenue) are required. All other columns are optional but recognized by convention:

- `date`: campaign week start date
- `<target>`: the KPI to analyze (e.g. `sales`, `revenue`)
- `<channel>_spends`: marketing spend per channel (e.g. `tv_spends`, `facebook_spends`)
- `<channel>_clicks`: number of clicks
- `<channel>_views`: number of views
- `<channel>_grp`: GRP ratings
- macroeconomic/external factors: `inflation`, `rainfall`, `temperature`, etc.

Before running scripts, identify the target column and date column by inspecting the file or asking the user.

## Workflow

**Step 1: Summarize the data**

Read `references/statistics-interpretation.md` before interpreting the outputs of this step.

```bash
python scripts/summarize_data.py \
    --input data.csv \
    --target-col <target> \
    --output-dir results/
```

Computes descriptive statistics for all columns and flags anomalies. Outputs:
- `results/summary.json` — machine-readable stats per column
- `results/summary.txt` — human-readable report (mean, std, nulls, etc.)
- `results/anomalies.json` — high-null columns, zero-variance columns, outlier rows

**Step 2: Generate visualizations**

Read `references/plot-creation-guide.md` to understand which plots will be created and among which variables. Read `references/plot-formatting-guide.md` for formatting standards.

```bash
python scripts/generate_plots.py \
    --input data.csv \
    --target-col <target> \
    --date-col <date_column> \
    --macro-cols <comma_separated_macro_cols> \
    --output-dir results/plots/
```

Omit `--macro-cols` if there are no macroeconomic columns in the data.

**Step 3: Report findings to user**

Summarize from `results/summary.txt` and the generated plots. Address:
- **Data quality**: any high-null columns or outlier rows from `anomalies.json`?
- **YoY growth**: how is the target variable trending year-over-year? (yearly aggregation bar chart)
- **Channel correlations**: which spend channels move most closely with the target?
- **Macro factors**: do any external factors (inflation, weather) correlate with the target?

## Script Options

| Option             | Description                                               | Required |
|--------------------|-----------------------------------------------------------|----------|
| `--input PATH`     | Path to input CSV or Excel file                           | Yes      |
| `--target-col`     | Target column name for bivariate analysis                 | Yes      |
| `--date-col`       | Date column name (`generate_plots.py` only)               | Yes*     |
| `--macro-cols`     | Comma-separated macroeconomic column names (`generate_plots.py` only) | No |
| `--output-dir`     | Output directory (default: `results/`)                    | No       |

*Required for `generate_plots.py`; not used by `summarize_data.py`.

## Output Files

```
results/
├── summary.json
├── summary.txt
├── anomalies.json
└── plots/
    ├── yearly_aggregation_<target>.png
    ├── linechart_<channel>_spends_vs_<target>.png   (one per spend channel)
    └── linechart_<macro_col>_vs_<target>.png         (one per macro column)
```

## Dependencies

`pandas`, `numpy`, `matplotlib`, `seaborn`, `scipy`
