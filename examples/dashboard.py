#!/usr/bin/env python3
"""Compose panels, a heatmap, a bar chart and a table in one figure."""

from visuals_kit import Figure, bar_chart, heatmap, panel, row, table

grid = [
    [0.2, 0.8, 0.5, 0.1],
    [0.7, 0.4, 0.9, 0.3],
    [0.1, 0.6, 0.2, 0.8],
    [0.5, 0.3, 0.6, 0.4],
]

fig = Figure(
    width=1400,
    height=760,
    title="Experiment dashboard",
    subtitle="Mix reusable components with row(), panel() and the chart functions",
    out="dashboard-example.png",
)
fig.add(
    row(
        panel(
            heatmap(
                grid,
                row_labels=["r0", "r1", "r2", "r3"],
                col_labels=["c0", "c1", "c2", "c3"],
                cell_w=86,
                cell_h=58,
                fmt=lambda value: f"{value:.1f}",
            ),
            title="Activation heatmap",
            accent=True,
        ),
        panel(
            bar_chart(
                ["dense", "L1", "L2"],
                [100, 72, 45],
                width=600,
                height=360,
                value_format="{:.0f}%",
                value_range=(0, 110),
                highlight=["L2"],
            ),
            title="Accuracy after pruning",
        ),
    )
).add(
    table(
        ["Stage", "Params", "Accuracy"],
        [
            ["Baseline", "1.2M", "91.4%"],
            ["Iterative L1", "0.34M", "89.8%"],
            ["Distilled", "0.18M", "88.1%"],
        ],
        aligns=["left", "right", "right"],
        highlight_rows=[2],
    )
)
if __name__ == "__main__":
    print(fig.save())
