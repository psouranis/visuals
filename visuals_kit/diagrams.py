"""Diagrams: neural networks, graphs, sequences, timelines, state machines and tensors."""

from __future__ import annotations

import math

from .charts import _format_value, _nice_ticks, _tick_step
from .components import heatmap, matrix
from .core import (
    ACCENT,
    INK,
    LINE,
    LINE_SOFT,
    MUTED,
    PANEL,
    PANEL_2,
    SERIES_COLORS,
    TEXT,
    color_alpha,
    esc,
)
from .distributions import _legend_items


def _svg_open(width, height, background=PANEL):
    return (
        f'<svg viewBox="0 0 {width} {height}" width="100%" height="100%" '
        f'xmlns="http://www.w3.org/2000/svg" font-family="JetBrains Mono, monospace" '
        f'class="vk-chart" role="img">'
        f'<rect x="0" y="0" width="{width}" height="{height}" rx="12" fill="{background}" stroke="{LINE}"/>'
    )


def _normalize_choice_set(highlight, names):
    out = set()
    if highlight is None:
        return out
    if isinstance(highlight, (str, int)):
        highlight = [highlight]
    for item in highlight:
        if isinstance(item, int):
            out.add(item)
        elif item in names:
            out.add(names.index(item))
    return out


def neural_network(
    layers,
    *,
    layer_labels=None,
    width: int = 1120,
    height: int = 520,
    node_radius: float = 18.0,
    accent_layers=None,
    highlight_nodes=None,
    show_edges: bool = True,
    background: str = PANEL,
) -> str:
    """Layered neural network diagram."""

    if not layers:
        raise ValueError("neural_network needs at least one layer.")
    normalized = []
    for layer in layers:
        if isinstance(layer, int):
            normalized.append([""] * layer)
        else:
            normalized.append([str(node) for node in layer])
    if layer_labels is not None and len(layer_labels) != len(normalized):
        raise ValueError("layer_labels must match the number of layers.")
    accent_set = set()
    if accent_layers is not None:
        items = (
            [accent_layers] if isinstance(accent_layers, int) else list(accent_layers)
        )
        accent_set = {item for item in items if isinstance(item, int)}

    max_nodes = max(len(layer) for layer in normalized)
    left, right, top, bottom = 110, 110, 96, 46
    x0, x1 = left, width - right
    y0, y1 = top, height - bottom
    layer_x = []
    if len(normalized) == 1:
        layer_x = [(x0 + x1) / 2]
    else:
        layer_x = [
            x0 + (x1 - x0) * i / (len(normalized) - 1) for i in range(len(normalized))
        ]
    avail_h = y1 - y0
    spacing = min(92.0, avail_h / max(max_nodes - 1, 1)) if max_nodes > 1 else 0.0
    positions = []
    for li, layer in enumerate(normalized):
        n = len(layer)
        cy = (y0 + y1) / 2
        ypos = [cy + (i - (n - 1) / 2) * spacing for i in range(n)]
        positions.append([(layer_x[li], yy) for yy in ypos])

    bits = [_svg_open(width, height, background)]
    if layer_labels:
        for li, label in enumerate(layer_labels):
            if label:
                bits.append(
                    f'<text x="{layer_x[li]:.1f}" y="54" fill="{MUTED}" font-size="14" '
                    f'text-anchor="middle">{esc(label)}</text>'
                )
    if show_edges:
        for li in range(len(normalized) - 1):
            for xa, ya in positions[li]:
                for xb, yb in positions[li + 1]:
                    bits.append(
                        f'<line x1="{xa:.1f}" y1="{ya:.1f}" x2="{xb:.1f}" y2="{yb:.1f}" '
                        f'stroke="{LINE}" stroke-width="1.1" stroke-opacity="0.65"/>'
                    )
    highlight = set()
    if highlight_nodes:
        for layer_i, node_i in highlight_nodes:
            highlight.add((layer_i, node_i))
    for li, layer in enumerate(normalized):
        for ni, label in enumerate(layer):
            cx, cy = positions[li][ni]
            accent = li in accent_set
            if (li, ni) in highlight:
                fill, stroke, text_fill = ACCENT, ACCENT, INK
            elif accent:
                fill, stroke, text_fill = color_alpha(ACCENT, 0.22), ACCENT, TEXT
            else:
                fill, stroke, text_fill = PANEL_2, MUTED, TEXT
            bits.append(
                f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{node_radius:g}" fill="{fill}" '
                f'stroke="{stroke}" stroke-width="1.8"/>'
            )
            if label:
                font_size = (
                    11
                    if len(label) <= 3
                    else max(8, int(node_radius * 0.8 - len(label) * 0.5))
                )
                if len(label) <= 5:
                    bits.append(
                        f'<text x="{cx:.1f}" y="{cy + 4:.1f}" fill="{text_fill}" font-size="{font_size}" '
                        f'text-anchor="middle">{esc(label)}</text>'
                    )
                else:
                    bits.append(
                        f'<text x="{cx:.1f}" y="{cy + node_radius + 15:.1f}" fill="{MUTED}" font-size="11" '
                        f'text-anchor="middle">{esc(label)}</text>'
                    )
    bits.append("</svg>")
    return "".join(bits)


