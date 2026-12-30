#!/usr/bin/env python3
"""Statistical examples: scatter fits, residuals, ROC, PR, calibration and confusion."""

import math
import random

from visuals_kit import (
    Figure,
    calibration_curve,
    confusion_matrix,
    panel,
    precision_recall_curve,
    predicted_vs_actual,
    residual_plot,
    roc_curve,
    row,
    scatter_chart,
)

random.seed(11)

# Scatter plot with linear fit and confidence band.
xs = [i / 19 for i in range(20)]
ys = [1.5 + 2.3 * x + 0.28 * math.sin(i * 1.4) for i, x in enumerate(xs)]
yerr = [0.08 + 0.03 * (i % 3) for i in range(len(xs))]
fig = Figure(
    width=1200,
    height=600,
    title="Scatter with linear fit",
    subtitle="Points carry small error bars; shaded band is the 95% confidence band",
    out="scatter-fit-example.png",
)
fig.add(
    scatter_chart(
        xs,
        ys,
        name="Samples",
        yerr=yerr,
        fit_label="Regression line",
        x_label="x",
        y_label="y",
        width=1120,
        height=440,
    )
)
if __name__ == "__main__":
    print(fig.save())

# Residual and predicted-vs-actual panels.
slope = 2.3
intercept = 1.5
pred = [intercept + slope * x for x in xs]
actual = pred
pred_noisy = [p + 0.18 * math.sin(i * 2.1) for i, p in enumerate(pred)]
fig = Figure(
    width=1400,
    height=700,
    title="Model checks",
    subtitle="Residuals against x and predictions against actual values",
    out="residual-predicted-example.png",
)
fig.add(
    row(
        panel(
            residual_plot(
                xs,
                ys,
                y_pred=pred,
                width=620,
                height=400,
                x_label="x",
            ),
            title="Residuals",
            accent=True,
        ),
        panel(
            predicted_vs_actual(
                actual,
                pred_noisy,
                width=620,
                height=400,
                show_legend=False,
            ),
            title="Predicted vs actual",
        ),
    )
)
if __name__ == "__main__":
    print(fig.save())

# Classifier curves.
y_true = [1 if i % 3 == 0 else 0 for i in range(90)]
scores_a = [
    min(1.0, max(0.0, 0.35 + 0.55 * label + random.gauss(0, 0.25))) for label in y_true
]
scores_b = [
    min(1.0, max(0.0, 0.30 + 0.40 * label + random.gauss(0, 0.32))) for label in y_true
]
classifier_series = [
    {"name": "Model A", "y_true": y_true, "scores": scores_a, "color": "#ccc0fc"},
    {"name": "Model B", "y_true": y_true, "scores": scores_b, "color": "#9fc6ff"},
]
fig = Figure(
    width=1400,
    height=700,
    title="Classifier curves",
    subtitle="ROC and precision-recall curves for two models",
    out="classifier-curves-example.png",
)
fig.add(
    row(
        panel(
            roc_curve(series=classifier_series, width=620, height=400),
            title="ROC",
            accent=True,
        ),
        panel(
            precision_recall_curve(series=classifier_series, width=620, height=400),
            title="Precision-recall",
        ),
    )
)
if __name__ == "__main__":
    print(fig.save())

# Confusion matrix and calibration.
y_true_class = ["cat"] * 18 + ["dog"] * 14 + ["bird"] * 10
y_pred_class = (
    ["cat"] * 15
    + ["dog"] * 2
    + ["bird"] * 1
    + ["dog"] * 11
    + ["cat"] * 2
    + ["bird"] * 1
    + ["bird"] * 8
    + ["dog"] * 1
    + ["cat"] * 1
)
probs = [random.random() for _ in range(120)]
y_binary = [1 if p + random.gauss(0, 0.18) > 0.5 else 0 for p in probs]
fig = Figure(
    width=1500,
    height=680,
    title="Evaluation panels",
    subtitle="Confusion matrix and calibration curve",
    out="confusion-calibration-example.png",
)
fig.add(
    row(
        panel(
            confusion_matrix(
                y_true_class,
                y_pred_class,
                labels=["cat", "dog", "bird"],
                cell_w=92,
                cell_h=58,
                caption="Rows: actual, columns: predicted",
            ),
            title="Confusion matrix",
            accent=True,
        ),
        panel(
            calibration_curve(
                y_binary,
                probs,
                bins=8,
                width=620,
                height=400,
            ),
            title="Calibration",
        ),
    )
)
if __name__ == "__main__":
    print(fig.save())
