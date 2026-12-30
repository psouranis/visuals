---
title: Diagrams and matrices
sidebar_label: Diagrams and matrices
---

# Diagrams and matrices

```python
from visuals_kit import (
    neural_network,
    network_graph,
    sequence_diagram,
    gantt,
    timeline,
    state_machine,
    memory_layout,
    tensor_diagram,
    block_matrix,
    sparse_matrix,
    adjacency_matrix,
)
```

## Neural network

```python
neural_network(
    [["x1", "x2", "x3"], ["h1", "h2", "h3", "h4"], ["h1", "h2", "h3"], ["y"]],
    layer_labels=["Input", "Hidden 1", "Hidden 2", "Output"],
    accent_layers=[1, 2],
    highlight_nodes=[(3, 0)],
)
```

Layers can be node counts or lists of labels. `accent_layers` highlights whole
layers and `highlight_nodes` takes `(layer, node)` index pairs.

![Neural network diagram](/img/neural-network-example.png)

## Graphs, trees and tries

```python
network_graph(nodes, edges, layout="tree", directed=True)
network_graph(nodes, edges, layout="spring", highlight=["c"])
network_graph(nodes, edges, layout="circle")
```

Nodes can be labels or dictionaries with `id`, `label`, `group`, `x` and `y`.
`layout` offers `tree`, `spring` (deterministic force layout) and `circle`.
Groups get palette colours and a legend; `directed=True` adds arrowheads.

![Tree and spring graph layouts](/img/network-graph-example.png)

## Sequence diagrams

```python
sequence_diagram(
    ["Browser", "API", "Database"],
    [
        ("Browser", "API", "GET /items"),
        ("API", "Database", "SELECT items"),
        ("Database", "API", "rows", "dashed"),
        ("API", "API", "format response"),
        ("API", "Browser", "200 JSON"),
    ],
    accent=["API"],
)
```

Messages are `(source, target, label)` or `(source, target, label, "dashed")`.
Use the same actor as source and target for a self-message loop.

![Sequence diagram](/img/sequence-example.png)

## Timelines and Gantt charts

```python
gantt(
    [
        {"name": "Data prep", "start": 0, "end": 1.5},
        {"name": "Baseline", "start": 1.0, "end": 2.5, "color": "#f3f3f3"},
        {"name": "Release", "start": 5.0, "end": 5.0},
    ],
    x_label="day",
    highlight=["Pruning sweep"],
)
```

Ranges are numeric (`start`, `end`). A task with `start == end` renders as a
milestone diamond. `timeline(...)` is an alias for `gantt(...)`.

![Gantt chart](/img/gantt-example.png)

## State machines

```python
state_machine(
    ["Idle", "Running", "Done", "Paused"],
    [("Idle", "Running", "start"), ("Running", "Done", "finish")],
    start="Idle",
    accept=["Done"],
)
```

States are placed around a circle. `start` adds an entry arrow and `accept`
draws double circles. Self-transitions become loops.

![State machine diagram](/img/state-machine-example.png)

## Memory layout and tensor shapes

```python
memory_layout([
    ("Tokenizer", 12),
    ("Embeddings", 40),
    ("KV cache", 28),
    ("Scratch", 20),
])
tensor_diagram(
    [32, 128, 768],
    labels=["batch", "tokens", "d_model"],
)
```

`memory_layout` draws contiguous proportional regions with labels and sizes.
`tensor_diagram` draws a 3D box with dimension annotations; extra dimensions
for rank greater than three are listed below the box.

![Memory layout and tensor shape panels](/img/memory-tensor-example.png)

## Matrix views

```python
sparse_matrix(pattern, cell_w=26, cell_h=26)
adjacency_matrix(
    adjacency,
    labels=["a", "b", "c", "d", "e", "f"],
    row_groups=["left", "left", "left", "right", "right", "right"],
    col_groups=["left", "left", "left", "right", "right", "right"],
    heatmap=False,
)
```

`sparse_matrix` plots nonzero positions as dots. `adjacency_matrix` wraps
`matrix` or `heatmap`, supports row and column group prefixes and highlights
edges.

![Sparse pattern and adjacency matrix](/img/matrix-views-example.png)

## Block matrices

```python
block_matrix(
    [
        ["Q", "K", "V"],
        ["QK^T", "softmax", "AV"],
        ["Out", "concat", "Proj"],
    ],
    row_labels=["inputs", "attention", "projection"],
    col_labels=["step 1", "step 2", "step 3"],
    cell_w=170,
    cell_h=74,
    highlight={(2, 0)},
)
```

Cells can be strings or dictionaries with `label`, `sub`, `color` and
`text_color`. Use `sub` for shapes or dimension notes.

![Block matrix diagram](/img/block-matrix-example.png)
