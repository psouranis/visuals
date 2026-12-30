---
title: Introduction
sidebar_label: Introduction
slug: /intro
---

# Visuals

`visuals` is a Python library for technical figures in the CV palette:
`#3d3d3d` background, `#47474e` panels, `#ccc0fc` accent and JetBrains Mono.
It renders HTML and SVG to PNG through headless Chromium, so figures stay
consistent and need no Python plotting dependencies.

It has two jobs:

1. **Reusable figures.** Build line graphs, bar plots, matrices, heatmaps,
   diagrams, tables and flows from Python with `visuals_kit`.
2. **A script runner.** Run any figure script with `visuals run script.py`,
   or start from the bundled examples with `visuals examples`.

![Dashboard combining a heatmap, bar chart and table](/img/dashboard-example.png)

## At a glance

- **Line graphs** with multiple series, confidence bands, scatter markers,
  error bars, dashed lines and automatic ticks.
- **Distributions** including histograms with KDE overlays, box plots,
  violins, ECDF, QQ plots and forest plots.
- **Statistical evaluation** with regression scatter plots, residuals,
  predicted-vs-actual, ROC, precision-recall, calibration and confusion
  matrices.
- **Bar plots** vertical or horizontal, single or grouped, with highlighted
  values and labels.
- **3D and fields** with surface meshes, 3D scatter, 3D bars, contour plots,
  vector fields and colourbars.
- **Diagrams** for neural networks, graphs and trees, sequence diagrams, Gantt
  timelines, state machines, memory layout, tensor shapes and block matrices.
- **Matrices and heatmaps** with row and column labels, colour scales,
  colourbars and predicate-based cell highlighting.
- **Tables and flow diagrams** for compact summaries and process sketches.
- **Composition helpers** (`row`, `col`, `panel`, `note`, `code_block`) to put
  components together in one figure.
- **No Python dependencies.** Everything is HTML/SVG and rendered by headless
  Chromium, so there is no plotting stack to install.

## The palette

| Token | Colour | Use |
| --- | --- | --- |
| Background | `#3d3d3d` | Figure canvas |
| Panel | `#47474e` | Chart panels and cards |
| Accent | `#ccc0fc` | Main series, highlights and links |
| Text | `#f3f3f3` | Primary labels and values |
| Muted | `#b2b2ba` | Axes, captions and secondary text |
| Code | `#303035` | Code blocks and setup strips |

## Next steps

- [Install](install.mdx) `visuals_kit` and the `visuals` command.
- Run the [quick start](quickstart.md) and render your first figure.
- Browse the [library reference](library/overview.md) for each chart type.
