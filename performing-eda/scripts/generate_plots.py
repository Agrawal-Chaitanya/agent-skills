"""
generate_plots.py

Generates EDA plots for:
  1. Yearly aggregation of target column (vertical bar chart)
  2. Channel spends vs target column over time (dual-axis line chart)
  3. Macroeconomic factors vs target column over time (dual-axis line chart)

Usage:
    python scripts/generate_plots.py \
        --input data.csv \
        --target-col sales \
        --date-col date \
        --macro-cols gdp,inflation,unemployment \
        --output-dir results/plots/
"""

import argparse
import os
import pandas as pd
import matplotlib.pyplot as plt


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def load_data(input_path: str) -> pd.DataFrame:
    if input_path.endswith(".csv"):
        df = pd.read_csv(input_path)
    elif input_path.endswith((".xlsx", ".xls")):
        df = pd.read_excel(input_path)
    else:
        raise ValueError(f"Unsupported file format: {input_path}")
    return df


def ensure_output_dir(output_dir: str) -> None:
    os.makedirs(output_dir, exist_ok=True)


def apply_base_style(ax, title: str, xlabel: str, ylabel: str) -> None:
    """Apply consistent base formatting to any axes object."""
    ax.set_title(title, fontsize=14, fontweight="bold", pad=12)
    ax.set_xlabel(xlabel, fontsize=12)
    ax.set_ylabel(ylabel, fontsize=12)
    ax.tick_params(axis="both", labelsize=10)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)


# ---------------------------------------------------------------------------
# Plot 1: Yearly Aggregation — Vertical Bar Chart
# ---------------------------------------------------------------------------

def plot_yearly_aggregation(
    df: pd.DataFrame,
    target_col: str,
    date_col: str,
    output_dir: str,
) -> None:
    """
    Aggregates target column by year and plots a vertical bar chart.
    """
    df = df.copy()
    df[date_col] = pd.to_datetime(df[date_col])
    df["year"] = df[date_col].dt.year

    yearly = df.groupby("year")[target_col].sum().reset_index()

    fig, ax = plt.subplots(figsize=(10, 6))

    bars = ax.bar(
        yearly["year"].astype(str),
        yearly[target_col],
        color="steelblue",
        edgecolor="white",
        width=0.6,
    )

    # Add value labels on top of each bar
    for bar in bars:
        height = bar.get_height()
        ax.annotate(
            f"{height:,.0f}",
            xy=(bar.get_x() + bar.get_width() / 2, height),
            xytext=(0, 6),
            textcoords="offset points",
            ha="center",
            va="bottom",
            fontsize=9,
        )

    apply_base_style(
        ax,
        title=f"Yearly Aggregation of {target_col}",
        xlabel="Year",
        ylabel=target_col,
    )

    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()

    output_path = os.path.join(output_dir, f"yearly_aggregation_{target_col}.png")
    plt.savefig(output_path, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"Saved: {output_path}")


# ---------------------------------------------------------------------------
# Plot 2: Channel Spends vs Target — Dual-Axis Line Chart
# ---------------------------------------------------------------------------

def plot_channel_spends(
    df: pd.DataFrame,
    target_col: str,
    date_col: str,
    output_dir: str,
) -> None:
    """
    For each column matching *_spends, creates a dual-axis line chart:
      - Primary axis (left):  target column
      - Secondary axis (right): spend channel
      - X axis: date column
    """
    df = df.copy()
    df[date_col] = pd.to_datetime(df[date_col])
    df = df.sort_values(date_col)

    spend_cols = [col for col in df.columns if col.endswith("_spends")]

    if not spend_cols:
        print("No *_spends columns found. Skipping channel spend plots.")
        return

    for spend_col in spend_cols:
        fig, ax1 = plt.subplots(figsize=(12, 6))

        # Primary axis — target column
        color_target = "steelblue"
        ax1.plot(df[date_col], df[target_col], color=color_target, linewidth=2, label=target_col)
        ax1.tick_params(axis="y", labelcolor=color_target)
        apply_base_style(ax1, title=f"{target_col} vs {spend_col} Over Time", xlabel="Date", ylabel=target_col)
        ax1.spines["right"].set_visible(True)  # restore: twinx() secondary axis attaches here
        ax1.yaxis.label.set_color(color_target)
        ax1.tick_params(axis="x", rotation=45)

        # Secondary axis — spend column
        color_spend = "#e07b39"
        ax2 = ax1.twinx()
        ax2.plot(df[date_col], df[spend_col], color=color_spend, linewidth=2, linestyle="--", label=spend_col)
        ax2.set_ylabel(spend_col, fontsize=12, color=color_spend)
        ax2.tick_params(axis="y", labelcolor=color_spend, labelsize=10)
        ax2.spines["top"].set_visible(False)

        # Combined legend
        lines1, labels1 = ax1.get_legend_handles_labels()
        lines2, labels2 = ax2.get_legend_handles_labels()
        ax1.legend(lines1 + lines2, labels1 + labels2, loc="upper left", fontsize=10)

        plt.tight_layout()

        output_path = os.path.join(
            output_dir,
            f"linechart_{spend_col}_vs_{target_col}.png",
        )
        plt.savefig(output_path, dpi=150, bbox_inches="tight")
        plt.close()
        print(f"Saved: {output_path}")


