---
title: Matrices and heatmaps
sidebar_label: Matrices and heatmaps
---

# Matrices and heatmaps

`matrix` renders a grid of cells with optional row and column labels. `heatmap`
is a shorthand for `matrix(..., heatmap=True)` and colours numeric cells on a
scale from the panel colour to the accent.

## Heatmap

```python
from visuals_kit import Figure, heatmap

weights = [
    [((r * 3 + c * 5) % 11 - 5) / 5 for c in range(8)]
    for r in range(6)
]

fig = Figure(
    width=1200,
    height=600,
    title="Weight matrix",
    subtitle="Bright cells are large positive values",
    out="matrix.png",
)

fig.add(
    heatmap(
        weights,
        row_labels=[f"out {i}" for i in range(6)],
        col_labels=[f"in {i}" for i in range(8)],
        cell_w=92,
        cell_h=56,
        gap=6,
        fmt=lambda value: f"{value:+.1f}",
        caption="Synthetic weights in [-1, 1]",
    )
)
```

![Heatmap matrix with row and column labels](/img/matrix-example.png)

## Symbol matrix with highlighted zeros

```python
from visuals_kit import matrix

matrix(
    [[0.7, 0, 0.4], [0, 0.9, 0.2], [0.5, 0.3, 0]],
    row_labels=["row 0", "row 1", "row 2"],
    col_labels=["a", "b", "c"],
    highlight_zeros=True,
    fmt=lambda value: "0" if value == 0 else "w",
    caption="Zeros are removed weights",
)
```

## Options

```python
matrix(
    data,
    row_labels=None,
    col_labels=None,
    cell_w=54,
    cell_h=32,
    gap=4,
    fmt=None,
    heatmap=False,
    min_value=None,
    max_value=None,
    highlight=None,
    highlight_zeros=False,
    highlight_color="#ccc0fc",
    highlight_text="#2c2c30",
    base_color="#5a5a63",
    low_color="#414147",
    high_color="#ccc0fc",
    caption=None,
)
```

| Option | Purpose |
| --- | --- |
| `cell_w`, `cell_h`, `gap` | Cell dimensions in pixels |
| `fmt` | Format numbers; format spec, format string or callable |
| `heatmap` | Map numeric values to a colour scale |
| `min_value`, `max_value` | Fix the heatmap scale across several figures |
| `highlight` | A callable `(r, c, v) -> bool` or a set of `(r, c)` tuples |
| `highlight_zeros` | Highlight cells equal to zero |
| `caption` | Small muted line above the matrix |
| `low_color`, `high_color` | Heatmap colour endpoints |
| `show_colorbar` | Draw a vertical colourbar next to a heatmap |
| `colorbar_label` | Label under the colourbar |

Use `matrix(..., heatmap=False)` for a neutral grid, or `heatmap(...)` for a
numeric heatmap. Row and column labels are rendered in muted text and take the
same order as the data.

Add `show_colorbar=True` to a heatmap to render a vertical colourbar beside the
grid, with an optional `colorbar_label`. Related matrix views live in the
[diagrams and matrices](diagrams.md) page: `sparse_matrix`, `adjacency_matrix`,
`block_matrix` and `confusion_matrix`.