def _parse_graph(nodes, edges):
    ids = []
    labels = {}
    groups = {}
    explicit = {}
    if nodes and isinstance(nodes[0], dict):
        for node in nodes:
            nid = str(node.get("id", node.get("label", len(ids))))
            ids.append(nid)
            labels[nid] = str(node.get("label", nid))
            if node.get("group") is not None:
                groups[nid] = str(node["group"])
            if "x" in node and "y" in node:
                explicit[nid] = (float(node["x"]), float(node["y"]))
    else:
        for node in nodes:
            nid = str(node)
            ids.append(nid)
            labels[nid] = nid
    parsed_edges = []
    for edge in edges:
        if isinstance(edge, dict):
            src = str(edge["source"])
            dst = str(edge["target"])
            label = edge.get("label")
        else:
            src, dst = str(edge[0]), str(edge[1])
            label = str(edge[2]) if len(edge) > 2 and edge[2] is not None else None
        for node in (src, dst):
            if node not in labels:
                ids.append(node)
                labels[node] = node
        parsed_edges.append((src, dst, label))
    return ids, labels, groups, explicit, parsed_edges


def _layout_graph(ids, edges, layout, width, height):
    n = len(ids)
    if layout == "circle":
        radius = min(width, height) * 0.34
        return {
            nid: (
                width / 2
                + radius * math.cos(2 * math.pi * i / max(n, 1) - math.pi / 2),
                height / 2
                + radius * math.sin(2 * math.pi * i / max(n, 1) - math.pi / 2),
            )
            for i, nid in enumerate(ids)
        }
    if layout == "tree":
        adjacency = {nid: [] for nid in ids}
        for src, dst, _ in edges:
            if src in adjacency and dst in adjacency:
                adjacency[src].append(dst)
                adjacency[dst].append(src)
        root = ids[0]
        levels = {root: 0}
        queue = [root]
        order = [root]
        while queue:
            cur = queue.pop(0)
            for nxt in adjacency[cur]:
                if nxt not in levels:
                    levels[nxt] = levels[cur] + 1
                    order.append(nxt)
                    queue.append(nxt)
        for nid in ids:
            if nid not in levels:
                levels[nid] = max(levels.values(), default=0) + 1
                order.append(nid)
        by_level = {}
        for nid in order:
            by_level.setdefault(levels[nid], []).append(nid)
        max_level = max(by_level)
        positions = {}
        margin_x, margin_y = width * 0.12, height * 0.16
        for level, members in by_level.items():
            x = (
                width / 2
                if max_level == 0
                else margin_x + (width - 2 * margin_x) * level / max_level
            )
            m = len(members)
            for i, nid in enumerate(members):
                y = (
                    height / 2
                    if m == 1
                    else margin_y + (height - 2 * margin_y) * i / (m - 1)
                )
                positions[nid] = (x, y)
        return positions
    # Spring layout, deterministic.
    positions = {}
    radius = min(width, height) * 0.32
    for i, nid in enumerate(ids):
        angle = 2 * math.pi * i / max(n, 1)
        positions[nid] = [
            width / 2 + radius * math.cos(angle),
            height / 2 + radius * math.sin(angle),
        ]
    adjacency = {nid: set() for nid in ids}
    for src, dst, _ in edges:
        if src in adjacency and dst in adjacency:
            adjacency[src].add(dst)
            adjacency[dst].add(src)
    iterations = 140
    k = math.sqrt((width * height) / max(n, 1)) * 0.42
    for step in range(iterations):
        disp = {nid: [0.0, 0.0] for nid in ids}
        for i, a in enumerate(ids):
            ax, ay = positions[a]
            for j in range(i + 1, len(ids)):
                b = ids[j]
                bx, by = positions[b]
                dx, dy = ax - bx, ay - by
                dist = math.hypot(dx, dy) or 0.01
                force = k * k / dist
                ux, uy = dx / dist * force, dy / dist * force
                disp[a][0] += ux
                disp[a][1] += uy
                disp[b][0] -= ux
                disp[b][1] -= uy
        for src, dst, _ in edges:
            if src not in positions or dst not in positions:
                continue
            ax, ay = positions[src]
            bx, by = positions[dst]
            dx, dy = ax - bx, ay - by
            dist = math.hypot(dx, dy) or 0.01
            force = dist * dist / k
            ux, uy = dx / dist * force, dy / dist * force
            disp[src][0] -= ux
            disp[src][1] -= uy
            disp[dst][0] += ux
            disp[dst][1] += uy
        temp = max(1.0, width * 0.12 * (1 - step / iterations))
        for nid in ids:
            dx, dy = disp[nid]
            length = math.hypot(dx, dy) or 0.01
            scale = min(length, temp) / length
            positions[nid][0] = max(
                width * 0.09, min(width * 0.91, positions[nid][0] + dx * scale)
            )
            positions[nid][1] = max(
                height * 0.12, min(height * 0.88, positions[nid][1] + dy * scale)
            )
    return {nid: (p[0], p[1]) for nid, p in positions.items()}


