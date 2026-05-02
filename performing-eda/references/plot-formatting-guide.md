# Plot Formatting Guide

Use this guide when generating plots to ensure all visualizations are
consistent, readable, and presentation-ready.

## General Formatting Standards

| Property        | Recommended Value                        |
|-----------------|------------------------------------------|
| Figure size     | (10, 6) for single plots                 |
| DPI             | 150 for screen; 300 for reports          |
| Font family     | sans-serif (e.g. DejaVu Sans)            |
| Title font size | 14                                       |
| Axis label size | 12                                       |
| Tick label size | 10                                       |
| Legend size     | 10                                       |
| Color palette   | `seaborn.colorblind` (accessibility-safe)|

---

## Titles and Labels

- Every plot **must** have a descriptive title
- Title format: `"Distribution of {column_name}"` or
  `"{col_A} vs {col_B}"`
- X and Y axes must always be labeled with column name + unit if known
- Rotate x-axis tick labels by 45° when category names are long

---

## Color Guidelines

| Plot Type         | Recommended Color Approach                        |
|-------------------|---------------------------------------------------|
| Single variable   | Single neutral color (e.g. `steelblue`)           |
| Grouped/category  | `seaborn.colorblind` palette                      |
| Correlation heatmap | `coolwarm` or `RdBu_r` diverging palette        |
| Outlier highlight | Red (`#e74c3c`) to draw attention                 |
| Missing values    | Grey (`#bdc3c7`) to indicate absence of data      |

- Never use red and green together — not colorblind friendly
- Limit to 6 distinct colors max in a single plot

---

## Plot-Specific Formatting

### Histogram
- Set `bins=30` as default; adjust based on data size
- Add KDE overlay line in darker shade of same color
- Add vertical lines for mean (dashed) and median (dotted)
- Label mean and median lines in legend

### Boxplot
- Orient horizontally when there are 5+ categories
- Use `flierprops` to style outlier dots as small, semi-transparent
- Add jittered data points overlay for small datasets (n < 100)

### Correlation Heatmap
- Always annotate cells with correlation values (2 decimal places)
- Mask upper triangle to avoid redundancy
- Center colormap at 0 using `vmin=-1, vmax=1`
- Figure size: (12, 10) for datasets with 10+ columns

### Scatter Plot
- Use `alpha=0.5` for transparency when points overlap
- Add a regression line (`regplot`) when target column is specified
- Highlight outlier points in red with a separate legend entry

### Bar Chart
- Sort bars by value (descending) unless order is meaningful
- Add value labels on top of each bar
- Use horizontal bars when category names are longer than 8 characters

---

## Layout and Saving

- Always call `plt.tight_layout()` before saving
- Save in PNG format at specified DPI
- File naming: `{plot_type}_{column_name}.png`
  (e.g. `histogram_age.png`, `boxplot_income.png`)
- Never display plots interactively (`plt.show()`) — always save to file

---

## Accessibility Checklist

Before saving any plot, verify:
- [ ] Title is present and descriptive
- [ ] Both axes are labeled
- [ ] Colorblind-safe palette is used
- [ ] Font sizes are readable at thumbnail size
- [ ] Legend is present when multiple series are shown