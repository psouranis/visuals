---
title: Distributions and uncertainty
sidebar_label: Distributions
---

# Distributions and uncertainty

Distribution charts live in `visuals_kit.distributions` and are re-exported at
the top level:

```python
from visuals_kit import histogram, boxplot, violin, ecdf, qq_plot, forest_plot
```

## Histograms with KDE

Pass `values` for one sample or `series` for several overlaid samples.

```python
fig.add(
    histogram(
        series=[
            {"name": "Model A", "values": sample_a, "color": "#ccc0fc"},
            {"name": "Model B", "values": sample_b, "color": "#9fc6ff"},
        ],
        bins=24,
        x_label="residual",
        y_label="density",
    )
)
```

![Histogram with KDE overlays](/img/histogram-example.png)

Options include `bins` (int or explicit edges), `kde=True`, `density=True`,
`x_range`, `y_range`, `x_format`, `y_format`, `bandwidth`, `show_legend`,
`grid` and `colors`. With `density=True` (default), bars and KDE curves use the
same probability density scale.

## Box plots and violins

Both take a dictionary of groups or a list of value lists, and place groups
side by side.

```python
boxplot(groups, y_label="score", show_outliers=True)
violin(groups, y_label="score", show_box=True, bandwidth=None)
```

![Box plot and violin plot panels](/img/box-violin-example.png)

`boxplot` shows quartiles, median, 1.5 IQR whiskers and outliers. `violin`
draws Gaussian KDE outlines with an optional inner box and median dot.

## ECDF

```python
fig.add(
    ecdf(
        series=[
            {"name": "Pruned", "values": pruned, "color": "#ccc0fc"},
            {"name": "Quantized", "values": quantized, "color": "#f0b9a8"},
        ],
        x_label="score",
    )
)
```

The y axis is formatted as a percentage by default. Override `y_format` for a
different scale.

## QQ plot

```python
qq_plot(values, reference="normal")
qq_plot(values, reference="uniform")
```

`reference` can also be a callable that maps a probability in `(0, 1)` to a
theoretical quantile. The plot includes a fitted quartile reference line.

![ECDF and QQ plot panels](/img/ecdf-qq-example.png)

## Forest plot

```python
forest_plot(
    labels,
    estimates,
    lower=lower_bounds,
    upper=upper_bounds,
    value_format="{:.2f}",
    highlight=["Combined"],
    x_label="difference from baseline",
)
```

The dashed reference line sits at `0` by default (`reference=` changes it).
Rows are ordered top to bottom; the height is calculated automatically unless
`height` is passed.

![Forest plot example](/img/forest-example.png)

## Error bars and whiskers

`line_chart` supports `yerr` and `xerr` directly on every series:

```python
line_chart(
    [
        {
            "name": "Measurement",
            "x": xs,
            "y": ys,
            "yerr": [0.1, 0.2, 0.15, 0.08],
            "markers": True,
        }
    ]
)
```

`yerr` and `xerr` accept a single number, a list of symmetric errors, or a
`(lower_errors, upper_errors)` pair for asymmetric intervals. They work with
plain line series, scatter markers and `scatter_chart`.