def network_graph(
    nodes,
    edges,
    *,
    layout: str = "spring",
    width: int = 1120,
    height: int = 560,
    directed: bool = False,
    node_radius: float = 17.0,
    show_labels: bool = True,
    highlight=None,
    show_legend: bool = True,
    background: str = PANEL,
) -> str:
    """Graph, tree or trie diagram with circle, tree or spring layout."""

    ids, labels, groups, explicit, parsed_edges = _parse_graph(nodes, edges)
    if layout not in ("spring", "circle", "tree"):
        raise ValueError("layout must be 'spring', 'circle' or 'tree'.")
    positions = (
        explicit
        if len(explicit) == len(ids)
        else _layout_graph(ids, parsed_edges, layout, width, height)
    )
    highlight_set = _normalize_choice_set(highlight, ids)
    group_names = list(dict.fromkeys(groups.values())) if groups else []
    group_colors = {
        name: SERIES_COLORS[i % len(SERIES_COLORS)]
        for i, name in enumerate(group_names)
    }
    bits = [_svg_open(width, height, background)]
    for src, dst, label in parsed_edges:
        if src not in positions or dst not in positions:
            continue
        x1, y1 = positions[src]
        x2, y2 = positions[dst]
        dx, dy = x2 - x1, y2 - y1
        dist = math.hypot(dx, dy) or 1.0
        ux, uy = dx / dist, dy / dist
        sx, sy = x1 + ux * node_radius, y1 + uy * node_radius
        ex, ey = x2 - ux * node_radius, y2 - uy * node_radius
        bits.append(
            f'<line x1="{sx:.1f}" y1="{sy:.1f}" x2="{ex:.1f}" y2="{ey:.1f}" '
            f'stroke="{MUTED}" stroke-width="1.4" stroke-opacity="0.62"/>'
        )
        if directed:
            head = 8
            px, py = -uy, ux
            bits.append(
                f'<polygon points="{ex:.1f},{ey:.1f} {ex - ux * head + px * 4:.1f},{ey - uy * head + py * 4:.1f} '
                f'{ex - ux * head - px * 4:.1f},{ey - uy * head - py * 4:.1f}" fill="{MUTED}"/>'
            )
        if label:
            mx, my = (x1 + x2) / 2, (y1 + y2) / 2
            bits.append(
                f'<text x="{mx:.1f}" y="{my - 7:.1f}" fill="{MUTED}" font-size="11" '
                f'text-anchor="middle">{esc(label)}</text>'
            )
    for index, nid in enumerate(ids):
        x, y = positions[nid]
        if index in highlight_set or nid in highlight_set:
            fill, stroke, text_fill = ACCENT, ACCENT, INK
        elif nid in groups:
            color = group_colors[groups[nid]]
            fill, stroke, text_fill = color_alpha(color, 0.22), color, TEXT
        else:
            fill, stroke, text_fill = PANEL_2, MUTED, TEXT
        bits.append(
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{node_radius:g}" fill="{fill}" '
            f'stroke="{stroke}" stroke-width="1.8"/>'
        )
        if show_labels:
            label = labels.get(nid, nid)
            if len(label) <= 5:
                bits.append(
                    f'<text x="{x:.1f}" y="{y + 4:.1f}" fill="{text_fill}" font-size="11" '
                    f'text-anchor="middle">{esc(label)}</text>'
                )
            else:
                bits.append(
                    f'<text x="{x:.1f}" y="{y + node_radius + 15:.1f}" fill="{MUTED}" font-size="11" '
                    f'text-anchor="middle">{esc(label)}</text>'
                )
    if show_legend and group_names:
        entries = [(name, group_colors[name], "point") for name in group_names]
        bits.append(_legend_items(entries, width - 32, 28))
    bits.append("</svg>")
    return "".join(bits)


def sequence_diagram(
    actors,
    messages,
    *,
    width: int = 1120,
    height: int | None = None,
    accent=None,
    background: str = PANEL,
) -> str:
    """Sequence diagram with actor lifelines and labelled arrows."""

    actors = [str(a) for a in actors]
    if not actors:
        raise ValueError("sequence_diagram needs at least one actor.")
    if height is None:
        height = max(260, 128 + 48 * max(len(messages), 1))
    accent_set = _normalize_choice_set(accent, actors)
    left, right = 70, 70
    x0, x1 = left, width - right
    positions = {
        actor: (
            x0 + (x1 - x0) * i / max(len(actors) - 1, 1)
            if len(actors) > 1
            else width / 2
        )
        for i, actor in enumerate(actors)
    }
    top_box_y = 32
    box_h = 40
    bits = [_svg_open(width, height, background)]
    for i, actor in enumerate(actors):
        cx = positions[actor]
        box_w = max(86, min(190, len(actor) * 8.5 + 28))
        accent_box = i in accent_set
        fill = color_alpha(ACCENT, 0.20) if accent_box else PANEL_2
        stroke = ACCENT if accent_box else MUTED
        bits.append(
            f'<rect x="{cx - box_w / 2:.1f}" y="{top_box_y}" width="{box_w:.1f}" height="{box_h}" '
            f'rx="8" fill="{fill}" stroke="{stroke}" stroke-width="1.4"/>'
        )
        bits.append(
            f'<text x="{cx:.1f}" y="{top_box_y + 26}" fill="{TEXT}" font-size="13" '
            f'text-anchor="middle">{esc(actor)}</text>'
        )
        bits.append(
            f'<line x1="{cx:.1f}" y1="{top_box_y + box_h}" x2="{cx:.1f}" y2="{height - 28}" '
            f'stroke="{LINE}" stroke-width="1.4" stroke-dasharray="5 5"/>'
        )
    y = top_box_y + box_h + 40
    for msg in messages:
        if isinstance(msg, dict):
            src = str(msg.get("source", msg.get("from")))
            dst = str(msg.get("target", msg.get("to")))
            label = str(msg.get("label", ""))
            dashed = bool(msg.get("dashed", False))
        else:
            src = str(msg[0])
            dst = str(msg[1])
            label = str(msg[2]) if len(msg) > 2 else ""
            dashed = len(msg) > 3 and msg[3] == "dashed"
        if src not in positions or dst not in positions:
            raise ValueError("Message names an actor that is not in actors.")
        sx, dx = positions[src], positions[dst]
        dash_attr = ' stroke-dasharray="6 5"' if dashed else ""
        if src == dst:
            loop_w = 42
            bits.append(
                f'<path d="M {sx + 8:.1f} {y:.1f} C {sx + loop_w:.1f} {y - 8:.1f} '
                f'{sx + loop_w:.1f} {y + 24:.1f} {sx + 8:.1f} {y + 22:.1f}" fill="none" '
                f'stroke="{ACCENT}" stroke-width="1.8"{dash_attr}/>'
            )
            bits.append(
                f'<polygon points="{sx + 8:.1f},{y + 22:.1f} {sx + 17:.1f},{y + 20:.1f} '
                f'{sx + 14:.1f},{y + 30:.1f}" fill="{ACCENT}"/>'
            )
            bits.append(
                f'<text x="{sx + loop_w + 10:.1f}" y="{y + 14:.1f}" fill="{TEXT}" font-size="12">{esc(label)}</text>'
            )
        else:
            direction = 1 if dx > sx else -1
            start_x = sx + direction * 8
            end_x = dx - direction * 8
            bits.append(
                f'<line x1="{start_x:.1f}" y1="{y}" x2="{end_x:.1f}" y2="{y}" '
                f'stroke="{ACCENT}" stroke-width="1.8"{dash_attr}/>'
            )
            bits.append(
                f'<polygon points="{end_x:.1f},{y} {end_x - direction * 10:.1f},{y - 5} '
                f'{end_x - direction * 10:.1f},{y + 5}" fill="{ACCENT}"/>'
            )
            mid = (sx + dx) / 2
            bits.append(
                f'<text x="{mid:.1f}" y="{y - 9}" fill="{TEXT}" font-size="12" text-anchor="middle">{esc(label)}</text>'
            )
        y += 46
    bits.append("</svg>")
    return "".join(bits)


