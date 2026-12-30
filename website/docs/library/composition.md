---
title: Composition
sidebar_label: Composition
---

# Composition

Charts and components return HTML fragments, so they compose naturally.
`row`, `col` and `panel` provide the layout primitives.

![Dashboard combining panels, a heatmap, a bar chart and a table](/img/dashboard-example.png)

## Layout helpers

```python
from visuals_kit import Figure, bar_chart, heatmap, panel, row, table

fig = Figure(
    width=1400,
    height=760,
    title="Experiment dashboard",
    subtitle="Components in one figure",
    out="dashboard.png",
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
)

fig.add(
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
```

## Helpers

### `row(*parts, gap=18)`

Place fragments side by side. The row stretches to fill available height, and
panels inside it get the same flex weight by default.

### `col(*parts, gap=14)`

Stack fragments vertically with a custom gap.

### `panel(content, title=None, accent=False, flex=1)`

Wrap content in a dark card with an optional title. `accent=True` paints the
title with the accent colour. `flex` controls how much horizontal or vertical
space the panel takes relative to its siblings.

### `note(text)` and `code_block(code)`

Small helpers for a muted caption and a styled code strip:

```python
from visuals_kit import note, code_block

fig.add(
    code_block('x = np.random.randn(1_000_000)'),
    note("Measured on one machine; lower is better."),
)
```

## Layout tips

- Use `Figure(width=1200, height=600)` for a single chart and
  `Figure(width=1400, height=760)` for a two-panel figure plus a table.
- Chart functions take their own `width` and `height` for the SVG viewBox; the
  SVG scales to fit its container, so matching the aspect ratio keeps text
  readable.
- Keep titles short and put longer explanations in `subtitle` or `note`.
