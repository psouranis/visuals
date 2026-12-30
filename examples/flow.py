#!/usr/bin/env python3
"""Compact flow diagram."""

from visuals_kit import Figure, flow

fig = Figure(
    width=1100,
    height=420,
    title="Iterative pruning",
    subtitle="A three-step loop that repeats until the target sparsity is reached",
    out="flow-example.png",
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
if __name__ == "__main__":
    print(fig.save())