def gantt(
    tasks,
    *,
    width: int = 1120,
    height: int | None = None,
    x_label: str | None = "time",
    value_format=None,
    highlight=None,
    grid: bool = True,
    background: str = PANEL,
) -> str:
    """Horizontal Gantt chart or timeline from numeric start/end task ranges."""

    if not tasks:
        raise ValueError("gantt needs at least one task.")
    parsed = []
    for task in tasks:
        if isinstance(task, dict):
            name = str(task.get("name", task.get("label", "")))
            start = float(task.get("start"))
            end = float(task.get("end", start))
            color = task.get("color")
        else:
            name = str(task[0])
            start, end = float(task[1]), float(task[2])
            color = None
        parsed.append({"name": name, "start": start, "end": end, "color": color})
    if height is None:
        height = max(220, 86 + 38 * len(parsed))
    all_times = [t["start"] for t in parsed] + [t["end"] for t in parsed]
    lo, hi = min(all_times), max(all_times)
    if hi <= lo:
        hi = lo + 1.0
    max_label = max(len(t["name"]) for t in parsed)
    left = max(108, min(260, 28 + max_label * 8))
    right, top, bottom = 34, 26, 54
    x0, x1 = left, width - right
    y0, y1 = top, height - bottom
    plot_w, plot_h = x1 - x0, y1 - y0

    def X(value):
        return x0 + (value - lo) / (hi - lo) * plot_w

    highlight_set = _normalize_choice_set(highlight, [t["name"] for t in parsed])
    ticks = _nice_ticks(lo, hi, max(3, min(7, int(plot_w / 150))))
    step = _tick_step(ticks)
    bits = [_svg_open(width, height, background)]
    if grid:
        bits.append(f'<g stroke="{LINE_SOFT}" stroke-width="1">')
        for t in ticks:
            bits.append(f'<line x1="{X(t):.1f}" y1="{y0}" x2="{X(t):.1f}" y2="{y1}"/>')
        bits.append("</g>")
    bits.append(
        f'<line x1="{x0}" y1="{y1}" x2="{x1}" y2="{y1}" stroke="{MUTED}" stroke-width="1.4"/>'
    )
    bits.append(
        f'<line x1="{x0}" y1="{y0}" x2="{x0}" y2="{y1}" stroke="{MUTED}" stroke-width="1.4"/>'
    )
    slot = plot_h / len(parsed)
    bar_h = min(20.0, slot * 0.55)
    for i, task in enumerate(parsed):
        cy = y0 + slot * (i + 0.5)
        color = task["color"] or (
            ACCENT
            if i in highlight_set
            else SERIES_COLORS[(i + 1) % len(SERIES_COLORS)]
        )
        bits.append(
            f'<text x="{x0 - 12}" y="{cy + 4.5:.1f}" fill="{MUTED}" font-size="13" text-anchor="end">{esc(task["name"])}</text>'
        )
        if task["end"] <= task["start"]:
            cx = X(task["start"])
            bits.append(
                f'<polygon points="{cx:.1f},{cy - 7:.1f} {cx + 7:.1f},{cy:.1f} {cx:.1f},{cy + 7:.1f} '
                f'{cx - 7:.1f},{cy:.1f}" fill="{color}" stroke="{INK}" stroke-width="1"/>'
            )
        else:
            bx = X(task["start"])
            bw = max(X(task["end"]) - bx, 2.0)
            bits.append(
                f'<rect x="{bx:.1f}" y="{cy - bar_h / 2:.1f}" width="{bw:.1f}" height="{bar_h:.1f}" '
                f'rx="4" fill="{color_alpha(color, 0.72)}" stroke="{color}" stroke-width="1.2"/>'
            )
    bits.append(f'<g fill="{MUTED}" font-size="13" text-anchor="middle">')
    for t in ticks:
        bits.append(
            f'<text x="{X(t):.1f}" y="{y1 + 22}">{esc(_format_value(t, value_format, step))}</text>'
        )
    bits.append("</g>")
    if x_label:
        bits.append(
            f'<text x="{x0 + plot_w / 2:.1f}" y="{height - 14}" fill="{MUTED}" font-size="13" text-anchor="middle">{esc(x_label)}</text>'
        )
    bits.append("</svg>")
    return "".join(bits)


