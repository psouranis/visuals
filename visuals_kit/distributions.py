"""Distribution charts: histograms, box plots, violins, ECDF, QQ and forest plots."""

from __future__ import annotations

import math
import statistics

from .charts import _format_value, _nice_ticks, _tick_step
from .core import (
    ACCENT,
    INK,
    LINE,
    LINE_SOFT,
    MUTED,
    PANEL,
    SERIES_COLORS,
    TEXT,
    color_alpha,
    esc,
)


def _quantile(sorted_values, q):
    if not sorted_values:
        raise ValueError("Cannot compute a quantile of an empty list.")
    if len(sorted_values) == 1:
        return float(sorted_values[0])
    pos = (len(sorted_values) - 1) * q
    low = math.floor(pos)
    high = math.ceil(pos)
    if low == high:
        return float(sorted_values[low])
    weight = pos - low
    return float(sorted_values[low] * (1 - weight) + sorted_values[high] * weight)


def _normalize_groups(groups, labels=None):
    if isinstance(groups, dict):
        items = [(str(k), [float(v) for v in vals]) for k, vals in groups.items()]
    else:
        groups = [list(g) for g in groups]
        if labels is None:
            labels = [f"group {i + 1}" for i in range(len(groups))]
        if len(labels) != len(groups):
            raise ValueError("labels must match the number of groups.")
        items = [
            (str(label), [float(v) for v in vals])
            for label, vals in zip(labels, groups)
        ]
    if not items:
        raise ValueError("At least one group is required.")
    if any(not vals for _, vals in items):
        raise ValueError("Each group needs at least one value.")
    return items


def _normalize_series_items(series=None, values=None):
    if series is None:
        if values is None:
            raise ValueError("Provide values= or series=.")
        series = [{"name": None, "values": list(values)}]
    elif isinstance(series, dict):
        series = [{"name": name, "values": list(vals)} for name, vals in series.items()]
    out = []
    for index, item in enumerate(series):
        if isinstance(item, dict):
            name = item.get("name")
            vals = item.get("values")
            color = item.get("color")
        else:
            name, vals, color = None, item, None
        if vals is None:
            raise ValueError("Each series needs values.")
        vals = [float(v) for v in vals]
        if not vals:
            raise ValueError("Series cannot be empty.")
        if color is None:
            color = SERIES_COLORS[index % len(SERIES_COLORS)]
        out.append({"name": name, "values": vals, "color": color})
    return out


def _gaussian_kde(values, grid, bandwidth=None):
    n = len(values)
    if n < 2:
        return [0.0 for _ in grid]
    mean = sum(values) / n
    std = (sum((v - mean) ** 2 for v in values) / (n - 1)) ** 0.5
    if std == 0:
        std = 1.0
    if bandwidth is None or bandwidth <= 0:
        bandwidth = 1.06 * std * (n ** (-0.2))
    bandwidth = max(bandwidth, 1e-9)
    norm = 1.0 / (n * bandwidth * math.sqrt(2 * math.pi))
    out = []
    for x in grid:
        total = 0.0
        for v in values:
            z = (x - v) / bandwidth
            total += math.exp(-0.5 * z * z)
        out.append(total * norm)
    return out


def _legend_items(entries, x_right, y_top):
    """entries: list of (label, color, kind) with kind bar/line/point/box."""
    if not entries:
        return ""
    row_h = 22
    label_w = max(len(label) for label, _, _ in entries) * 7.4
    box_w = 46 + label_w + 18
    box_h = len(entries) * row_h + 14
    x = x_right - box_w
    y = y_top
    bits = [
        f'<rect x="{x:.1f}" y="{y:.1f}" width="{box_w:.1f}" height="{box_h:.1f}" '
        f'rx="8" fill="rgba(71,71,78,0.86)" stroke="{LINE}"/>'
    ]
    for i, (label, color, kind) in enumerate(entries):
        cy = y + 17 + i * row_h
        if kind == "bar":
            bits.append(
                f'<rect x="{x + 12:.1f}" y="{cy - 5:.1f}" width="24" height="10" rx="2" fill="{color}"/>'
            )
        elif kind == "point":
            bits.append(
                f'<circle cx="{x + 24:.1f}" cy="{cy:.1f}" r="4.5" fill="{color}" stroke="{INK}" stroke-width="1"/>'
            )
        elif kind == "dash":
            bits.append(
                f'<line x1="{x + 12:.1f}" y1="{cy:.1f}" x2="{x + 38:.1f}" y2="{cy:.1f}" '
                f'stroke="{color}" stroke-width="2.2" stroke-dasharray="5 4"/>'
            )
        else:
            bits.append(
                f'<line x1="{x + 12:.1f}" y1="{cy:.1f}" x2="{x + 38:.1f}" y2="{cy:.1f}" '
                f'stroke="{color}" stroke-width="2.2"/>'
            )
        bits.append(
            f'<text x="{x + 46:.1f}" y="{cy + 4:.1f}" fill="{TEXT}" font-size="12">{esc(label)}</text>'
        )
    return "".join(bits)


