#!/usr/bin/env python3
"""3D and field examples."""

import math
import random

from visuals_kit import (
    Figure,
    bars_3d,
    contour_plot,
    scatter_3d,
    surface_3d,
    vector_field,
)

# Surface mesh.
n = 24
xs = [-2.0 + 4.0 * i / (n - 1) for i in range(n)]
ys = [-2.0 + 4.0 * i / (n - 1) for i in range(n)]
Z = []
for y in ys:
    row = []
    for x in xs:
        r = math.sqrt(x * x + y * y)
        row.append(
            2.0 * math.exp(-0.45 * r * r) * math.cos(2.0 * x) + 0.4 * math.sin(3.0 * y)
        )
    Z.append(row)

fig = Figure(
    width=1200,
    height=640,
    title="3D surface",
    subtitle="Wireframe mesh with a height-based colour scale",
    out="surface-3d-example.png",
)
fig.add(
    surface_3d(
        Z,
        x=xs,
        y=ys,
        width=1120,
        height=480,
        x_label="x",
        y_label="y",
        z_label="f(x, y)",
    )
)
if __name__ == "__main__":
    print(fig.save())

# 3D scatter points in three groups.
random.seed(5)
series = []
for name, center, color in [
    ("Class A", (-1.0, -0.6, 0.4), "#ccc0fc"),
    ("Class B", (0.8, 0.7, -0.5), "#9fc6ff"),
    ("Class C", (0.4, -0.8, 1.1), "#f0b9a8"),
]:
    points = [
        (
            center[0] + random.gauss(0, 0.35),
            center[1] + random.gauss(0, 0.35),
            center[2] + random.gauss(0, 0.35),
        )
        for _ in range(28)
    ]
    series.append({"name": name, "points": points, "color": color})

fig = Figure(
    width=1200,
    height=640,
    title="3D scatter",
    subtitle="Three clusters with depth sorting and drop lines",
    out="scatter-3d-example.png",
)
fig.add(
    scatter_3d(
        series=series,
        width=1120,
        height=480,
        drop_lines=True,
        marker_size=4.4,
        x_label="x",
        y_label="y",
        z_label="z",
    )
)
if __name__ == "__main__":
    print(fig.save())

# 3D bars.
bars = [
    [0.8, 1.4, 2.1, 1.7, 0.9],
    [1.2, 2.0, 2.8, 2.3, 1.4],
    [0.9, 1.7, 2.4, 2.0, 1.1],
    [0.5, 1.0, 1.5, 1.2, 0.7],
]
fig = Figure(
    width=1200,
    height=640,
    title="3D bars",
    subtitle="Hyperparameter sweep results on a grid",
    out="bars-3d-example.png",
)
fig.add(
    bars_3d(
        bars,
        width=1120,
        height=480,
        x_label="learning rate",
        y_label="batch index",
        z_label="score",
    )
)
if __name__ == "__main__":
    print(fig.save())

# Contour plot.
fig = Figure(
    width=1200,
    height=640,
    title="Contour plot",
    subtitle="Filled contour bands with iso-lines and a colourbar",
    out="contour-example.png",
)
fig.add(
    contour_plot(
        Z, x=xs, y=ys, levels=9, width=1120, height=480, x_label="x", y_label="y"
    )
)
if __name__ == "__main__":
    print(fig.save())

# Vector field.
U = []
V = []
for i in range(-3, 4):
    row_u = []
    row_v = []
    for j in range(-3, 4):
        x, y = j * 0.6, i * 0.6
        row_u.append(-y + 0.25 * x)
        row_v.append(x - 0.15 * y)
    U.append(row_u)
    V.append(row_v)
fig = Figure(
    width=1200,
    height=640,
    title="Vector field",
    subtitle="Quiver plot coloured by vector magnitude",
    out="vector-field-example.png",
)
fig.add(vector_field(U, V, width=1120, height=480, x_label="x", y_label="y"))
if __name__ == "__main__":
    print(fig.save())