# ---------------------------------------------------------------------------
# Plot 3: Macroeconomic Factors vs Target — Dual-Axis Line Chart
# ---------------------------------------------------------------------------

def plot_macro_factors(
    df: pd.DataFrame,
    target_col: str,
    date_col: str,
    macro_cols: list,
    output_dir: str,
) -> None:
    """
    For each macroeconomic factor column, creates a dual-axis line chart:
      - Primary axis (left):  target column
      - Secondary axis (right): macroeconomic factor
      - X axis: date column
    """
    df = df.copy()
    df[date_col] = pd.to_datetime(df[date_col])
    df = df.sort_values(date_col)

    missing = [col for col in macro_cols if col not in df.columns]
    if missing:
        print(f"Warning: These macro columns not found in data: {missing}")
        macro_cols = [col for col in macro_cols if col in df.columns]

    if not macro_cols:
        print("No valid macroeconomic columns found. Skipping macro plots.")
        return

    for macro_col in macro_cols:
        fig, ax1 = plt.subplots(figsize=(12, 6))

        # Primary axis — target column
        color_target = "steelblue"
        ax1.plot(df[date_col], df[target_col], color=color_target, linewidth=2, label=target_col)
        ax1.tick_params(axis="y", labelcolor=color_target)
        apply_base_style(ax1, title=f"{target_col} vs {macro_col} Over Time", xlabel="Date", ylabel=target_col)
        ax1.spines["right"].set_visible(True)  # restore: twinx() secondary axis attaches here
        ax1.yaxis.label.set_color(color_target)
        ax1.tick_params(axis="x", rotation=45)

        # Secondary axis — macro factor
        color_macro = "#2ecc71"
        ax2 = ax1.twinx()
        ax2.plot(df[date_col], df[macro_col], color=color_macro, linewidth=2, linestyle="--", label=macro_col)
        ax2.set_ylabel(macro_col, fontsize=12, color=color_macro)
        ax2.tick_params(axis="y", labelcolor=color_macro, labelsize=10)
        ax2.spines["top"].set_visible(False)

        # Combined legend
        lines1, labels1 = ax1.get_legend_handles_labels()
        lines2, labels2 = ax2.get_legend_handles_labels()
        ax1.legend(lines1 + lines2, labels1 + labels2, loc="upper left", fontsize=10)

        plt.tight_layout()

        output_path = os.path.join(
            output_dir,
            f"linechart_{macro_col}_vs_{target_col}.png",
        )
        plt.savefig(output_path, dpi=150, bbox_inches="tight")
        plt.close()
        print(f"Saved: {output_path}")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def parse_args():
    parser = argparse.ArgumentParser(description="Generate EDA plots.")
    parser.add_argument("--input",       required=True,  help="Path to input CSV or Excel file")
    parser.add_argument("--target-col",  required=True,  help="Target column name")
    parser.add_argument("--date-col",    required=True,  help="Date column name")
    parser.add_argument("--macro-cols",  default="",     help="Comma-separated macroeconomic column names")
    parser.add_argument("--output-dir",  default="results/plots/", help="Output directory for plots")
    return parser.parse_args()


def main():
    args = parse_args()

    df = load_data(args.input)
    ensure_output_dir(args.output_dir)

    macro_cols = [c.strip() for c in args.macro_cols.split(",") if c.strip()]

    print("\n--- Yearly Aggregation Bar Chart ---")
    plot_yearly_aggregation(df, args.target_col, args.date_col, args.output_dir)

    print("\n--- Channel Spend Line Charts ---")
    plot_channel_spends(df, args.target_col, args.date_col, args.output_dir)

    print("\n--- Macroeconomic Factor Line Charts ---")
    if macro_cols:
        plot_macro_factors(df, args.target_col, args.date_col, macro_cols, args.output_dir)
    else:
        print("No --macro-cols provided. Skipping macro plots.")

    print("\nAll plots generated successfully.")


if __name__ == "__main__":
    main()