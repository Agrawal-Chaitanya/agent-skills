"""
summarize_data.py

Computes descriptive statistics for a dataset and detects anomalies.

Outputs:
  summary.json   - machine-readable stats per column
  summary.txt    - human-readable summary report
  anomalies.json - rows/columns flagged as anomalous

Usage:
    python scripts/summarize_data.py \
        --input data.csv \
        --target-col sales \
        --output-dir results/
"""

import argparse
import json
import os
from typing import Optional

import pandas as pd


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def load_data(input_path: str) -> pd.DataFrame:
    if input_path.endswith(".csv"):
        return pd.read_csv(input_path)
    elif input_path.endswith((".xlsx", ".xls")):
        return pd.read_excel(input_path)
    else:
        raise ValueError(f"Unsupported file format: {input_path}")


def ensure_output_dir(output_dir: str) -> None:
    os.makedirs(output_dir, exist_ok=True)


# ---------------------------------------------------------------------------
# Summary stats
# ---------------------------------------------------------------------------

def compute_summary(df: pd.DataFrame) -> dict:
    summary = {}
    for col in df.columns:
        col_info = {
            "dtype": str(df[col].dtype),
            "count": int(df[col].count()),
            "null_count": int(df[col].isnull().sum()),
            "null_pct": round(df[col].isnull().mean() * 100, 2),
        }
        if pd.api.types.is_numeric_dtype(df[col]):
            col_info.update({
                "mean":   round(float(df[col].mean()), 4),
                "std":    round(float(df[col].std()), 4),
                "min":    round(float(df[col].min()), 4),
                "p25":    round(float(df[col].quantile(0.25)), 4),
                "median": round(float(df[col].median()), 4),
                "p75":    round(float(df[col].quantile(0.75)), 4),
                "max":    round(float(df[col].max()), 4),
                "skew":   round(float(df[col].skew()), 4),
            })
        else:
            n_unique = int(df[col].nunique())
            col_info.update({
                "n_unique":   n_unique,
                "top_values": df[col].value_counts().head(5).to_dict(),
            })
        summary[col] = col_info
    return summary


def format_summary_txt(summary: dict, df: pd.DataFrame, target_col: Optional[str]) -> str:
    lines = []
    lines.append("=" * 60)
    lines.append("DATASET SUMMARY")
    lines.append("=" * 60)
    lines.append(f"Rows    : {len(df):,}")
    lines.append(f"Columns : {len(df.columns)}")
    if target_col:
        lines.append(f"Target  : {target_col}")
    lines.append("")

    # Missing values overview
    nulls = {col: info["null_count"] for col, info in summary.items() if info["null_count"] > 0}
    if nulls:
        lines.append("MISSING VALUES")
        lines.append("-" * 40)
        for col, n in sorted(nulls.items(), key=lambda x: -x[1]):
            pct = summary[col]["null_pct"]
            lines.append(f"  {col:<30} {n:>6,}  ({pct:.1f}%)")
        lines.append("")

    # Numeric columns
    numeric_cols = [c for c, info in summary.items() if "mean" in info]
    if numeric_cols:
        lines.append("NUMERIC COLUMNS")
        lines.append("-" * 40)
        header = f"  {'Column':<28} {'Mean':>12} {'Std':>12} {'Min':>12} {'Median':>12} {'Max':>12}"
        lines.append(header)
        lines.append("  " + "-" * (len(header) - 2))
        for col in numeric_cols:
            info = summary[col]
            lines.append(
                f"  {col:<28} {info['mean']:>12,.2f} {info['std']:>12,.2f} "
                f"{info['min']:>12,.2f} {info['median']:>12,.2f} {info['max']:>12,.2f}"
            )
        lines.append("")

    # Categorical columns
    cat_cols = [c for c, info in summary.items() if "n_unique" in info]
    if cat_cols:
        lines.append("CATEGORICAL COLUMNS")
        lines.append("-" * 40)
        for col in cat_cols:
            info = summary[col]
            lines.append(f"  {col}: {info['n_unique']} unique values")
        lines.append("")

    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Anomaly detection
# ---------------------------------------------------------------------------

def detect_anomalies(df: pd.DataFrame, summary: dict) -> dict:
    anomalies = {"high_null_columns": [], "outlier_rows": [], "constant_columns": []}

    # Columns with >30% nulls
    for col, info in summary.items():
        if info["null_pct"] > 30:
            anomalies["high_null_columns"].append({"column": col, "null_pct": info["null_pct"]})

    # Columns with zero variance
    for col, info in summary.items():
        if "std" in info and info["std"] == 0:
            anomalies["constant_columns"].append(col)

    # Rows with outliers via IQR on numeric columns
    numeric_cols = [c for c, info in summary.items() if "mean" in info]
    outlier_mask = pd.Series(False, index=df.index)
    for col in numeric_cols:
        q1, q3 = summary[col]["p25"], summary[col]["p75"]
        iqr = q3 - q1
        if iqr > 0:
            lower, upper = q1 - 3 * iqr, q3 + 3 * iqr
            outlier_mask |= (df[col] < lower) | (df[col] > upper)

    outlier_indices = df.index[outlier_mask].tolist()
    if outlier_indices:
        anomalies["outlier_rows"] = [
            {"row_index": int(i), "values": {c: df.loc[i, c] for c in numeric_cols if not pd.isna(df.loc[i, c])}}
            for i in outlier_indices[:50]  # cap at 50 rows
        ]

    return anomalies


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def parse_args():
    parser = argparse.ArgumentParser(description="Summarize dataset statistics.")
    parser.add_argument("--input",       required=True,   help="Path to input CSV or Excel file")
    parser.add_argument("--target-col",  default=None,    help="Target column name (optional)")
    parser.add_argument("--output-dir",  default="results/", help="Output directory")
    return parser.parse_args()


def main():
    args = parse_args()

    df = load_data(args.input)
    ensure_output_dir(args.output_dir)

    print(f"Loaded {len(df):,} rows × {len(df.columns)} columns from {args.input}")

    summary = compute_summary(df)
    anomalies = detect_anomalies(df, summary)

    # Write summary.json
    summary_json_path = os.path.join(args.output_dir, "summary.json")
    with open(summary_json_path, "w") as f:
        json.dump(summary, f, indent=2, default=str)
    print(f"Saved: {summary_json_path}")

    # Write summary.txt
    summary_txt = format_summary_txt(summary, df, args.target_col)
    summary_txt_path = os.path.join(args.output_dir, "summary.txt")
    with open(summary_txt_path, "w") as f:
        f.write(summary_txt)
    print(f"Saved: {summary_txt_path}")

    # Write anomalies.json
    anomalies_path = os.path.join(args.output_dir, "anomalies.json")
    with open(anomalies_path, "w") as f:
        json.dump(anomalies, f, indent=2, default=str)
    print(f"Saved: {anomalies_path}")

    print("\nSummary complete.")


if __name__ == "__main__":
    main()
