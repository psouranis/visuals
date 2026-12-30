#!/usr/bin/env python3
"""Diagram examples: networks, sequences, timelines, state machines and tensors."""

from visuals_kit import (
    Figure,
    adjacency_matrix,
    block_matrix,
    gantt,
    memory_layout,
    network_graph,
    neural_network,
    panel,
    row,
    sequence_diagram,
    sparse_matrix,
    state_machine,
    tensor_diagram,
)

# Neural network.
fig = Figure(
    width=1200,
    height=620,
    title="Multi-layer perceptron",
    subtitle="Three inputs, two hidden layers and one output",
    out="neural-network-example.png",
)
fig.add(
    neural_network(
        [["x1", "x2", "x3"], ["h1", "h2", "h3", "h4"], ["h1", "h2", "h3"], ["y"]],
        layer_labels=["Input", "Hidden 1", "Hidden 2", "Output"],
        accent_layers=[1, 2],
        highlight_nodes=[(3, 0)],
        width=1120,
        height=480,
    )
)
if __name__ == "__main__":
    print(fig.save())

# Tree and graph layouts.
fig = Figure(
    width=1400,
    height=680,
    title="Tree and graph layouts",
    subtitle="Hierarchical tree layout on the left, spring layout on the right",
    out="network-graph-example.png",
)
fig.add(
    row(
        panel(
            network_graph(
                ["root", "a", "b", "c", "d", "e", "f"],
                [
                    ("root", "a"),
                    ("root", "b"),
                    ("a", "c"),
                    ("a", "d"),
                    ("b", "e"),
                    ("b", "f"),
                ],
                layout="tree",
                directed=True,
                width=620,
                height=420,
            ),
            title="Tree layout",
            accent=True,
        ),
        panel(
            network_graph(
                [
                    {"id": "s", "label": "start", "group": "core"},
                    {"id": "a", "label": "parse", "group": "core"},
                    {"id": "b", "label": "plan", "group": "core"},
                    {"id": "c", "label": "exec", "group": "aux"},
                    {"id": "d", "label": "cache", "group": "aux"},
                    {"id": "e", "label": "verify", "group": "core"},
                ],
                [
                    ("s", "a"),
                    ("a", "b"),
                    ("b", "c"),
                    ("c", "d"),
                    ("c", "e"),
                    ("d", "b"),
                    ("e", "s"),
                ],
                layout="spring",
                width=620,
                height=420,
                highlight=["c"],
            ),
            title="Spring layout",
        ),
    )
)
if __name__ == "__main__":
    print(fig.save())

# Sequence diagram.
fig = Figure(
    width=1100,
    height=540,
    title="Request flow",
    subtitle="Browser, API and database exchange",
    out="sequence-example.png",
)
fig.add(
    sequence_diagram(
        ["Browser", "API", "Database"],
        [
            ("Browser", "API", "GET /items"),
            ("API", "Database", "SELECT items"),
            ("Database", "API", "rows", "dashed"),
            ("API", "API", "format response"),
            ("API", "Browser", "200 JSON"),
        ],
        width=1020,
        height=440,
        accent=["API"],
    )
)
if __name__ == "__main__":
    print(fig.save())

# Gantt chart.
fig = Figure(
    width=1200,
    height=580,
    title="Experiment timeline",
    subtitle="Tasks across a five-day run",
    out="gantt-example.png",
)
fig.add(
    gantt(
        [
            {"name": "Data prep", "start": 0, "end": 1.5},
            {"name": "Baseline", "start": 1.0, "end": 2.5, "color": "#f3f3f3"},
            {"name": "Pruning sweep", "start": 1.8, "end": 3.8},
            {"name": "Fine-tune", "start": 3.2, "end": 4.3},
            {"name": "Evaluate", "start": 4.0, "end": 5.0},
            {"name": "Release", "start": 5.0, "end": 5.0},
        ],
        value_format="{:.0f}",
        x_label="day",
        highlight=["Pruning sweep"],
        width=1120,
        height=430,
    )
)
if __name__ == "__main__":
    print(fig.save())

