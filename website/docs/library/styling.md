---
title: Styling and palette
sidebar_label: Styling and palette
---

# Styling and palette

The library is built around the CV palette used on the personal site.

```python
from visuals_kit import ACCENT, TEXT, MUTED, PANEL, LINE, SERIES_COLORS
```

| Constant | Value | Default use |
| --- | --- | --- |
| `ACCENT` | `#ccc0fc` | Accent series, highlights, links |
| `TEXT` | `#f3f3f3` | Main text and labels |
| `MUTED` | `#b2b2ba` | Axes, captions and secondary text |
| `PANEL` | `#47474e` | Chart background |
| `PANEL_2` | `#414147` | Secondary surfaces and matrix low colour |
| `LINE` | `rgba(255, 255, 255, 0.15)` | Panel borders |
| `LINE_SOFT` | `rgba(255, 255, 255, 0.09)` | Grid lines |
| `SERIES_COLORS` | accent, text, soft blue, coral, mint, gold | Default series order |

## Changing colours

Charts accept explicit colours per series or bar:

```python
line_chart(
    [
        {"name": "Train", "y": train_loss, "color": "#ccc0fc"},
        {"name": "Validation", "y": val_loss, "color": "#f3f3f3", "dash": "5 4"},
    ]
)

bar_chart(
    ["A", "B", "C"],
    [12, 30, 8],
    colors=["#8f8f9b"],
    highlight=["C"],
)
```

Matrix and heatmap colours are configurable:

```python
heatmap(
    values,
    low_color="#414147",
    high_color="#ccc0fc",
    highlight_color="#f3f3f3",
    highlight_text="#2c2c30",
)
```

## Custom CSS

`Figure` accepts `extra_css` for one-off adjustments and `padding` to change
the outer frame padding:

```python
fig = Figure(
    width=1200,
    height=600,
    title="Custom figure",
    padding="24px 32px",
    extra_css=".vk-note { font-size: 14px; }",
    out="custom.png",
)
```

The default stylesheet lives next to the library in
`visuals_kit/styles.css`. Every component uses CSS classes prefixed with `vk-`
so custom rules are easy to target.

## Fonts

All figures request `JetBrains Mono` and fall back to `DejaVu Sans Mono` and
the generic monospace family. Install JetBrains Mono locally for the intended
rendering. Headless Chromium uses system fonts, so no web font download is
needed at render time.