def timeline(tasks, **kwargs) -> str:
    """Alias for gantt()."""
    return gantt(tasks, **kwargs)


def memory_layout(
    regions,
    *,
    width: int = 1120,
    height: int = 340,
    x_label: str | None = "memory addresses",
    value_format=None,
    background: str = PANEL,
    highlight=None,
) -> str:
    """Contiguous memory layout strip from named regions and sizes."""

    if not regions:
        raise ValueError("memory_layout needs at least one region.")
    parsed = []
    for region in regions:
        if isinstance(region, dict):
            name = str(region.get("name", ""))
            size = float(region.get("size"))
            color = region.get("color")
        else:
            name = str(region[0])
            size = float(region[1])
            color = region[2] if len(region) > 2 else None
        if size <= 0:
            raise ValueError("Region sizes must be positive.")
        parsed.append({"name": name, "size": size, "color": color})
    total = sum(r["size"] for r in parsed)
    highlight_set = _normalize_choice_set(highlight, [r["name"] for r in parsed])
    left, right, top, bottom = 54, 34, 82, 64
    x0, x1, y0, y1 = left, width - right, top, height - bottom
    bar_h = min(76.0, (y1 - y0) * 0.5)
    by = (y0 + y1) / 2 - bar_h / 2
    bits = [_svg_open(width, height, background)]
    bits.append(
        f'<text x="{x0}" y="40" fill="{MUTED}" font-size="13">{esc(x_label or "")}</text>'
    )
    cursor = float(x0)
    for i, region in enumerate(parsed):
        seg_w = region["size"] / total * (x1 - x0)
        color = region["color"] or (
            ACCENT
            if i in highlight_set
            else (SERIES_COLORS[(i + 1) % len(SERIES_COLORS)] if i % 2 else MUTED)
        )
        fill = color_alpha(color, 0.30) if i not in highlight_set else ACCENT
        stroke = ACCENT if i in highlight_set else color
        text_fill = INK if i in highlight_set else TEXT
        bits.append(
            f'<rect x="{cursor:.1f}" y="{by:.1f}" width="{max(seg_w - 2, 1):.1f}" height="{bar_h:.1f}" '
            f'rx="5" fill="{fill}" stroke="{stroke}" stroke-width="1.3"/>'
        )
        if seg_w > 54:
            bits.append(
                f'<text x="{cursor + seg_w / 2:.1f}" y="{by + bar_h / 2 - 3:.1f}" fill="{text_fill}" '
                f'font-size="12" text-anchor="middle">{esc(region["name"])}</text>'
            )
            bits.append(
                f'<text x="{cursor + seg_w / 2:.1f}" y="{by + bar_h / 2 + 14:.1f}" fill="{text_fill if i in highlight_set else MUTED}" '
                f'font-size="11" text-anchor="middle">{esc(_format_value(region["size"], value_format))}</text>'
            )
        else:
            bits.append(
                f'<text x="{cursor + seg_w / 2:.1f}" y="{by - 10:.1f}" fill="{MUTED}" '
                f'font-size="10" text-anchor="middle">{esc(region["name"])}</text>'
            )
        cursor += seg_w
    bits.append(
        f'<text x="{x0}" y="{height - 24}" fill="{MUTED}" font-size="12">0</text>'
    )
    bits.append(
        f'<text x="{x1}" y="{height - 24}" fill="{MUTED}" font-size="12" text-anchor="end">{esc(_format_value(total, value_format))}</text>'
    )
    bits.append("</svg>")
    return "".join(bits)


