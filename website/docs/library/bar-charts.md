---
title: Bar plots
sidebar_label: Bar plots
---

# Bar plots

`bar_chart` renders vertical or horizontal bar plots. A single series takes
`categories` and `values`; grouped bars take `series`.

## Single series

```python
from visuals_kit import Figure, bar_chart

fig = Figure(
    width=1200,
    height=600,
    title="Runtime by implementation",
    subtitle="Lower is better",
    out="bars.png",
)

fig.add(
    bar_chart(
        ["NumPy", "np.vectorize", "Numba", "Cython", "NumExpr"],
        [22, 223, 16, 16, 2],
        horizontal=True,
        value_labels=["22 ms", "223 ms", "16 ms", "16 ms", "2 ms"],
        highlight=["NumExpr"],
        value_range=(0, 250),
        value_format="{:,.0f}",
    )
)
```

![Horizontal bar plot with highlighted bar](/img/barplot-example.png)

## Grouped bars

```python
bar_chart(
    ["2024", "2025", "2026"],
    series=[
        {"name": "Baseline", "values": [42, 48, 51]},
        {"name": "Improved", "values": [58, 67, 79]},
    ],
    value_range=(0, 100),
    value_format="{:.0f}%",
)
```

Each series dictionary accepts `name`, `values`, and an optional `color`.
Series without a colour use the palette in order, and the legend is drawn inside
the plot.

## Options

```python
bar_chart(
    categories,
    values=None,
    series=None,
    horizontal=False,
    width=1120,
    height=440,
    value_format=None,
    value_labels=None,
    value_range=None,
    highlight=None,
    colors=None,
    show_values=True,
    show_legend=True,
    grid=True,
    background="#47474e",
    category_size=13,
)
```

| Option | Purpose |
| --- | --- |
| `horizontal` | Draw horizontal bars ranked top to bottom |
| `value_format` | Format values and axis ticks (spec, format string or callable) |
| `value_labels` | Per-bar display labels instead of formatting the numbers |
| `value_range` | Explicit numeric range `(low, high)` |
| `highlight` | Category names or indices to paint with the accent |
| `colors` | Override series colours |
| `show_values` | Draw labels next to each bar |
| `show_legend` | Show a legend when series have names |
| `grid` | Draw gridlines behind the bars |

`highlight` is designed for single-series plots. For grouped bars, give each
series its own `color` instead.

## Tips

- Keep category names short; horizontal plots are easier to read when names
  are longer than a few characters.
- Use `value_labels` when units differ from the axis formatting, for example
  `"~11x"` next to a raw time value.
- Start `value_range` at `0` for honest magnitude comparisons.