def _svg_open(width, height, background=PANEL):
    return (
        f'<svg viewBox="0 0 {width} {height}" width="100%" height="100%" '
        f'xmlns="http://www.w3.org/2000/svg" font-family="JetBrains Mono, monospace" '
        f'class="vk-chart" role="img">'
        f'<rect x="0" y="0" width="{width}" height="{height}" rx="12" fill="{background}" stroke="{LINE}"/>'
    )


def histogram(
    values=None,
    *,
    series=None,
    bins=20,
    kde=True,
    density=True,
    width: int = 1120,
    height: int = 440,
    x_range=None,
    y_range=None,
    x_label: str | None = None,
    y_label: str | None = None,
    x_format=None,
    y_format=None,
    show_legend: bool = True,
    grid: bool = True,
    colors=None,
    background: str = PANEL,
    bandwidth=None,
) -> str:
    """Overlaid histogram with optional Gaussian KDE curves.

    Pass `values` for one sample or `series=[{"name", "values"}, ...]` for
    several. With `density=True` (default), bars and KDE curves are scaled as
    probability densities so the area sums to one.
    """

    items = _normalize_series_items(series, values)
    if colors:
        for i, item in enumerate(items):
            if (
                i < len(colors)
                and item["color"] == SERIES_COLORS[i % len(SERIES_COLORS)]
            ):
                item["color"] = colors[i]
    all_values = [v for item in items for v in item["values"]]
    if x_range is not None:
        xlo, xhi = map(float, x_range)
    else:
        xlo, xhi = min(all_values), max(all_values)
        if xhi <= xlo:
            xlo, xhi = xlo - 0.5, xhi + 0.5
        pad = (xhi - xlo) * 0.04
        xlo, xhi = xlo - pad, xhi + pad
    if isinstance(bins, int):
        if bins < 1:
            raise ValueError("bins must be positive.")
        edges = [xlo + (xhi - xlo) * i / bins for i in range(bins + 1)]
    else:
        edges = [float(v) for v in bins]
        bins = len(edges) - 1
    n_bins = len(edges) - 1
    bin_width = (edges[-1] - edges[0]) / n_bins if n_bins else 1.0

    histograms = []
    grid_points = [xlo + (xhi - xlo) * i / 160 for i in range(161)]
    max_y = 0.0
    for item in items:
        vals = item["values"]
        counts = [0] * n_bins
        for value in vals:
            if edges[0] <= value <= edges[-1]:
                idx = min(n_bins - 1, max(0, int((value - edges[0]) / bin_width)))
                counts[idx] += 1
        if density:
            scale = len(vals) * bin_width
            heights = [c / scale if scale else 0.0 for c in counts]
            kde_y = _gaussian_kde(vals, grid_points, bandwidth) if kde else None
        else:
            heights = [float(c) for c in counts]
            kde_y = _gaussian_kde(vals, grid_points, bandwidth) if kde else None
            if kde_y:
                kde_y = [v * len(vals) * bin_width for v in kde_y]
        histograms.append({"item": item, "heights": heights, "kde": kde_y})
        max_y = max([max_y] + heights + (kde_y or [0.0]))

    if y_range is not None:
        ylo, yhi = map(float, y_range)
    else:
        ylo = 0.0
        yhi = max_y * 1.12 if max_y > 0 else 1.0
    xlo, xhi = edges[0], edges[-1]

    left, right, top, bottom = 76, 28, 24, 64 if x_label else 48
    x0, x1 = left, width - right
    y0, y1 = top, height - bottom
    plot_w, plot_h = x1 - x0, y1 - y0

    def X(value):
        return x0 + (value - xlo) / (xhi - xlo) * plot_w

    def Y(value):
        return y1 - (value - ylo) / (yhi - ylo) * plot_h

    xticks = _nice_ticks(xlo, xhi, max(3, min(7, int(plot_w / 150))))
    yticks = _nice_ticks(ylo, yhi, 5)
    xstep, ystep = _tick_step(xticks), _tick_step(yticks)
    bits = [_svg_open(width, height, background)]
    if grid:
        bits.append(f'<g stroke="{LINE_SOFT}" stroke-width="1">')
        for t in xticks:
            bits.append(f'<line x1="{X(t):.1f}" y1="{y0}" x2="{X(t):.1f}" y2="{y1}"/>')
        for t in yticks:
            bits.append(f'<line x1="{x0}" y1="{Y(t):.1f}" x2="{x1}" y2="{Y(t):.1f}"/>')
        bits.append("</g>")
    bits.append(
        f'<line x1="{x0}" y1="{y1}" x2="{x1}" y2="{y1}" stroke="{MUTED}" stroke-width="1.4"/>'
    )
    bits.append(
        f'<line x1="{x0}" y1="{y0}" x2="{x0}" y2="{y1}" stroke="{MUTED}" stroke-width="1.4"/>'
    )

    opacity = 0.55 if len(items) > 1 else 0.72
    for entry in histograms:
        item = entry["item"]
        color = item["color"]
        for i, h in enumerate(entry["heights"]):
            if h <= 0:
                continue
            bx = X(edges[i])
            bw = X(edges[i + 1]) - bx
            by = Y(h)
            bits.append(
                f'<rect x="{bx:.1f}" y="{by:.1f}" width="{max(bw - 1, 0.5):.1f}" height="{y1 - by:.1f}" '
                f'rx="2" fill="{color_alpha(color, opacity)}" stroke="{color}" stroke-opacity="0.7" stroke-width="1"/>'
            )
        if entry["kde"]:
            pts = " ".join(
                f"{X(x):.1f},{Y(max(v, ylo)):.1f}"
                for x, v in zip(grid_points, entry["kde"])
            )
            bits.append(
                f'<polyline points="{pts}" fill="none" stroke="{color}" stroke-width="2.4" '
                f'stroke-linejoin="round" stroke-linecap="round"/>'
            )

    bits.append(f'<g fill="{MUTED}" font-size="13" text-anchor="end">')
    for t in yticks:
        bits.append(
            f'<text x="{x0 - 10}" y="{Y(t) + 4.5:.1f}">{esc(_format_value(t, y_format, ystep))}</text>'
        )
    bits.append("</g>")
    bits.append(f'<g fill="{MUTED}" font-size="13" text-anchor="middle">')
    for t in xticks:
        bits.append(
            f'<text x="{X(t):.1f}" y="{y1 + 23}">{esc(_format_value(t, x_format, xstep))}</text>'
        )
    bits.append("</g>")
    if x_label:
        bits.append(
            f'<text x="{x0 + plot_w / 2:.1f}" y="{height - 16}" fill="{MUTED}" font-size="13" text-anchor="middle">{esc(x_label)}</text>'
        )
    if y_label:
        cy = y0 + plot_h / 2
        bits.append(
            f'<text transform="translate(20 {cy:.1f}) rotate(-90)" fill="{MUTED}" font-size="13" '
            f'text-anchor="middle">{esc(y_label)}</text>'
        )
    if show_legend and len([i for i in items if i.get("name")]) > 1:
        entries = []
        for item in items:
            if item.get("name"):
                entries.append((item["name"], item["color"], "line" if kde else "bar"))
        bits.append(_legend_items(entries, x1 - 10, y0 + 10))
    bits.append("</svg>")
    return "".join(bits)


