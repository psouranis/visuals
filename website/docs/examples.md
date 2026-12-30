---
title: Examples
sidebar_label: Examples
---

# Examples

The repository ships five runnable scripts in `examples/`. Copy them anywhere
and run with `visuals run`:

```bash
visuals examples ~/my-visuals
cd ~/my-visuals
visuals run linegraph.py
```

| Script | Output | Shows |
| --- | --- | --- |
| `linegraph.py` | `linegraph-example.png` | Confidence band, line and scatter markers |
| `barplot.py` | `barplot-example.png` | Horizontal bars, labels and one highlighted bar |
| `matrix.py` | `matrix-example.png` | Heatmap with row and column labels |
| `flow.py` | `flow-example.png` | Three-step flow with a return line |
| `dashboard.py` | `dashboard-example.png` | Panels, heatmap, bar chart and table |
| `distributions.py` | `histogram-example.png`, `box-violin-example.png`, `ecdf-qq-example.png`, `forest-example.png` | Distributions and uncertainty |
| `statistical_plots.py` | `scatter-fit-example.png`, `residual-predicted-example.png`, `classifier-curves-example.png`, `confusion-calibration-example.png` | Regression, model checks and classifier evaluation |
| `three_d.py` | `surface-3d-example.png`, `scatter-3d-example.png`, `bars-3d-example.png`, `contour-example.png`, `vector-field-example.png` | 3D projections, contours and fields |
| `diagrams.py` | `neural-network-example.png`, `network-graph-example.png`, `sequence-example.png`, `gantt-example.png`, `state-machine-example.png`, `memory-tensor-example.png`, `matrix-views-example.png`, `block-matrix-example.png` | Diagrams and matrix views |

## linegraph.py

```python
x_mean = [i / 40 for i in range(41)]
mean = [2 + 3 * x for x in x_mean]
low = [m - (0.25 + 1.4 * max(0.0, x - 0.6)) for x, m in zip(x_mean, mean)]
high = [m + (0.25 + 1.4 * max(0.0, x - 0.6)) for x, m in zip(x_mean, mean)]

fig.add(
    line_chart(
        [
            {"name": "GP mean", "x": x_mean, "y": mean, "band": (low, high)},
            {"name": "Observed data", "x": obs_x, "y": obs_y,
             "line": False, "markers": True, "color": "#f3f3f3", "marker_size": 5.5},
        ],
        x_range=(0, 1),
        y_range=(0, 8),
        x_format=".1f",
        y_format=".0f",
        x_label="input x",
        y_label="output y",
    )
)
```

## dashboard.py

```python
fig.add(
    row(
        panel(
            heatmap(grid, row_labels=["r0", "r1", "r2", "r3"],
                    col_labels=["c0", "c1", "c2", "c3"],
                    cell_w=86, cell_h=58),
            title="Activation heatmap",
            accent=True,
        ),
        panel(
            bar_chart(["dense", "L1", "L2"], [100, 72, 45],
                      value_format="{:.0f}%", value_range=(0, 110),
                      highlight=["L2"]),
            title="Accuracy after pruning",
        ),
    )
).add(
    table(
        ["Stage", "Params", "Accuracy"],
        [["Baseline", "1.2M", "91.4%"], ["Distilled", "0.18M", "88.1%"]],
        aligns=["left", "right", "right"],
        highlight_rows=[1],
    )
)
```

Open the scripts in `examples/` for the full source of each figure.