def tensor_diagram(
    shape,
    *,
    labels=None,
    width: int = 1120,
    height: int = 360,
    color: str = ACCENT,
    background: str = PANEL,
) -> str:
    """Tensor shape diagram with a 3D box and labelled dimensions."""

    shape = [int(v) for v in shape]
    if not shape:
        raise ValueError("shape must have at least one dimension.")
    if labels is None:
        labels = [f"dim {i}" for i in range(len(shape))]
    labels = [str(v) for v in labels]
    if len(labels) != len(shape):
        raise ValueError("labels must match the number of dimensions.")
    bits = [_svg_open(width, height, background)]
    if len(shape) == 1:
        w, h = min(520, width - 180), 80
        x, y = (width - w) / 2, (height - h) / 2 - 10
        bits.append(
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{w}" height="{h}" rx="8" fill="{color_alpha(color, 0.22)}" stroke="{color}" stroke-width="1.6"/>'
        )
        bits.append(
            f'<text x="{width / 2:.1f}" y="{y + h / 2 + 5:.1f}" fill="{TEXT}" font-size="16" text-anchor="middle">{esc(labels[0])} = {shape[0]}</text>'
        )
        bits.append("</svg>")
        return "".join(bits)
    bw = min(300.0, width * 0.30)
    bh = min(190.0, height * 0.52)
    depth = min(120.0, width * 0.12)
    cx = width * 0.46
    cy = height * 0.52
    x0 = cx - bw / 2 - depth / 2
    y0 = cy - bh / 2 - depth / 2
    # back box shifted by (-depth, -depth)
    bx, by = x0 - depth * 0.2, y0 - depth * 0.7
    fx, fy = x0 + depth * 0.6, y0 + depth * 0.5
    bits.append(
        f'<path d="M {bx:.1f} {by:.1f} L {bx + bw:.1f} {by:.1f} L {bx + bw:.1f} {by + bh:.1f} '
        f'L {bx:.1f} {by + bh:.1f} Z" fill="{color_alpha(color, 0.08)}" stroke="{MUTED}" stroke-width="1.1" stroke-opacity="0.55"/>'
    )
    bits.append(
        f'<path d="M {fx:.1f} {fy:.1f} L {fx + bw:.1f} {fy:.1f} L {fx + bw:.1f} {fy + bh:.1f} '
        f'L {fx:.1f} {fy + bh:.1f} Z" fill="{color_alpha(color, 0.22)}" stroke="{color}" stroke-width="1.6"/>'
    )
    bits.append(
        f'<path d="M {bx:.1f} {by:.1f} L {bx + bw:.1f} {by:.1f} L {fx + bw:.1f} {fy:.1f} '
        f'L {fx:.1f} {fy:.1f} Z" fill="{color_alpha(color, 0.32)}" stroke="{color}" stroke-width="1.4"/>'
    )
    bits.append(
        f'<path d="M {bx + bw:.1f} {by:.1f} L {fx + bw:.1f} {fy:.1f} L {fx + bw:.1f} {fy + bh:.1f} '
        f'L {bx + bw:.1f} {by + bh:.1f} Z" fill="{color_alpha(color, 0.16)}" stroke="{MUTED}" stroke-width="1.2"/>'
    )
    # dimension annotations
    bits.append(
        f'<text x="{fx + bw / 2:.1f}" y="{fy + bh + 28:.1f}" fill="{MUTED}" font-size="13" text-anchor="middle">{esc(labels[0])} = {shape[0]}</text>'
    )
    bits.append(
        f'<text transform="translate({fx - 22:.1f} {fy + bh / 2:.1f}) rotate(-90)" fill="{MUTED}" font-size="13" text-anchor="middle">{esc(labels[1])} = {shape[1]}</text>'
    )
    bits.append(
        f'<text x="{fx + bw + depth * 0.55:.1f}" y="{fy - depth * 0.25:.1f}" fill="{MUTED}" font-size="13" text-anchor="start">{esc(labels[2])} = {shape[2]}</text>'
    )
    # dimension arrows
    bits.append(
        f'<line x1="{fx:.1f}" y1="{fy + bh + 8:.1f}" x2="{fx + bw:.1f}" y2="{fy + bh + 8:.1f}" '
        f'stroke="{ACCENT}" stroke-width="1.4"/>'
        f'<polygon points="{fx:.1f},{fy + bh + 8:.1f} {fx + 8:.1f},{fy + bh + 4:.1f} {fx + 8:.1f},{fy + bh + 12:.1f}" fill="{ACCENT}"/>'
        f'<polygon points="{fx + bw:.1f},{fy + bh + 8:.1f} {fx + bw - 8:.1f},{fy + bh + 4:.1f} {fx + bw - 8:.1f},{fy + bh + 12:.1f}" fill="{ACCENT}"/>'
    )
    if len(shape) > 3:
        extra = "   ".join(f"{labels[i]} = {shape[i]}" for i in range(3, len(shape)))
        bits.append(
            f'<text x="{width / 2:.1f}" y="{height - 26}" fill="{MUTED}" font-size="13" text-anchor="middle">{esc(extra)}</text>'
        )
    bits.append("</svg>")
    return "".join(bits)