def boxplot(
    groups,
    *,
    labels=None,
    width: int = 1120,
    height: int = 440,
    y_range=None,
    y_label: str | None = None,
    x_label: str | None = None,
    show_outliers: bool = True,
    show_legend: bool = True,
    grid: bool = True,
    y_format=None,
    colors=None,
    background: str = PANEL,
) -> str:
    """Vertical box-and-whisker plot for one or more groups."""

    items = _normalize_groups(groups, labels)
    stats = []
    all_values = []
    for name, vals in items:
        ordered = sorted(vals)
        q1 = _quantile(ordered, 0.25)
        median = _quantile(ordered, 0.5)
        q3 = _quantile(ordered, 0.75)
        iqr = q3 - q1
        low_fence = q1 - 1.5 * iqr
        high_fence = q3 + 1.5 * iqr
        inner = [v for v in ordered if low_fence <= v <= high_fence]
        whisker_low = inner[0] if inner else q1
        whisker_high = inner[-1] if inner else q3
        outliers = [v for v in ordered if v < whisker_low or v > whisker_high]
        stats.append(
            {
                "name": name,
                "q1": q1,
                "median": median,
                "q3": q3,
                "low": whisker_low,
                "high": whisker_high,
                "outliers": outliers,
            }
        )
        all_values += vals + [whisker_low, whisker_high]
    if y_range is not None:
        ylo, yhi = map(float, y_range)
    else:
        ylo, yhi = min(all_values), max(all_values)
        if yhi <= ylo:
            ylo, yhi = ylo - 0.5, yhi + 0.5
        pad = (yhi - ylo) * 0.06
        ylo, yhi = ylo - pad, yhi + pad

    left, right, top, bottom = 76, 28, 24, 58 if x_label else 46
    x0, x1 = left, width - right
    y0, y1 = top, height - bottom
    plot_w, plot_h = x1 - x0, y1 - y0

    def Y(value):
        return y1 - (value - ylo) / (yhi - ylo) * plot_h

    yticks = _nice_ticks(ylo, yhi, 5)
    ystep = _tick_step(yticks)
    bits = [_svg_open(width, height, background)]
    if grid:
        bits.append(f'<g stroke="{LINE_SOFT}" stroke-width="1">')
        for t in yticks:
            bits.append(f'<line x1="{x0}" y1="{Y(t):.1f}" x2="{x1}" y2="{Y(t):.1f}"/>')
        bits.append("</g>")
    bits.append(
        f'<line x1="{x0}" y1="{y1}" x2="{x1}" y2="{y1}" stroke="{MUTED}" stroke-width="1.4"/>'
    )
    bits.append(
        f'<line x1="{x0}" y1="{y0}" x2="{x0}" y2="{y1}" stroke="{MUTED}" stroke-width="1.4"/>'
    )
    bits.append(f'<g fill="{MUTED}" font-size="13" text-anchor="end">')
    for t in yticks:
        bits.append(
            f'<text x="{x0 - 10}" y="{Y(t) + 4.5:.1f}">{esc(_format_value(t, y_format, ystep))}</text>'
        )
    bits.append("</g>")

    slot = plot_w / len(stats)
    box_w = min(92.0, slot * 0.46)
    for i, st in enumerate(stats):
        color = (
            colors[i % len(colors)]
            if colors and i < len(colors)
            else SERIES_COLORS[i % len(SERIES_COLORS)]
        )
        cx = x0 + slot * (i + 0.5)
        yq1, yq3, ymed = Y(st["q1"]), Y(st["q3"]), Y(st["median"])
        ylow, yhigh = Y(st["low"]), Y(st["high"])
        bits.append(
            f'<rect x="{cx - box_w / 2:.1f}" y="{yq3:.1f}" width="{box_w:.1f}" height="{max(yq1 - yq3, 0.8):.1f}" '
            f'rx="5" fill="{color_alpha(color, 0.22)}" stroke="{color}" stroke-width="1.8"/>'
        )
        bits.append(
            f'<line x1="{cx - box_w * 0.23:.1f}" y1="{ymed:.1f}" x2="{cx + box_w * 0.23:.1f}" y2="{ymed:.1f}" '
            f'stroke="{TEXT}" stroke-width="2.6" stroke-linecap="round"/>'
        )
        bits.append(
            f'<line x1="{cx:.1f}" y1="{yq3:.1f}" x2="{cx:.1f}" y2="{yhigh:.1f}" stroke="{color}" stroke-width="1.6"/>'
        )
        bits.append(
            f'<line x1="{cx:.1f}" y1="{yq1:.1f}" x2="{cx:.1f}" y2="{ylow:.1f}" stroke="{color}" stroke-width="1.6"/>'
        )
        for wy in (yhigh, ylow):
            bits.append(
                f'<line x1="{cx - box_w * 0.2:.1f}" y1="{wy:.1f}" x2="{cx + box_w * 0.2:.1f}" y2="{wy:.1f}" '
                f'stroke="{color}" stroke-width="1.6" stroke-linecap="round"/>'
            )
        if show_outliers:
            for outlier in st["outliers"]:
                bits.append(
                    f'<circle cx="{cx:.1f}" cy="{Y(outlier):.1f}" r="3.4" fill="{color}" '
                    f'stroke="{INK}" stroke-width="1"/>'
                )
        bits.append(
            f'<text x="{cx:.1f}" y="{y1 + 24}" fill="{MUTED}" font-size="13" text-anchor="middle">{esc(st["name"])}</text>'
        )
    if x_label:
        bits.append(
            f'<text x="{x0 + plot_w / 2:.1f}" y="{height - 14}" fill="{MUTED}" font-size="13" text-anchor="middle">{esc(x_label)}</text>'
        )
    if y_label:
        cy = y0 + plot_h / 2
        bits.append(
            f'<text transform="translate(20 {cy:.1f}) rotate(-90)" fill="{MUTED}" font-size="13" '
            f'text-anchor="middle">{esc(y_label)}</text>'
        )
    if show_legend and len(stats) > 1:
        entries = []
        for i, st in enumerate(stats):
            color = (
                colors[i % len(colors)]
                if colors and i < len(colors)
                else SERIES_COLORS[i % len(SERIES_COLORS)]
            )
            entries.append((st["name"], color, "box"))
        # box legend swatch falls back to line style
        bits.append(
            _legend_items(
                [(label, c, "line") for label, c, _ in entries], x1 - 10, y0 + 10
            )
        )
    bits.append("</svg>")
    return "".join(bits)


