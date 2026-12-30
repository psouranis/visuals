---
title: Library overview
sidebar_label: Overview
---

# Library overview

Everything in the library is imported from `visuals_kit`:

```python
from visuals_kit import (
    Figure,
    line_chart,
    bar_chart,
    histogram,
    boxplot,
    violin,
    ecdf,
    qq_plot,
    forest_plot,
    scatter_chart,
    residual_plot,
    predicted_vs_actual,
    roc_curve,
    precision_recall_curve,
    calibration_curve,
    confusion_matrix,
    matrix,
    heatmap,
    surface_3d,
    scatter_3d,
    bars_3d,
    contour_plot,
    vector_field,
    colorbar,
    table,
    flow,
    neural_network,
    network_graph,
    sequence_diagram,
    gantt,
    timeline,
    state_machine,
    memory_layout,
    tensor_diagram,
    block_matrix,
    sparse_matrix,
    adjacency_matrix,
    row,
    col,
    panel,
    note,
    code_block,
)
```

## Figure

`Figure` is the canvas. It owns the window size, optional header, extra CSS and
the PNG save step.

```python
from visuals_kit import Figure

fig = Figure(
    width=1200,
    height=600,
    title="My figure",
    subtitle="A short explanation",
    meta=None,
    padding=None,
    extra_css="",
    out="figure.png",
)
```

| Argument | Default | Purpose |
| --- | --- | --- |
| `width`, `height` | `1200`, `600` | PNG dimensions in CSS pixels |
| `title` | `None` | Page title inside the figure |
| `subtitle` | `None` | Smaller line under the title |
| `meta` | `None` | Small uppercase accent label above the title |
| `padding` | default frame padding | CSS padding override, for example `"24px 32px"` |
| `extra_css` | `""` | Extra CSS appended after the base stylesheet |
| `out` | `None` | Default output path for `fig.save()` |

### Adding content

`fig.add(*parts)` accepts HTML fragments returned by the chart and component
functions. Chain calls when it improves readability:

```python
fig.add(line_chart(data)).add(note("Measured on one machine."))
```

Most chart functions return an SVG fragment. Components return small HTML
fragments with styling from `visuals_kit/styles.css`.

### Saving

```python
fig.save()                       # uses Figure(out=...)
fig.save("path/to/figure.png")
fig.save("figure@2x.png", scale=2)
fig.save("figure.png", browser="/usr/bin/chromium")
```

`save()` renders through Chromium and writes a PNG. The parent directory is
created automatically. `fig.to_html()` returns the self-contained HTML string
and `fig.save_html("debug.html")` writes it for debugging.

## Charts and components

| Function | Returns | Use for |
| --- | --- | --- |
| `line_chart` | SVG | Lines, scatter points, confidence bands and error bars |
| `bar_chart` | SVG | Vertical and horizontal bar plots |
| `histogram`, `boxplot`, `violin`, `ecdf`, `qq_plot`, `forest_plot` | SVG | Distributions and uncertainty |
| `scatter_chart`, `residual_plot`, `predicted_vs_actual` | SVG | Regression and model checks |
| `roc_curve`, `precision_recall_curve`, `calibration_curve` | SVG | Classifier evaluation |
| `confusion_matrix` | HTML grid | Confusion matrix heatmap |
| `matrix`, `heatmap` | HTML grid | Symbol or number matrices and colour scales |
| `surface_3d`, `scatter_3d`, `bars_3d` | SVG | 3D projections with depth sorting |
| `contour_plot`, `vector_field`, `colorbar` | SVG | Fields, contours and colour legends |
| `neural_network`, `network_graph`, `sequence_diagram` | SVG | Network, graph and sequence diagrams |
| `gantt`, `timeline`, `state_machine` | SVG | Timelines and state diagrams |
| `memory_layout`, `tensor_diagram` | SVG | Memory strips and tensor shapes |
| `block_matrix`, `sparse_matrix`, `adjacency_matrix` | HTML grid | Matrix and block views |
| `table`, `flow` | HTML | Tabular summaries and process boxes |
| `row`, `col`, `panel` | HTML | Multi-panel layouts |
| `note`, `code_block` | HTML | Captions, footnotes and setup snippets |
