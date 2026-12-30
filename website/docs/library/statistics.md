---
title: Statistical plots and evaluation
sidebar_label: Statistics and evaluation
---

# Statistical plots and evaluation

```python
from visuals_kit import (
    scatter_chart,
    residual_plot,
    predicted_vs_actual,
    roc_curve,
    precision_recall_curve,
    calibration_curve,
    confusion_matrix,
)
```

## Scatter plot with regression

`scatter_chart` draws points with optional error bars and adds an OLS line with
a 95% confidence band by default.

```python
fig.add(
    scatter_chart(
        xs,
        ys,
        name="Samples",
        yerr=yerr,
        fit_label="Regression line",
        x_label="x",
        y_label="y",
    )
)
```

![Scatter plot with error bars and fit band](/img/scatter-fit-example.png)

For multiple groups pass `series=[{"name", "x", "y", "yerr", "xerr",
"color"}, ...]` and set `fit=False` when you only want points. Use
`fit_color`, `show_ci=False`, `confidence=` or `band_opacity=` to tune the fit.

## Residuals and predicted vs actual

```python
residual_plot(x, y, y_pred=pred, x_label="x", y_label="residual")
predicted_vs_actual(y_true, y_pred)
```

![Residual and predicted vs actual panels](/img/residual-predicted-example.png)

If `y_pred` is omitted, `residual_plot` performs a linear fit on `x` and `y`
and plots the residuals around a dashed zero line. `predicted_vs_actual` adds
the dashed ideal `y = x` reference line and uses equal axis ranges.

## ROC and precision-recall curves

```python
classifier_series = [
    {"name": "Model A", "y_true": y_true, "scores": scores_a, "color": "#ccc0fc"},
    {"name": "Model B", "y_true": y_true, "scores": scores_b, "color": "#9fc6ff"},
]
roc_curve(series=classifier_series)
precision_recall_curve(series=classifier_series)
```

Both accept either `y_true` + `scores` for a single model or `series=` for a
list of models. The legend shows AUC for ROC and average precision for PR.
A dashed chance or baseline line is included.

![ROC and precision-recall panels](/img/classifier-curves-example.png)

## Calibration curve

```python
calibration_curve(y_true, probs, bins=8)
```

Bins predicted probabilities and plots mean predicted probability against the
fraction of positives. The legend includes expected calibration error (ECE) and
the dashed diagonal is perfect calibration.

## Confusion matrix

```python
confusion_matrix(
    y_true,
    y_pred,
    labels=["cat", "dog", "bird"],
    normalize=False,
    cell_w=92,
    cell_h=58,
)
```

Pass `labels` to fix class order, `normalize=True` for row percentages, or
`matrix=...` if you already have a count matrix. It uses the heatmap component,
so options such as `min_value`, `max_value` and `show_colorbar` are available.

![Confusion matrix and calibration panels](/img/confusion-calibration-example.png)