def violin(
    groups,
    *,
    labels=None,
    width: int = 1120,
    height: int = 440,
    y_range=None,
    y_label: str | None = None,
    x_label: str | None = None,
    bandwidth=None,
    show_box: bool = True,
    grid: bool = True,
    y_format=None,
    colors=None,
    background: str = PANEL,
) -> str:
    """Vertical violin plot with optional inner box and median dot."""

    items = _normalize_groups(groups, labels)
    all_values = [v for _, vals in items for v in vals]
    if y_range is not None:
        ylo, yhi = map(float, y_range)
    else:
        ylo, yhi = min(all_values), max(all_values)
        if yhi <= ylo:
            ylo, yhi = ylo - 0.5, yhi + 0.5
        pad = (yhi - ylo) * 0.07
        ylo, yhi = ylo - pad, yhi + pad

    left, right, top, bottom = 76, 28, 24, 58 if x_label else 46
    x0, x1 = left, width - right
    y0, y1 = top, height - bottom
    plot_w, plot_h = x1 - x0, y1 - y0

    def Y(value):
        return y1 - (value - ylo) / (yhi - ylo) * plot_h

    yticks = _nice_ticks(ylo, yhi, 5)
    ystep = _tick_step(yticks)
    bits = [_svg_open(width, height, background)]
    if grid:
        bits.append(f'<g stroke="{LINE_SOFT}" stroke-width="1">')
        for t in yticks:
            bits.append(f'<line x1="{x0}" y1="{Y(t):.1f}" x2="{x1}" y2="{Y(t):.1f}"/>')
        bits.append("</g>")
    bits.append(
        f'<line x1="{x0}" y1="{y1}" x2="{x1}" y2="{y1}" stroke="{MUTED}" stroke-width="1.4"/>'
    )
    bits.append(
        f'<line x1="{x0}" y1="{y0}" x2="{x0}" y2="{y1}" stroke="{MUTED}" stroke-width="1.4"/>'
    )
    bits.append(f'<g fill="{MUTED}" font-size="13" text-anchor="end">')
    for t in yticks:
        bits.append(
            f'<text x="{x0 - 10}" y="{Y(t) + 4.5:.1f}">{esc(_format_value(t, y_format, ystep))}</text>'
        )
    bits.append("</g>")

    grid_n = 80
    grid_values = [ylo + (yhi - ylo) * i / grid_n for i in range(grid_n + 1)]
    slot = plot_w / len(items)
    max_w = min(90.0, slot * 0.42)
    for i, (name, vals) in enumerate(items):
        color = (
            colors[i % len(colors)]
            if colors and i < len(colors)
            else SERIES_COLORS[i % len(SERIES_COLORS)]
        )
        density = _gaussian_kde(vals, grid_values, bandwidth)
        peak = max(density) or 1.0
        widths = [d / peak * max_w for d in density]
        cx = x0 + slot * (i + 0.5)
        right_pts = [(cx + w, Y(v)) for v, w in zip(grid_values, widths)]
        left_pts = [(cx - w, Y(v)) for v, w in zip(grid_values, widths)]
        path = (
            "M "
            + " L ".join(
                f"{px:.1f} {py:.1f}" for px, py in right_pts + list(reversed(left_pts))
            )
            + " Z"
        )
        bits.append(
            f'<path d="{path}" fill="{color_alpha(color, 0.20)}" stroke="{color}" stroke-width="1.8"/>'
        )
        ordered = sorted(vals)
        q1, median, q3 = (
            _quantile(ordered, 0.25),
            _quantile(ordered, 0.5),
            _quantile(ordered, 0.75),
        )
        if show_box:
            box_w = 10
            bits.append(
                f'<rect x="{cx - box_w / 2:.1f}" y="{Y(q3):.1f}" width="{box_w}" height="{max(Y(q1) - Y(q3), 0.8):.1f}" '
                f'rx="2" fill="{PANEL}" stroke="{TEXT}" stroke-width="1"/>'
            )
            bits.append(
                f'<line x1="{cx:.1f}" y1="{Y(min(ordered)):.1f}" x2="{cx:.1f}" y2="{Y(max(ordered)):.1f}" stroke="{TEXT}" stroke-width="1" stroke-opacity="0.65"/>'
            )
        bits.append(
            f'<circle cx="{cx:.1f}" cy="{Y(median):.1f}" r="3.5" fill="{TEXT}" stroke="{INK}" stroke-width="1"/>'
        )
        bits.append(
            f'<text x="{cx:.1f}" y="{y1 + 24}" fill="{MUTED}" font-size="13" text-anchor="middle">{esc(name)}</text>'
        )
    if x_label:
        bits.append(
            f'<text x="{x0 + plot_w / 2:.1f}" y="{height - 14}" fill="{MUTED}" font-size="13" text-anchor="middle">{esc(x_label)}</text>'
        )
    if y_label:
        cy = y0 + plot_h / 2
        bits.append(
            f'<text transform="translate(20 {cy:.1f}) rotate(-90)" fill="{MUTED}" font-size="13" '
            f'text-anchor="middle">{esc(y_label)}</text>'
        )
    bits.append("</svg>")
    return "".join(bits)


