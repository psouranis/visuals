#!/usr/bin/env python3
"""Line graph with observations, mean prediction and a confidence band."""

import math

from visuals_kit import Figure, line_chart

x_mean = [i / 40 for i in range(41)]
mean = [2 + 3 * x for x in x_mean]
low = [m - (0.25 + 1.4 * max(0.0, x - 0.6)) for x, m in zip(x_mean, mean)]
high = [m + (0.25 + 1.4 * max(0.0, x - 0.6)) for x, m in zip(x_mean, mean)]

obs_x = [i / 12 for i in range(9)]
obs_y = [2 + 3 * x + 0.22 * math.sin(i * 1.7) for i, x in enumerate(obs_x)]

fig = Figure(
    width=1200,
    height=600,
    title="Gaussian process on linear regression",
    subtitle="y = 5x + noise, mean prediction and confidence band extrapolated over x in [0, 1]",
    out="linegraph-example.png",
)
fig.add(
    line_chart(
        [
            {
                "name": "GP mean",
                "x": x_mean,
                "y": mean,
                "band": (low, high),
            },
            {
                "name": "Observed data",
                "x": obs_x,
                "y": obs_y,
                "line": False,
                "markers": True,
                "color": "#f3f3f3",
                "marker_size": 5.5,
            },
        ],
        width=1120,
        height=460,
        x_range=(0, 1),
        y_range=(0, 8),
        x_format=".1f",
        y_format=".0f",
        x_label="input x",
        y_label="output y",
    )
)
if __name__ == "__main__":
    print(fig.save())
