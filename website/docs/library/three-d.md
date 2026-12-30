---
title: 3D graphs and fields
sidebar_label: 3D graphs and fields
---

# 3D graphs and fields

These figures are plain SVG projections, so they render quickly in headless
Chromium and scale cleanly in blog posts.

```python
from visuals_kit import surface_3d, scatter_3d, bars_3d, contour_plot, vector_field, colorbar
```

## Surface mesh

`surface_3d(Z)` takes a 2D matrix of heights (`Z[row][col]`). Pass optional `x`
and `y` vectors matching columns and rows.

```python
surface_3d(
    Z,
    x=xs,
    y=ys,
    azimuth=45,
    elevation=28,
    wireframe=False,
    low_color="#414147",
    high_color="#ccc0fc",
    x_label="x",
    y_label="y",
    z_label="f(x, y)",
)
```

Set `wireframe=True` for stroke-only mesh lines. `azimuth` and `elevation` are
camera angles in degrees.

![3D surface mesh](/img/surface-3d-example.png)

## 3D scatter

```python
scatter_3d(
    series=[
        {"name": "Class A", "points": [(x, y, z), ...], "color": "#ccc0fc"},
        {"name": "Class B", "points": [...], "color": "#9fc6ff"},
    ],
    drop_lines=True,
    color_by_z=False,
)
```

Points can also be passed directly as `x`, `y`, `z` lists. Points are depth
sorted; `drop_lines=True` draws faint vertical stems to the floor.

![3D scatter plot](/img/scatter-3d-example.png)

## 3D bars

```python
bars_3d(bars, x_label="learning rate", y_label="batch index", z_label="score")
```

`bars` is a 2D grid of heights. Bars are drawn as shaded prisms sorted back to
front.

![3D bars](/img/bars-3d-example.png)

## Contour plots

```python
contour_plot(Z, x=xs, y=ys, levels=9, filled=True, show_lines=True)
```

Filled bands, iso-lines and a colourbar are drawn by default. Pass `levels` as
an integer or explicit list, or set `show_colorbar=False` and place a
standalone `colorbar()` with `row()` when composing panels.

![Filled contour plot](/img/contour-example.png)

## Vector fields

```python
vector_field(U, V, x_label="x", y_label="y", normalize=True)
```

`U` and `V` are 2D grids of vector components. `normalize=True` gives every
arrow the same length and uses colour for magnitude; `normalize=False` keeps
length proportional to magnitude.

![Vector field quiver plot](/img/vector-field-example.png)

## Standalone colourbar

```python
colorbar(
    low=0.0,
    high=1.0,
    label="score",
    low_color="#414147",
    high_color="#ccc0fc",
    orientation="vertical",
)
```

Use it next to a custom figure or with `panel()` and `row()`. Heatmaps can also
render an inline colourbar with `heatmap(data, show_colorbar=True)`.