def ecdf(
    values=None,
    *,
    series=None,
    width: int = 1120,
    height: int = 440,
    x_range=None,
    y_range=None,
    x_label: str | None = None,
    y_label: str = "ECDF",
    x_format=None,
    y_format=None,
    show_legend: bool = True,
    grid: bool = True,
    colors=None,
    background: str = PANEL,
) -> str:
    """Empirical cumulative distribution function for one or more samples."""

    items = _normalize_series_items(series, values)
    all_values = [v for item in items for v in item["values"]]
    if x_range is not None:
        xlo, xhi = map(float, x_range)
    else:
        xlo, xhi = min(all_values), max(all_values)
        if xhi <= xlo:
            xlo, xhi = xlo - 0.5, xhi + 0.5
        pad = (xhi - xlo) * 0.04
        xlo, xhi = xlo - pad, xhi + pad
    if y_range is not None:
        ylo, yhi = map(float, y_range)
    else:
        ylo, yhi = 0.0, 1.05

    left, right, top, bottom = 76, 28, 24, 64 if x_label else 48
    x0, x1 = left, width - right
    y0, y1 = top, height - bottom
    plot_w, plot_h = x1 - x0, y1 - y0

    def X(value):
        return x0 + (value - xlo) / (xhi - xlo) * plot_w

    def Y(value):
        return y1 - (value - ylo) / (yhi - ylo) * plot_h

    xticks = _nice_ticks(xlo, xhi, max(3, min(7, int(plot_w / 150))))
    yticks = [0.0, 0.25, 0.5, 0.75, 1.0]
    xstep = _tick_step(xticks)
    bits = [_svg_open(width, height, background)]
    if grid:
        bits.append(f'<g stroke="{LINE_SOFT}" stroke-width="1">')
        for t in xticks:
            bits.append(f'<line x1="{X(t):.1f}" y1="{y0}" x2="{X(t):.1f}" y2="{y1}"/>')
        for t in yticks:
            bits.append(f'<line x1="{x0}" y1="{Y(t):.1f}" x2="{x1}" y2="{Y(t):.1f}"/>')
        bits.append("</g>")
    bits.append(
        f'<line x1="{x0}" y1="{y1}" x2="{x1}" y2="{y1}" stroke="{MUTED}" stroke-width="1.4"/>'
    )
    bits.append(
        f'<line x1="{x0}" y1="{y0}" x2="{x0}" y2="{y1}" stroke="{MUTED}" stroke-width="1.4"/>'
    )

    for index, item in enumerate(items):
        color = item["color"] or SERIES_COLORS[index % len(SERIES_COLORS)]
        ordered = sorted(item["values"])
        n = len(ordered)
        pts = [(X(ordered[0]), Y(0.0))]
        for i, value in enumerate(ordered):
            pts.append((X(value), Y((i + 1) / n)))
        path = f"M {pts[0][0]:.1f} {pts[0][1]:.1f} " + " ".join(
            f"L {px:.1f} {py:.1f}" for px, py in pts[1:]
        )
        bits.append(
            f'<path d="{path}" fill="none" stroke="{color}" stroke-width="2.3" '
            f'stroke-linejoin="round" stroke-linecap="round"/>'
        )
    bits.append(f'<g fill="{MUTED}" font-size="13" text-anchor="end">')
    for t in yticks:
        label = _format_value(t, y_format or "{:.0%}", None)
        bits.append(f'<text x="{x0 - 10}" y="{Y(t) + 4.5:.1f}">{esc(label)}</text>')
    bits.append("</g>")
    bits.append(f'<g fill="{MUTED}" font-size="13" text-anchor="middle">')
    for t in xticks:
        bits.append(
            f'<text x="{X(t):.1f}" y="{y1 + 23}">{esc(_format_value(t, x_format, xstep))}</text>'
        )
    bits.append("</g>")
    if x_label:
        bits.append(
            f'<text x="{x0 + plot_w / 2:.1f}" y="{height - 16}" fill="{MUTED}" font-size="13" text-anchor="middle">{esc(x_label)}</text>'
        )
    if y_label:
        cy = y0 + plot_h / 2
        bits.append(
            f'<text transform="translate(20 {cy:.1f}) rotate(-90)" fill="{MUTED}" font-size="13" '
            f'text-anchor="middle">{esc(y_label)}</text>'
        )
    if show_legend:
        entries = []
        for index, item in enumerate(items):
            if item.get("name"):
                color = item["color"] or SERIES_COLORS[index % len(SERIES_COLORS)]
                entries.append((item["name"], color, "line"))
        bits.append(_legend_items(entries, x1 - 10, y0 + 10))
    bits.append("</svg>")
    return "".join(bits)


