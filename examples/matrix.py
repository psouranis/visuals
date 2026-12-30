#!/usr/bin/env python3
"""Heatmap matrix with row and column labels."""

from visuals_kit import Figure, heatmap

weights = [[((r * 3 + c * 5) % 11 - 5) / 5 for c in range(8)] for r in range(6)]

fig = Figure(
    width=1200,
    height=600,
    title="Weight matrix",
    subtitle="A heatmap works well for dense numeric grids; highlight cells to call out structure",
    out="matrix-example.png",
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
        caption="Synthetic weights in [-1, 1]; bright cells are large positive values",
    )
)
if __name__ == "__main__":
    print(fig.save())
