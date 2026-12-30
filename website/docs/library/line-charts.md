---
title: Line graphs
sidebar_label: Line graphs
---

# Line graphs

`line_chart` draws one or more series, optional confidence bands and optional
point markers as an SVG.

```python
from visuals_kit import Figure, line_chart

fig = Figure(
    width=1200,
    height=600,
    title="Gaussian process on linear regression",
    subtitle="Mean prediction and confidence band",
    out="gp.png",
)

fig.add(
    line_chart(
        [
            {"name": "GP mean", "x": x_mean, "y": mean, "band": (low, high)},
            {
                "name": "Observed data",
                "x": obs_x,
                "y": obs_y,
                "line": False,
                "markers": True,
                "color": "#f3f3f3",
            },
        ],
        x_format=".1f",
        y_format=".0f",
        x_label="input x",
        y_label="output y",
        x_range=(0, 1),
        y_range=(0, 8),
    )
)

fig.save()
```

![Line graph with a confidence band and scatter points](/img/linegraph-example.png)

## Series keys

Each item in `series` is a dictionary:

| Key | Default | Meaning |
| --- | --- | --- |
| `name` | `None` | Legend label |
| `x` | `0..len(y)-1` | Numeric x values |
| `y` | required | Numeric y values |
| `band` | `None` | Tuple `(low, high)` drawn behind the line |
| `yerr`, `xerr` | `None` | Error bars: number, list, or `(lower_errors, upper_errors)` |
| `color` | palette order | Stroke, marker and band colour |
| `line` | `True` | Draw the connecting line |
| `markers` | `False` | Draw circles at each data point |
| `dash` | `None` | SVG dash pattern, for example `"5 4"` |
| `width` | `2.5` | Line stroke width |
| `marker_size` | `4.5` | Marker radius |
| `band_opacity` | `0.20` | Fill opacity for the confidence band |
| `error_width`, `cap_size` | `1.5`, `4.0` | Error bar stroke width and cap half-width |

Set `line=False` and `markers=True` for a scatter series. A band can be used
with or without markers and lines.

## Chart options

```python
line_chart(
    series,
    width=1120,
    height=440,
    x_range=None,
    y_range=None,
    x_ticks=None,
    y_ticks=None,
    x_format=None,
    y_format=None,
    x_label=None,
    y_label=None,
    show_legend=True,
    grid=True,
    colors=None,
    background="#47474e",
    padding=0.04,
)
```

- `x_range` and `y_range` set exact limits. Without them, the data bounds get
  a small padding controlled by `padding`.
- `x_ticks` and `y_ticks` accept explicit tick lists. Otherwise ticks are
  chosen with a nice-number heuristic.
- `x_format` and `y_format` accept a Python format spec (`.1f`), format string
  (`"{:.0%}"`) or callable.
- `colors` overrides the palette list for this chart.
- `x_label` and `y_label` add axis labels.

## Examples

### Multiple dashed lines

```python
line_chart(
    [
        {"name": "Baseline", "y": [10, 12, 15, 17, 19]},
        {"name": "Ours", "y": [10, 14, 19, 24, 28], "dash": "6 4"},
    ],
    x_label="step",
    y_label="score",
)
```

### Scatter with a band

```python
line_chart(
    [
        {"name": "Mean", "x": xs, "y": mean, "band": (low, high)},
        {"name": "Samples", "x": xs[::3], "y": samples[::3],
         "line": False, "markers": True, "color": "#f3f3f3"},
    ]
)
```