def qq_plot(
    values,
    *,
    reference="normal",
    width: int = 1120,
    height: int = 440,
    x_label: str = "theoretical quantiles",
    y_label: str = "sample quantiles",
    show_line: bool = True,
    grid: bool = True,
    color: str = ACCENT,
    background: str = PANEL,
) -> str:
    """Quantile-quantile plot against a normal or uniform reference."""

    ordered = sorted(float(v) for v in values)
    n = len(ordered)
    if n < 2:
        raise ValueError("qq_plot needs at least two values.")
    probs = [(i + 0.5) / n for i in range(n)]
    if callable(reference):
        theoretical = [float(reference(p)) for p in probs]
    elif reference == "normal":
        normal = statistics.NormalDist()
        theoretical = [normal.inv_cdf(p) for p in probs]
    elif reference == "uniform":
        theoretical = list(probs)
    else:
        raise ValueError(
            "reference must be 'normal', 'uniform' or a quantile callable."
        )
    if len(theoretical) != n:
        raise ValueError("reference callable must return one quantile per probability.")

    xlo, xhi = min(theoretical), max(theoretical)
    ylo, yhi = min(ordered), max(ordered)
    if xhi <= xlo:
        xlo, xhi = xlo - 1, xhi + 1
    if yhi <= ylo:
        ylo, yhi = ylo - 1, yhi + 1
    padx, pady = (xhi - xlo) * 0.07, (yhi - ylo) * 0.07
    xlo, xhi, ylo, yhi = xlo - padx, xhi + padx, ylo - pady, yhi + pady

    left, right, top, bottom = 76, 28, 24, 64
    x0, x1 = left, width - right
    y0, y1 = top, height - bottom
    plot_w, plot_h = x1 - x0, y1 - y0

    def X(value):
        return x0 + (value - xlo) / (xhi - xlo) * plot_w

    def Y(value):
        return y1 - (value - ylo) / (yhi - ylo) * plot_h

    xticks = _nice_ticks(xlo, xhi, max(3, min(7, int(plot_w / 150))))
    yticks = _nice_ticks(ylo, yhi, 5)
    xstep, ystep = _tick_step(xticks), _tick_step(yticks)
    bits = [_svg_open(width, height, background)]
    if grid:
        bits.append(f'<g stroke="{LINE_SOFT}" stroke-width="1">')
        for t in xticks:
            bits.append(f'<line x1="{X(t):.1f}" y1="{y0}" x2="{X(t):.1f}" y2="{y1}"/>')
        for t in yticks:
            bits.append(f'<line x1="{x0}" y1="{Y(t):.1f}" x2="{x1}" y2="{Y(t):.1f}"/>')
        bits.append("</g>")
    bits.append(
        f'<line x1="{x0}" y1="{y1}" x2="{x1}" y2="{y1}" stroke="{MUTED}" stroke-width="1.4"/>'
    )
    bits.append(
        f'<line x1="{x0}" y1="{y0}" x2="{x0}" y2="{y1}" stroke="{MUTED}" stroke-width="1.4"/>'
    )
    if show_line:
        q1x, q3x = _quantile(theoretical, 0.25), _quantile(theoretical, 0.75)
        q1y, q3y = _quantile(ordered, 0.25), _quantile(ordered, 0.75)
        if abs(q3x - q1x) > 1e-12:
            slope = (q3y - q1y) / (q3x - q1x)
            intercept = q1y - slope * q1x
            start_x, end_x = xlo, xhi
            start_y, end_y = slope * start_x + intercept, slope * end_x + intercept
            bits.append(
                f'<line x1="{X(start_x):.1f}" y1="{Y(start_y):.1f}" x2="{X(end_x):.1f}" y2="{Y(end_y):.1f}" '
                f'stroke="{ACCENT}" stroke-width="1.8" stroke-dasharray="6 5" stroke-opacity="0.8"/>'
            )
    for tx, sy in zip(theoretical, ordered):
        bits.append(
            f'<circle cx="{X(tx):.1f}" cy="{Y(sy):.1f}" r="4.4" fill="{color}" '
            f'stroke="{INK}" stroke-width="1"/>'
        )
    bits.append(f'<g fill="{MUTED}" font-size="13" text-anchor="end">')
    for t in yticks:
        bits.append(
            f'<text x="{x0 - 10}" y="{Y(t) + 4.5:.1f}">{esc(_format_value(t, None, ystep))}</text>'
        )
    bits.append("</g>")
    bits.append(f'<g fill="{MUTED}" font-size="13" text-anchor="middle">')
    for t in xticks:
        bits.append(
            f'<text x="{X(t):.1f}" y="{y1 + 23}">{esc(_format_value(t, None, xstep))}</text>'
        )
    bits.append("</g>")
    bits.append(
        f'<text x="{x0 + plot_w / 2:.1f}" y="{height - 16}" fill="{MUTED}" font-size="13" text-anchor="middle">{esc(x_label)}</text>'
    )
    cy = y0 + plot_h / 2
    bits.append(
        f'<text transform="translate(20 {cy:.1f}) rotate(-90)" fill="{MUTED}" font-size="13" '
        f'text-anchor="middle">{esc(y_label)}</text>'
    )
    bits.append("</svg>")
    return "".join(bits)