def state_machine(
    states,
    transitions,
    *,
    start=None,
    accept=None,
    width: int = 1120,
    height: int = 560,
    state_radius: float = 40.0,
    background: str = PANEL,
) -> str:
    """State machine drawn in a circular layout."""

    state_ids = []
    state_labels = {}
    for state in states:
        if isinstance(state, dict):
            sid = str(state.get("id", state.get("label", len(state_ids))))
            state_ids.append(sid)
            state_labels[sid] = str(state.get("label", sid))
        else:
            sid = str(state)
            state_ids.append(sid)
            state_labels[sid] = sid
    if not state_ids:
        raise ValueError("state_machine needs at least one state.")
    accept_set = {str(v) for v in (accept or [])}
    center_x, center_y = width / 2, height / 2 + 8
    radius_x, radius_y = min(width * 0.34, 360), min(height * 0.32, 170)
    positions = {}
    for i, sid in enumerate(state_ids):
        if len(state_ids) == 1:
            positions[sid] = (center_x, center_y)
        else:
            angle = 2 * math.pi * i / len(state_ids) - math.pi / 2
            positions[sid] = (
                center_x + radius_x * math.cos(angle),
                center_y + radius_y * math.sin(angle),
            )
    bits = [_svg_open(width, height, background)]
    if start is not None:
        s = str(start)
        if s not in positions:
            raise ValueError("start must be one of the states.")
        sx, sy = positions[s]
        # Arrow from outside towards the start state.
        bits.append(
            f'<line x1="{sx - state_radius * 2.1:.1f}" y1="{sy:.1f}" x2="{sx - state_radius - 4:.1f}" y2="{sy:.1f}" '
            f'stroke="{ACCENT}" stroke-width="1.8"/>'
        )
        bits.append(
            f'<polygon points="{sx - state_radius:.1f},{sy:.1f} {sx - state_radius - 11:.1f},{sy - 5:.1f} '
            f'{sx - state_radius - 11:.1f},{sy + 5:.1f}" fill="{ACCENT}"/>'
        )
    for sid in state_ids:
        cx, cy = positions[sid]
        bits.append(
            f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{state_radius:g}" fill="{PANEL_2}" '
            f'stroke="{MUTED}" stroke-width="1.8"/>'
        )
        if sid in accept_set:
            bits.append(
                f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{state_radius - 5:g}" fill="none" '
                f'stroke="{ACCENT}" stroke-width="1.5"/>'
            )
        bits.append(
            f'<text x="{cx:.1f}" y="{cy + 4.5:.1f}" fill="{TEXT}" font-size="12" text-anchor="middle">{esc(state_labels[sid])}</text>'
        )
    parsed_transitions = []
    pair_usage = {}
    for transition in transitions:
        if isinstance(transition, dict):
            src, dst = str(transition["source"]), str(transition["target"])
            label = str(transition.get("label", ""))
        else:
            src, dst = str(transition[0]), str(transition[1])
            label = str(transition[2]) if len(transition) > 2 else ""
        if src not in positions or dst not in positions:
            raise ValueError("Transition names an unknown state.")
        parsed_transitions.append((src, dst, label))
        key = tuple(sorted((src, dst))) if src != dst else (src, src)
        pair_usage[key] = pair_usage.get(key, 0) + 1
    for src, dst, label in parsed_transitions:
        key = tuple(sorted((src, dst))) if src != dst else (src, src)
        x1, y1 = positions[src]
        x2, y2 = positions[dst]
        if src == dst:
            loop_y = y1 - state_radius - 8
            bits.append(
                f'<path d="M {x1 - 14:.1f} {y1 - state_radius + 6:.1f} '
                f"C {x1 - 26:.1f} {loop_y - 28:.1f} {x1 + 26:.1f} {loop_y - 28:.1f} "
                f'{x1 + 14:.1f} {y1 - state_radius + 6:.1f}" fill="none" stroke="{ACCENT}" stroke-width="1.8"/>'
            )
            bits.append(
                f'<polygon points="{x1 + 14:.1f},{y1 - state_radius + 6:.1f} '
                f'{x1 + 8:.1f},{y1 - state_radius - 4:.1f} {x1 + 21:.1f},{y1 - state_radius - 3:.1f}" fill="{ACCENT}"/>'
            )
            bits.append(
                f'<text x="{x1:.1f}" y="{loop_y - 32:.1f}" fill="{MUTED}" font-size="11" text-anchor="middle">{esc(label)}</text>'
            )
            continue
        dx, dy = x2 - x1, y2 - y1
        dist = math.hypot(dx, dy) or 1.0
        ux, uy = dx / dist, dy / dist
        nx, ny = -uy, ux
        offset = 46.0 if pair_usage.get(key, 0) > 1 else 0.0
        mid_x, mid_y = (x1 + x2) / 2 + nx * offset, (y1 + y2) / 2 + ny * offset
        start_x, start_y = x1 + ux * state_radius, y1 + uy * state_radius
        end_x, end_y = x2 - ux * state_radius, y2 - uy * state_radius
        if offset:
            # trim curve endpoints roughly by controlling quadratic curve
            ctrl_x, ctrl_y = mid_x, mid_y
            # endpoints of quadratic bezier approximated along chord; keep control point
            bits.append(
                f'<path d="M {start_x:.1f} {start_y:.1f} Q {ctrl_x:.1f} {ctrl_y:.1f} {end_x:.1f} {end_y:.1f}" '
                f'fill="none" stroke="{ACCENT}" stroke-width="1.7"/>'
            )
            # arrowhead oriented along vector from control to end
            vx, vy = end_x - ctrl_x, end_y - ctrl_y
        else:
            bits.append(
                f'<line x1="{start_x:.1f}" y1="{start_y:.1f}" x2="{end_x:.1f}" y2="{end_y:.1f}" '
                f'stroke="{ACCENT}" stroke-width="1.7"/>'
            )
            vx, vy = end_x - start_x, end_y - start_y
        vlen = math.hypot(vx, vy) or 1.0
        vx, vy = vx / vlen, vy / vlen
        px, py = -vy, vx
        head = 10
        bits.append(
            f'<polygon points="{end_x:.1f},{end_y:.1f} {end_x - vx * head + px * 4.5:.1f},{end_y - vy * head + py * 4.5:.1f} '
            f'{end_x - vx * head - px * 4.5:.1f},{end_y - vy * head - py * 4.5:.1f}" fill="{ACCENT}"/>'
        )
        label_x = (start_x + end_x) / 2 + nx * (offset if offset else 0) * 0.6
        label_y = (start_y + end_y) / 2 + ny * (offset if offset else 0) * 0.6 - 8
        bits.append(
            f'<text x="{label_x:.1f}" y="{label_y:.1f}" fill="{MUTED}" font-size="11" text-anchor="middle">{esc(label)}</text>'
        )
    bits.append("</svg>")
    return "".join(bits)


