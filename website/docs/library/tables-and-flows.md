---
title: Tables and flow diagrams
sidebar_label: Tables and flows
---

# Tables and flow diagrams

## Tables

`table` returns an HTML table with the kit's styling. Cells are escaped text,
so pass values as plain strings.

```python
from visuals_kit import Figure, table

fig = Figure(width=1100, height=420, title="Results", out="results.png")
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
        footer="Single run, illustrative numbers.",
    )
)
```

Options:

| Option | Meaning |
| --- | --- |
| `headers` | List of column headings |
| `rows` | List of row lists |
| `aligns` | Per-column alignment: `"left"`, `"right"`, `"center"` |
| `highlight_rows` | Row indices painted with the accent |
| `highlight_cols` | Column indices painted with the accent |
| `footer` | Muted note below the table |
| `font_size` | Base font size in pixels, default `15` |

## Flow diagrams

`flow` draws a row of boxes connected by arrows, with an optional return line
and footnote.

```python
from visuals_kit import Figure, flow

fig = Figure(
    width=1100,
    height=420,
    title="Iterative pruning",
    subtitle="Repeat until the target sparsity is reached",
    out="flow.png",
)
fig.add(
    flow(
        [
            ("Prune", "remove a small fraction"),
            ("Fine-tune", "recover accuracy briefly"),
            ("Evaluate", "check target vs accuracy"),
        ],
        back="repeat until target sparsity",
        accent=1,
    )
)
```

![Flow diagram example](/img/flow-example.png)

Steps can be strings, `(name, detail)` tuples or dictionaries with `name`,
`detail` and optional `number`. Use `vertical=True` for a column layout.
`accent` accepts an index or a list of indices to emphasise. `back` adds the
return arrow line and `note` adds a muted paragraph below the diagram.
