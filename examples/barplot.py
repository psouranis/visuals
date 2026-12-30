#!/usr/bin/env python3
"""Horizontal bar plot with one highlighted result."""

from visuals_kit import Figure, bar_chart

fig = Figure(
    width=1200,
    height=600,
    title="Runtime by implementation",
    subtitle="Same expression on 1,000,000 float64 values; lower is better",
    out="barplot-example.png",
)
fig.add(
    bar_chart(
        ["NumPy", "np.vectorize", "Numba", "Cython", "NumExpr"],
        [22, 223, 16, 16, 2],
        horizontal=True,
        width=1120,
        height=440,
        value_labels=["22 ms", "223 ms", "16 ms", "16 ms", "2 ms"],
        highlight=["NumExpr"],
        value_range=(0, 250),
        value_format="{:,.0f}",
    )
)
if __name__ == "__main__":
    print(fig.save())
