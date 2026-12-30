#!/usr/bin/env python3
"""Distribution and uncertainty examples."""

import math
import random

from visuals_kit import (
    Figure,
    boxplot,
    ecdf,
    forest_plot,
    histogram,
    panel,
    qq_plot,
    row,
    violin,
)

random.seed(7)

# Histogram with two samples and KDE overlays.
sample_a = [random.gauss(0.0, 1.0) for _ in range(320)]
sample_b = [random.gauss(1.2, 1.35) for _ in range(260)]

fig = Figure(
    width=1200,
    height=600,
    title="Residual distributions",
    subtitle="Two models compared with overlaid histograms and KDE curves",
    out="histogram-example.png",
)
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
if __name__ == "__main__":
    print(fig.save())

# Box plot and violin plot side by side.
groups = {
    "Baseline": [random.gauss(0.0, 1.0) for _ in range(120)],
    "Pruned": [random.gauss(0.35, 0.85) + 0.2 * math.sin(i) for i in range(120)],
    "Quantized": [random.gauss(0.7, 1.15) for _ in range(120)],
}

fig = Figure(
    width=1400,
    height=720,
    title="Grouped distributions",
    subtitle="The same three groups as a box plot and as violin plots",
    out="box-violin-example.png",
)
fig.add(
    row(
        panel(
            boxplot(groups, width=620, height=420, y_label="score", show_legend=False),
            title="Box plot",
            accent=True,
        ),
        panel(
            violin(groups, width=620, height=420, y_label="score"),
            title="Violin plot",
        ),
    )
)
if __name__ == "__main__":
    print(fig.save())

# ECDF and QQ plot side by side.
quantized = [random.gauss(0.7, 1.15) for _ in range(140)]
fig = Figure(
    width=1400,
    height=700,
    title="Distribution checks",
    subtitle="Empirical CDF and normal QQ plot for a sample",
    out="ecdf-qq-example.png",
)
fig.add(
    row(
        panel(
            ecdf(
                series=[
                    {"name": "Pruned", "values": groups["Pruned"], "color": "#ccc0fc"},
                    {"name": "Quantized", "values": quantized, "color": "#f0b9a8"},
                ],
                width=620,
                height=400,
                x_label="score",
            ),
            title="ECDF",
            accent=True,
        ),
        panel(
            qq_plot(
                quantized,
                width=620,
                height=400,
            ),
            title="Normal QQ plot",
        ),
    )
)
if __name__ == "__main__":
    print(fig.save())

# Forest plot with confidence intervals.
fig = Figure(
    width=1200,
    height=600,
    title="Method comparison",
    subtitle="Estimate and 95% interval relative to the baseline (dashed line at 0)",
    out="forest-example.png",
)
fig.add(
    forest_plot(
        ["Baseline", "Pruned", "Distilled", "Quantized", "Ensemble", "Combined"],
        [0.0, 0.18, 0.31, 0.42, 0.36, 0.48],
        lower=[-0.12, 0.02, 0.11, 0.17, 0.10, 0.24],
        upper=[0.12, 0.34, 0.51, 0.67, 0.62, 0.72],
        value_format="{:.2f}",
        highlight=["Combined"],
        x_label="difference from baseline",
        width=1120,
        height=420,
    )
)
if __name__ == "__main__":
    print(fig.save())