# State machine.
fig = Figure(
    width=1200,
    height=600,
    title="State machine",
    subtitle="Idle, running, paused and done states",
    out="state-machine-example.png",
)
fig.add(
    state_machine(
        ["Idle", "Running", "Done", "Paused"],
        [
            ("Idle", "Running", "start"),
            ("Running", "Paused", "pause"),
            ("Paused", "Running", "resume"),
            ("Running", "Done", "finish"),
            ("Paused", "Idle", "cancel"),
            ("Running", "Running", "retry"),
        ],
        start="Idle",
        accept=["Done"],
        width=1120,
        height=460,
    )
)
if __name__ == "__main__":
    print(fig.save())

# Memory layout and tensor diagram.
fig = Figure(
    width=1400,
    height=640,
    title="Memory and tensor shapes",
    subtitle="A contiguous memory strip next to a rank-3 tensor",
    out="memory-tensor-example.png",
)
fig.add(
    row(
        panel(
            memory_layout(
                [
                    ("Tokenizer", 12),
                    ("Embeddings", 40),
                    ("KV cache", 28),
                    ("Scratch", 20),
                ],
                width=620,
                height=360,
            ),
            title="Memory layout",
            accent=True,
        ),
        panel(
            tensor_diagram(
                [32, 128, 768],
                labels=["batch", "tokens", "d_model"],
                width=620,
                height=360,
            ),
            title="Tensor shape",
        ),
    )
)
if __name__ == "__main__":
    print(fig.save())

# Matrix views: sparse pattern, adjacency and block matrix.
pattern = [
    [1, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0],
    [0, 1, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0],
    [0, 0, 1, 0, 0, 1, 0, 0, 0, 0, 1, 0],
    [1, 0, 0, 1, 0, 0, 1, 0, 0, 0, 0, 1],
    [0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 0, 0],
    [0, 0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 0],
    [0, 0, 0, 1, 0, 0, 1, 0, 0, 1, 0, 0],
    [0, 0, 0, 0, 1, 0, 0, 1, 0, 0, 1, 0],
    [1, 0, 0, 0, 0, 1, 0, 0, 1, 0, 0, 1],
    [0, 1, 0, 0, 0, 0, 1, 0, 0, 1, 0, 0],
    [0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 1, 0],
    [0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 1],
]
adjacency = [
    [0, 1, 1, 0, 0, 0],
    [1, 0, 1, 0, 0, 0],
    [1, 1, 0, 1, 0, 0],
    [0, 0, 1, 0, 1, 1],
    [0, 0, 0, 1, 0, 1],
    [0, 0, 0, 1, 1, 0],
]
fig = Figure(
    width=1400,
    height=680,
    title="Matrix views",
    subtitle="Sparse pattern and adjacency matrix with group labels",
    out="matrix-views-example.png",
)
fig.add(
    row(
        panel(
            sparse_matrix(pattern, cell_w=26, cell_h=26, caption=None),
            title="Sparse pattern",
            accent=True,
        ),
        panel(
            adjacency_matrix(
                adjacency,
                labels=["a", "b", "c", "d", "e", "f"],
                row_groups=["left", "left", "left", "right", "right", "right"],
                col_groups=["left", "left", "left", "right", "right", "right"],
                cell_w=50,
                cell_h=38,
                caption="Symmetric adjacency matrix",
            ),
            title="Adjacency matrix",
        ),
    )
)
if __name__ == "__main__":
    print(fig.save())

fig = Figure(
    width=1200,
    height=520,
    title="Block matrix",
    subtitle="A transformer attention block as a matrix of blocks",
    out="block-matrix-example.png",
)
fig.add(
    block_matrix(
        [
            [
                {"label": "Q", "sub": "T x d", "color": "#3f3f46"},
                {"label": "K", "sub": "T x d", "color": "#3f3f46"},
                {"label": "V", "sub": "T x d", "color": "#3f3f46"},
            ],
            [
                {"label": "QK^T", "sub": "T x T", "color": "#414147"},
                {"label": "softmax", "sub": "T x T"},
                {"label": "A V", "sub": "T x d"},
            ],
            [
                {"label": "Out", "sub": "T x d", "color": "#414147"},
                {"label": "concat", "sub": "T x hd"},
                {"label": "Proj", "sub": "T x d"},
            ],
        ],
        row_labels=["inputs", "attention", "projection"],
        col_labels=["step 1", "step 2", "step 3"],
        cell_w=170,
        cell_h=74,
        gap=8,
        highlight={(2, 0)},
        caption="Rows are stages; colours group related blocks",
    )
)
if __name__ == "__main__":
    print(fig.save())
