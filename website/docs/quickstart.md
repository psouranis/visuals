---
title: Quick start
sidebar_label: Quick start
---

# Quick start

## Run the examples

Copy the example scripts somewhere convenient and run one with `visuals run`:

```bash
visuals examples ~/my-visuals
cd ~/my-visuals
visuals run linegraph.py
visuals run barplot.py
visuals run matrix.py
visuals run flow.py
visuals run dashboard.py
```

Each script builds a `Figure` and saves a PNG in the current directory. The
examples are a good starting point: edit the data, labels and options, then
run the script again.

## Write your first figure

Create `loss.py`:

```python
from visuals_kit import Figure, line_chart

fig = Figure(
    width=1200,
    height=600,
    title="Training curve",
    subtitle="One line per split",
    out="loss.png",
)

fig.add(
    line_chart(
        [
            {"name": "Train", "y": [1.0, 0.7, 0.5, 0.4, 0.35]},
            {"name": "Validation", "y": [1.1, 0.9, 0.8, 0.85, 0.9], "dash": "5 4"},
        ],
        x_label="epoch",
        y_label="loss",
    )
)

fig.save()
```

Run it:

```bash
visuals run loss.py
```

The script writes `loss.png` next to where you run it. Use an explicit path
when you want a different destination:

```python
fig.save("/tmp/loss.png")
```

## Figure and chart sizes

`Figure(width=..., height=...)` sets the PNG size. Give each chart a similar
aspect ratio so it scales cleanly inside the canvas. A `1200x600` figure with a
`line_chart` or `bar_chart` around `1120x440` to `1120x460` works well for a
title, subtitle and one main chart.

For high-DPI output pass a scale to `save`:

```python
fig.save("loss@2x.png", scale=2)
```

This renders the same `1200x600` layout at `2400x1200` pixels.

## Use it from an Obsidian post

Render the PNG, then embed it in a note as usual:

```markdown
![[loss.png|Training curve]]
```

If the image belongs in the published site note, copy it into
`~/Notes/_assets/...` or let the website publish script copy it from the vault.