def block_matrix(
    blocks,
    *,
    row_labels=None,
    col_labels=None,
    cell_w: int = 112,
    cell_h: int = 64,
    gap: int = 6,
    caption: str | None = None,
    highlight=None,
) -> str:
    """Block matrix diagram with optional per-cell colours and labels."""

    rows = [list(row) for row in blocks]
    if not rows:
        raise ValueError("block_matrix needs at least one row.")
    ncols = max(len(row) for row in rows)
    for row in rows:
        row.extend([""] * (ncols - len(row)))
    nrows = len(rows)
    highlight_set = set()
    if highlight is not None:
        if callable(highlight):
            pass
        else:
            if (
                isinstance(highlight, (tuple, list))
                and len(highlight) == 2
                and all(isinstance(v, int) for v in highlight)
            ):
                highlight_set = {tuple(highlight)}
            else:
                highlight_set = set(highlight)
    bits = ['<div class="vk-matrix-wrap">']
    if caption:
        bits.append(f'<div class="vk-matrix-cap">{esc(caption)}</div>')
    columns = (
        "auto " if row_labels is not None else ""
    ) + f"repeat({ncols}, {cell_w}px)"
    bits.append(
        f'<div class="vk-matrix-grid" style="grid-template-columns:{columns};gap:{gap}px">'
    )
    if col_labels is not None:
        if row_labels is not None:
            bits.append("<div></div>")
        for label in col_labels:
            bits.append(f'<div class="vk-matrix-col-label">{esc(label)}</div>')
    for ri, row in enumerate(rows):
        if row_labels is not None:
            bits.append(
                f'<div class="vk-matrix-label" style="height:{cell_h}px">{esc(row_labels[ri])}</div>'
            )
        for ci, cell in enumerate(row):
            if isinstance(cell, dict):
                label = str(cell.get("label", ""))
                sub = cell.get("sub")
                color = cell.get("color")
                text_color = cell.get("text_color", TEXT)
            else:
                label = str(cell)
                sub = None
                color = None
                text_color = TEXT
            is_highlight = (ri, ci) in highlight_set or (
                callable(highlight) and highlight(ri, ci, cell)
            )
            if is_highlight:
                bg, fg, border = ACCENT, INK, ACCENT
            elif color:
                bg, fg, border = color, text_color, "rgba(255,255,255,0.2)"
            else:
                bg = PANEL_2 if (ri + ci) % 2 == 0 else "#3f3f46"
                fg = TEXT
                border = "rgba(255,255,255,0.13)"
            content = esc(label)
            if sub is not None:
                content += f'<span class="vk-block-sub">{esc(sub)}</span>'
            bits.append(
                f'<div class="vk-matrix-cell vk-block-cell" style="width:{cell_w}px;height:{cell_h}px;'
                f'background:{bg};color:{fg};border:1px solid {border}">{content}</div>'
            )
    bits.append("</div></div>")
    return "".join(bits)


def sparse_matrix(
    pattern,
    *,
    row_labels=None,
    col_labels=None,
    cell_w: int = 22,
    cell_h: int = 22,
    caption: str | None = "Sparse matrix pattern",
    **kwargs,
):
    """Sparse matrix pattern view using matrix()."""

    def fmt(value):
        try:
            numeric = float(value)
        except (TypeError, ValueError):
            return ""
        return "●" if numeric else ""

    def high(row, col, value):
        try:
            return bool(float(value))
        except (TypeError, ValueError):
            return bool(value)

    return matrix(
        pattern,
        row_labels=row_labels,
        col_labels=col_labels,
        cell_w=cell_w,
        cell_h=cell_h,
        fmt=fmt,
        highlight=high,
        highlight_color=ACCENT,
        highlight_text=INK,
        base_color=PANEL_2,
        caption=caption,
        **kwargs,
    )


def adjacency_matrix(
    adjacency,
    *,
    labels=None,
    row_groups=None,
    col_groups=None,
    heatmap: bool = False,
    fmt=None,
    caption: str | None = None,
    **kwargs,
):
    """Adjacency matrix with optional row and column group labels."""

    rows = [list(row) for row in adjacency]
    n = len(rows)
    if any(len(row) != n for row in rows):
        raise ValueError("adjacency must be a square matrix.")
    if labels is None:
        labels = [str(i) for i in range(n)]
    row_labels = [
        f"{row_groups[i]}: {labels[i]}" if row_groups is not None else str(labels[i])
        for i in range(n)
    ]
    col_labels = [
        f"{col_groups[i]}: {labels[i]}" if col_groups is not None else str(labels[i])
        for i in range(n)
    ]
    if heatmap:
        return heatmap(
            rows,
            row_labels=row_labels,
            col_labels=col_labels,
            fmt=fmt,
            caption=caption,
            **kwargs,
        )
    return matrix(
        rows,
        row_labels=row_labels,
        col_labels=col_labels,
        fmt=fmt,
        caption=caption,
        highlight=lambda r, c, v: bool(v),
        highlight_color=ACCENT,
        highlight_text=INK,
        base_color=PANEL_2,
        **kwargs,
    )