def forest_plot(
    labels,
    estimates,
    *,
    lower=None,
    upper=None,
    reference: float = 0.0,
    width: int = 1120,
    height: int | None = None,
    x_range=None,
    value_format=None,
    highlight=None,
    x_label: str | None = None,
    grid: bool = True,
    background: str = PANEL,
) -> str:
    """Forest plot for estimates with confidence intervals."""

    labels = [str(label) for label in labels]
    estimates = [float(v) for v in estimates]
    n = len(labels)
    if len(estimates) != n or n == 0:
        raise ValueError("labels and estimates must have the same non-zero length.")
    if lower is None:
        lower = estimates
    if upper is None:
        upper = estimates
    lower = [float(v) for v in lower]
    upper = [float(v) for v in upper]
    if len(lower) != n or len(upper) != n:
        raise ValueError("lower and upper must match estimates length.")
    highlight_set = set()
    if highlight is not None:
        if isinstance(highlight, (str, int)):
            highlight = [highlight]
        for item in highlight:
            if isinstance(item, int):
                highlight_set.add(item)
            elif item in labels:
                highlight_set.add(labels.index(item))

    if x_range is not None:
        xlo, xhi = map(float, x_range)
    else:
        xlo = min(lower + [reference])
        xhi = max(upper + [reference])
        if xhi <= xlo:
            xlo, xhi = xlo - 1, xhi + 1
        pad = (xhi - xlo) * 0.08
        xlo, xhi = xlo - pad, xhi + pad
    if height is None:
        height = max(260, 96 + 38 * n)
    max_label = max(len(label) for label in labels)
    left = max(96, min(260, 30 + max_label * 8))
    right, top, bottom = 92, 26, 58
    x0, x1 = left, width - right
    y0, y1 = top, height - bottom
    plot_w, plot_h = x1 - x0, y1 - y0

    def X(value):
        return x0 + (value - xlo) / (xhi - xlo) * plot_w

    xticks = _nice_ticks(xlo, xhi, max(3, min(7, int(plot_w / 150))))
    xstep = _tick_step(xticks)
    bits = [_svg_open(width, height, background)]
    if grid:
        bits.append(f'<g stroke="{LINE_SOFT}" stroke-width="1">')
        for t in xticks:
            bits.append(f'<line x1="{X(t):.1f}" y1="{y0}" x2="{X(t):.1f}" y2="{y1}"/>')
        bits.append("</g>")
    bits.append(
        f'<line x1="{x0}" y1="{y1}" x2="{x1}" y2="{y1}" stroke="{MUTED}" stroke-width="1.4"/>'
    )
    bits.append(
        f'<line x1="{x0}" y1="{y0}" x2="{x0}" y2="{y1}" stroke="{MUTED}" stroke-width="1.4"/>'
    )
    if xlo <= reference <= xhi:
        bits.append(
            f'<line x1="{X(reference):.1f}" y1="{y0}" x2="{X(reference):.1f}" y2="{y1}" '
            f'stroke="{ACCENT}" stroke-width="1.5" stroke-dasharray="5 5" stroke-opacity="0.75"/>'
        )
    slot = plot_h / n
    for i, (label, est, lo, hi) in enumerate(zip(labels, estimates, lower, upper)):
        cy = y0 + slot * (i + 0.5)
        color = ACCENT if i in highlight_set else TEXT
        bits.append(
            f'<line x1="{x0:.1f}" y1="{cy:.1f}" x2="{x1:.1f}" y2="{cy:.1f}" stroke="{LINE_SOFT}" stroke-width="1"/>'
        )
        bits.append(
            f'<line x1="{X(lo):.1f}" y1="{cy:.1f}" x2="{X(hi):.1f}" y2="{cy:.1f}" '
            f'stroke="{color}" stroke-width="1.8" stroke-linecap="round"/>'
        )
        for edge in (lo, hi):
            bits.append(
                f'<line x1="{X(edge):.1f}" y1="{cy - 5:.1f}" x2="{X(edge):.1f}" y2="{cy + 5:.1f}" '
                f'stroke="{color}" stroke-width="1.8" stroke-linecap="round"/>'
            )
        bits.append(
            f'<circle cx="{X(est):.1f}" cy="{cy:.1f}" r="4.6" fill="{color}" stroke="{INK}" stroke-width="1"/>'
        )
        bits.append(
            f'<text x="{x0 - 12}" y="{cy + 4.5:.1f}" fill="{MUTED}" font-size="13" text-anchor="end">{esc(label)}</text>'
        )
        text_x = min(x1 - 4, max(x0 + 4, X(hi) + 8))
        anchor = "end" if X(hi) + 8 > x1 - 72 else "start"
        if anchor == "end":
            text_x = x1 - 4
        bits.append(
            f'<text x="{text_x:.1f}" y="{cy + 4.5:.1f}" fill="{color}" font-size="12" text-anchor="{anchor}">'
            f"{esc(_format_value(est, value_format))}</text>"
        )
    bits.append(f'<g fill="{MUTED}" font-size="13" text-anchor="middle">')
    for t in xticks:
        bits.append(
            f'<text x="{X(t):.1f}" y="{y1 + 23}">{esc(_format_value(t, value_format, xstep))}</text>'
        )
    bits.append("</g>")
    if x_label:
        bits.append(
            f'<text x="{x0 + plot_w / 2:.1f}" y="{height - 14}" fill="{MUTED}" font-size="13" text-anchor="middle">{esc(x_label)}</text>'
        )
    bits.append("</svg>")
    return "".join(bits)
