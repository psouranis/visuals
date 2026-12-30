"""Reusable SVG line graphs and bar plots for the visuals kit."""

from __future__ import annotations

import math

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

DEFAULT_BAR = "#8f8f9b"


def _format_value(value, fmt=None, step=None) -> str:
    if callable(fmt):
        return str(fmt(value))
    if isinstance(fmt, str):
        return fmt.format(value) if "{" in fmt else format(value, fmt)
    if step:
        abs_step = abs(step)
        if abs_step >= 1000:
            return f"{value:,.0f}"
        if abs_step >= 1:
            return f"{value:.0f}"
        decimals = min(6, max(0, -math.floor(math.log10(abs_step))))
        return f"{value:.{decimals}f}"
    if value == 0:
        return "0"
    if float(value).is_integer():
        return f"{value:.0f}"
    return f"{value:.3g}"


def _nice_ticks(lo: float, hi: float, target: int = 5) -> list[float]:
    if not math.isfinite(lo) or not math.isfinite(hi):
        return []
    if hi <= lo:
        return [lo]
    span = hi - lo
    raw = span / max(target, 1)
    mag = 10 ** math.floor(math.log10(raw))
    norm = raw / mag
    if norm <= 1:
        step = mag
    elif norm <= 2:
        step = 2 * mag
    elif norm <= 2.5:
        step = 2.5 * mag
    elif norm <= 5:
        step = 5 * mag
    else:
        step = 10 * mag
    start = math.ceil((lo - step * 1e-9) / step) * step
    ticks = []
    value = start
    while value <= hi + step * 1e-9:
        rounded = 0.0 if abs(value) < step * 1e-9 else round(value, 12)
        ticks.append(rounded)
        value += step
    return ticks or [lo]


def _tick_step(ticks: list[float]) -> float | None:
    if len(ticks) < 2:
        return None
    diffs = [abs(ticks[i + 1] - ticks[i]) for i in range(len(ticks) - 1)]
    diffs = [d for d in diffs if d > 0]
    return min(diffs) if diffs else None


def _normalize_err(err, n, name):
    if err is None:
        return None
    if isinstance(err, (int, float)):
        value = abs(float(err))
        return ([value] * n, [value] * n)
    if (
        isinstance(err, tuple)
        and len(err) == 2
        and isinstance(err[0], (list, tuple))
        and isinstance(err[1], (list, tuple))
    ):
        lower = [abs(float(v)) for v in err[0]]
        upper = [abs(float(v)) for v in err[1]]
        if len(lower) != n or len(upper) != n:
            raise ValueError(f"{name} low/high lists must match the data length.")
        return (lower, upper)
    values = [abs(float(v)) for v in err]
    if len(values) != n:
        raise ValueError(
            f"{name} must be a number, a list of numbers, or a (low, high) pair of lists."
        )
    return (values, values)


def _normalize_line_series(series, colors):
    if isinstance(series, dict):
        series = [series]
    normalized = []
    for index, item in enumerate(series):
        if not isinstance(item, dict):
            raise ValueError("Each line_chart series must be a dict.")
        if "y" not in item:
            raise ValueError("Each line_chart series needs a 'y' list.")
        y = [float(v) for v in item["y"]]
        x = [float(v) for v in item.get("x", range(len(y)))]
        if len(x) != len(y):
            raise ValueError("series x and y must have the same length.")
        band = item.get("band")
        if (
            band is None
            and item.get("y_low") is not None
            and item.get("y_high") is not None
        ):
            band = (item["y_low"], item["y_high"])
        if band is not None:
            low = [float(v) for v in band[0]]
            high = [float(v) for v in band[1]]
            if len(low) != len(y) or len(high) != len(y):
                raise ValueError("band low/high must match y length.")
            band = (low, high)
        yerr = _normalize_err(item.get("yerr"), len(y), "yerr")
        xerr = _normalize_err(item.get("xerr"), len(y), "xerr")
        color = item.get("color")
        if color is None:
            color = (
                colors[index % len(colors)]
                if colors
                else SERIES_COLORS[index % len(SERIES_COLORS)]
            )
        normalized.append(
            {
                "name": item.get("name"),
                "x": x,
                "y": y,
                "band": band,
                "xerr": xerr,
                "yerr": yerr,
                "color": color,
                "line": item.get("line", True),
                "markers": item.get("markers", False),
                "width": float(item.get("width", 2.5)),
                "dash": item.get("dash"),
                "marker_size": float(item.get("marker_size", 4.5)),
                "band_opacity": float(item.get("band_opacity", 0.20)),
                "error_width": float(item.get("error_width", 1.5)),
                "cap_size": float(item.get("cap_size", 4.0)),
            }
        )
    if not normalized:
        raise ValueError("line_chart needs at least one series.")
    return normalized


def _line_legend(entries, x_right, y_top):
    """entries: list of (label, color, kind) where kind is line/point/dash."""
    if not entries:
        return ""
    row_h = 22
    label_w = max(len(label) for label, _, _ in entries) * 7.4
    box_w = 44 + label_w + 18
    box_h = len(entries) * row_h + 14
    x = x_right - box_w
    y = y_top
    bits = [
        f'<rect x="{x:.1f}" y="{y:.1f}" width="{box_w:.1f}" height="{box_h:.1f}" '
        f'rx="8" fill="rgba(71,71,78,0.86)" stroke="{LINE}"/>'
    ]
    for i, (label, color, kind) in enumerate(entries):
        cy = y + 17 + i * row_h
        if kind == "point":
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


def line_chart(
    series,
    *,
    width: int = 1120,
    height: int = 440,
    x_range=None,
    y_range=None,
    x_ticks=None,
    y_ticks=None,
    x_format=None,
    y_format=None,
    x_label: str | None = None,
    y_label: str | None = None,
    show_legend: bool = True,
    grid: bool = True,
    colors=None,
    background: str = PANEL,
    padding: float = 0.04,
) -> str:
    """Render a line graph as an SVG string.

    Each series is a dict:
      {"name": "...", "x": [...], "y": [...], "band": (low, high),
       "yerr": [...], "xerr": [...],
       "color": "#ccc0fc", "dash": "5 4", "markers": True, "line": True,
       "width": 2.5, "band_opacity": 0.20}

    `x` defaults to 0..len(y)-1. `band` draws a confidence/uncertainty band.
    `yerr` and `xerr` draw error bars or whiskers; they accept a number, a
    list of symmetric errors, or a `(lower_errors, upper_errors)` pair.
    """

    items = _normalize_line_series(series, colors)
    all_x = [x for s in items for x in s["x"]]
    all_y = [y for s in items for y in s["y"]]
    for s in items:
        if s["band"]:
            all_y += s["band"][0] + s["band"][1]
        if s["yerr"]:
            all_y += [y - e for y, e in zip(s["y"], s["yerr"][0])]
            all_y += [y + e for y, e in zip(s["y"], s["yerr"][1])]
        if s["xerr"]:
            all_x += [x - e for x, e in zip(s["x"], s["xerr"][0])]
            all_x += [x + e for x, e in zip(s["x"], s["xerr"][1])]

    if x_range is not None:
        xlo, xhi = map(float, x_range)
    else:
        xlo, xhi = min(all_x), max(all_x)
        if xhi <= xlo:
            xlo, xhi = xlo - 0.5, xhi + 0.5
        pad = (xhi - xlo) * padding
        xlo, xhi = xlo - pad, xhi + pad
    if y_range is not None:
        ylo, yhi = map(float, y_range)
    else:
        ylo, yhi = min(all_y), max(all_y)
        if yhi <= ylo:
            ylo, yhi = ylo - 0.5, yhi + 0.5
        pad = (yhi - ylo) * padding
        ylo, yhi = ylo - pad, yhi + pad
    if xhi <= xlo:
        xhi = xlo + 1
    if yhi <= ylo:
        yhi = ylo + 1

    left = 76
    right = 28
    top = 24
    bottom = 64 if x_label else 48
    x0, x1 = left, width - right
    y0, y1 = top, height - bottom
    plot_w, plot_h = x1 - x0, y1 - y0

    def X(value):
        return x0 + (value - xlo) / (xhi - xlo) * plot_w

    def Y(value):
        return y1 - (value - ylo) / (yhi - ylo) * plot_h

    xticks = (
        [float(v) for v in x_ticks]
        if x_ticks is not None
        else _nice_ticks(xlo, xhi, max(3, min(7, int(plot_w / 150))))
    )
    yticks = (
        [float(v) for v in y_ticks] if y_ticks is not None else _nice_ticks(ylo, yhi, 5)
    )
    xstep, ystep = _tick_step(xticks), _tick_step(yticks)

    bits = [
        f'<svg viewBox="0 0 {width} {height}" width="100%" height="100%" '
        f'xmlns="http://www.w3.org/2000/svg" font-family="JetBrains Mono, monospace" '
        f'class="vk-chart" role="img">',
        f'<rect x="0" y="0" width="{width}" height="{height}" rx="12" fill="{background}" stroke="{LINE}"/>',
    ]
    if grid:
        bits.append(f'<g stroke="{LINE_SOFT}" stroke-width="1">')
        for t in xticks:
            px = X(t)
            if x0 - 0.1 <= px <= x1 + 0.1:
                bits.append(f'<line x1="{px:.1f}" y1="{y0}" x2="{px:.1f}" y2="{y1}"/>')
        for t in yticks:
            py = Y(t)
            if y0 - 0.1 <= py <= y1 + 0.1:
                bits.append(f'<line x1="{x0}" y1="{py:.1f}" x2="{x1}" y2="{py:.1f}"/>')
        bits.append("</g>")

    bits.append(
        f'<line x1="{x0}" y1="{y1}" x2="{x1}" y2="{y1}" stroke="{MUTED}" stroke-width="1.4"/>'
    )
    bits.append(
        f'<line x1="{x0}" y1="{y0}" x2="{x0}" y2="{y1}" stroke="{MUTED}" stroke-width="1.4"/>'
    )
    if ylo < 0 < yhi:
        zero_y = Y(0)
        bits.append(
            f'<line x1="{x0}" y1="{zero_y:.1f}" x2="{x1}" y2="{zero_y:.1f}" '
            f'stroke="rgba(255,255,255,0.28)" stroke-width="1" stroke-dasharray="4 5"/>'
        )

    bits.append(f'<g fill="{MUTED}" font-size="13" text-anchor="end">')
    for t in yticks:
        py = Y(t)
        if y0 - 0.1 <= py <= y1 + 0.1:
            bits.append(
                f'<text x="{x0 - 10}" y="{py + 4.5:.1f}">{esc(_format_value(t, y_format, ystep))}</text>'
            )
    bits.append("</g>")
    bits.append(f'<g fill="{MUTED}" font-size="13" text-anchor="middle">')
    for t in xticks:
        px = X(t)
        if x0 - 0.1 <= px <= x1 + 0.1:
            bits.append(
                f'<text x="{px:.1f}" y="{y1 + 23}">{esc(_format_value(t, x_format, xstep))}</text>'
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

    for s in items:
        color = s["color"]
        if s["band"]:
            low, high = s["band"]
            high_pts = [(X(x), Y(y)) for x, y in zip(s["x"], high)]
            low_pts = [(X(x), Y(y)) for x, y in zip(s["x"], low)]
            pts = high_pts + list(reversed(low_pts))
            path = "M " + " L ".join(f"{px:.1f} {py:.1f}" for px, py in pts) + " Z"
            bits.append(
                f'<path d="{path}" fill="{color_alpha(color, s["band_opacity"])}" stroke="none"/>'
            )
        if s["line"] and len(s["x"]) > 1:
            pts = " ".join(f"{X(x):.1f},{Y(y):.1f}" for x, y in zip(s["x"], s["y"]))
            dash_attr = f' stroke-dasharray="{s["dash"]}"' if s["dash"] else ""
            bits.append(
                f'<polyline points="{pts}" fill="none" stroke="{color}" stroke-width="{s["width"]:g}" '
                f'stroke-linecap="round" stroke-linejoin="round"{dash_attr}/>'
            )
        if s["yerr"] or s["xerr"]:
            error_width = s["error_width"]
            cap = s["cap_size"]
            for i, (x, y) in enumerate(zip(s["x"], s["y"])):
                if s["yerr"]:
                    low = Y(y - s["yerr"][0][i])
                    high = Y(y + s["yerr"][1][i])
                    px = X(x)
                    bits.append(
                        f'<line x1="{px:.1f}" y1="{low:.1f}" x2="{px:.1f}" y2="{high:.1f}" '
                        f'stroke="{color}" stroke-width="{error_width:g}" stroke-linecap="round"/>'
                    )
                    bits.append(
                        f'<line x1="{px - cap:.1f}" y1="{low:.1f}" x2="{px + cap:.1f}" y2="{low:.1f}" '
                        f'stroke="{color}" stroke-width="{error_width:g}" stroke-linecap="round"/>'
                    )
                    bits.append(
                        f'<line x1="{px - cap:.1f}" y1="{high:.1f}" x2="{px + cap:.1f}" y2="{high:.1f}" '
                        f'stroke="{color}" stroke-width="{error_width:g}" stroke-linecap="round"/>'
                    )
                if s["xerr"]:
                    left = X(x - s["xerr"][0][i])
                    right = X(x + s["xerr"][1][i])
                    py = Y(y)
                    bits.append(
                        f'<line x1="{left:.1f}" y1="{py:.1f}" x2="{right:.1f}" y2="{py:.1f}" '
                        f'stroke="{color}" stroke-width="{error_width:g}" stroke-linecap="round"/>'
                    )
                    bits.append(
                        f'<line x1="{left:.1f}" y1="{py - cap:.1f}" x2="{left:.1f}" y2="{py + cap:.1f}" '
                        f'stroke="{color}" stroke-width="{error_width:g}" stroke-linecap="round"/>'
                    )
                    bits.append(
                        f'<line x1="{right:.1f}" y1="{py - cap:.1f}" x2="{right:.1f}" y2="{py + cap:.1f}" '
                        f'stroke="{color}" stroke-width="{error_width:g}" stroke-linecap="round"/>'
                    )
        if s["markers"] or not s["line"]:
            for x, y in zip(s["x"], s["y"]):
                bits.append(
                    f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="{s["marker_size"]:g}" '
                    f'fill="{color}" stroke="{INK}" stroke-width="1.1"/>'
                )

    if show_legend:
        entries = []
        for s in items:
            if not s.get("name"):
                continue
            if not s["line"]:
                kind = "point"
            elif s["dash"]:
                kind = "dash"
            else:
                kind = "line"
            entries.append((s["name"], s["color"], kind))
        bits.append(_line_legend(entries, x1 - 10, y0 + 10))

    bits.append("</svg>")
    return "".join(bits)


def _normalize_bar_series(categories, values, series, colors):
    if series is None:
        if values is None:
            raise ValueError("bar_chart needs values= or series=.")
        series = [{"name": None, "values": list(values)}]
    elif isinstance(series, dict):
        series = [{"name": name, "values": list(vals)} for name, vals in series.items()]
    normalized = []
    for index, item in enumerate(series):
        if isinstance(item, dict):
            vals = item.get("values")
            if vals is None:
                raise ValueError("Each bar series needs a 'values' list.")
            name = item.get("name")
            color = item.get("color")
        elif isinstance(item, (list, tuple)):
            vals = list(item)
            name = None
            color = None
        else:
            raise ValueError("bar_chart series must be dicts or lists.")
        vals = [float(v) for v in vals]
        if len(vals) != len(categories):
            raise ValueError("Each bar series must match the number of categories.")
        if color is None and colors and index < len(colors):
            color = colors[index]
        if color is None:
            color = (
                DEFAULT_BAR
                if len(series) == 1
                else SERIES_COLORS[index % len(SERIES_COLORS)]
            )
        normalized.append({"name": name, "values": vals, "color": color})
    return normalized


def _bar_legend(entries, x_right, y_top):
    if not entries:
        return ""
    row_h = 22
    label_w = max(len(label) for label, _ in entries) * 7.4
    box_w = 42 + label_w + 18
    box_h = len(entries) * row_h + 14
    x = x_right - box_w
    y = y_top
    bits = [
        f'<rect x="{x:.1f}" y="{y:.1f}" width="{box_w:.1f}" height="{box_h:.1f}" '
        f'rx="8" fill="rgba(71,71,78,0.86)" stroke="{LINE}"/>'
    ]
    for i, (label, color) in enumerate(entries):
        cy = y + 17 + i * row_h
        bits.append(
            f'<rect x="{x + 12:.1f}" y="{cy - 5:.1f}" width="24" height="10" rx="2" fill="{color}"/>'
        )
        bits.append(
            f'<text x="{x + 44:.1f}" y="{cy + 4:.1f}" fill="{TEXT}" font-size="12">{esc(label)}</text>'
        )
    return "".join(bits)


def bar_chart(
    categories,
    values=None,
    *,
    series=None,
    horizontal: bool = False,
    width: int = 1120,
    height: int = 440,
    value_format=None,
    value_labels=None,
    value_range=None,
    highlight=None,
    colors=None,
    show_values: bool = True,
    show_legend: bool = True,
    grid: bool = True,
    background: str = PANEL,
    category_size: int = 13,
) -> str:
    """Render vertical or horizontal bar plots as an SVG string.

    Single series: bar_chart(["a", "b"], [1, 2], highlight=["b"]).
    Grouped series: bar_chart(cats, series=[{"name": "A", "values": [...]}, ...]).
    """

    cats = [str(c) for c in categories]
    if not cats:
        raise ValueError("bar_chart needs at least one category.")
    items = _normalize_bar_series(cats, values, series, colors)
    n_series = len(items)
    all_values = [v for s in items for v in s["values"]]

    highlight_idx = set()
    if highlight is not None:
        if isinstance(highlight, (str, int)):
            highlight = [highlight]
        for item in highlight:
            if isinstance(item, int):
                highlight_idx.add(item)
            elif item in cats:
                highlight_idx.add(cats.index(item))

    if value_range is not None:
        vlo, vhi = map(float, value_range)
    else:
        vlo = min(0.0, min(all_values))
        vhi = max(0.0, max(all_values))
        if vhi <= vlo:
            vhi = vlo + 1
        if vhi > 0:
            vhi *= 1.14
        if vlo < 0:
            vlo *= 1.14
    if vhi <= vlo:
        vhi = vlo + 1

    labels_grid = value_labels
    if labels_grid is not None and n_series == 1:
        labels_grid = [list(labels_grid)]
    elif (
        labels_grid is not None
        and labels_grid
        and not isinstance(labels_grid[0], (list, tuple))
    ):
        labels_grid = [labels_grid]

    def bar_color(si, ci):
        if n_series == 1 and ci in highlight_idx:
            return ACCENT
        return items[si]["color"]

    ticks = _nice_ticks(vlo, vhi, 5)
    step = _tick_step(ticks)

    bits = [
        f'<svg viewBox="0 0 {width} {height}" width="100%" height="100%" '
        f'xmlns="http://www.w3.org/2000/svg" font-family="JetBrains Mono, monospace" '
        f'class="vk-chart" role="img">',
        f'<rect x="0" y="0" width="{width}" height="{height}" rx="12" fill="{background}" stroke="{LINE}"/>',
    ]

    if not horizontal:
        left, right, top, bottom = 74, 26, 24, 54
        x0, x1 = left, width - right
        y0, y1 = top, height - bottom
        plot_w, plot_h = x1 - x0, y1 - y0

        def V(value):
            return y1 - (value - vlo) / (vhi - vlo) * plot_h

        if grid:
            bits.append(f'<g stroke="{LINE_SOFT}" stroke-width="1">')
            for t in ticks:
                py = V(t)
                if y0 - 0.1 <= py <= y1 + 0.1:
                    bits.append(
                        f'<line x1="{x0}" y1="{py:.1f}" x2="{x1}" y2="{py:.1f}"/>'
                    )
            bits.append("</g>")
        bits.append(
            f'<line x1="{x0}" y1="{y1}" x2="{x1}" y2="{y1}" stroke="{MUTED}" stroke-width="1.4"/>'
        )
        bits.append(
            f'<line x1="{x0}" y1="{y0}" x2="{x0}" y2="{y1}" stroke="{MUTED}" stroke-width="1.4"/>'
        )
        baseline = V(0)
        bits.append(
            f'<line x1="{x0}" y1="{baseline:.1f}" x2="{x1}" y2="{baseline:.1f}" stroke="{MUTED}" stroke-width="1.2"/>'
        )
        bits.append(f'<g fill="{MUTED}" font-size="13" text-anchor="end">')
        for t in ticks:
            py = V(t)
            if y0 - 0.1 <= py <= y1 + 0.1:
                bits.append(
                    f'<text x="{x0 - 10}" y="{py + 4.5:.1f}">{esc(_format_value(t, value_format, step))}</text>'
                )
        bits.append("</g>")

        slot = plot_w / len(cats)
        group_w = slot * 0.66
        gap = 3 if n_series > 1 else 0
        bar_w = (group_w - gap * (n_series - 1)) / n_series
        bits.append(
            f'<g font-size="{category_size}" fill="{MUTED}" text-anchor="middle">'
        )
        for ci, cat in enumerate(cats):
            slot_x = x0 + ci * slot
            bits.append(
                f'<text x="{slot_x + slot / 2:.1f}" y="{y1 + 24}">{esc(cat)}</text>'
            )
        bits.append("</g>")

        for ci in range(len(cats)):
            slot_x = x0 + ci * slot
            group_x = slot_x + (slot - group_w) / 2
            for si, s in enumerate(items):
                val = s["values"][ci]
                color = bar_color(si, ci)
                bx = group_x + si * (bar_w + gap)
                y_top = V(max(val, 0))
                y_bot = V(min(val, 0))
                bh = abs(y_bot - y_top)
                if bh < 0.8:
                    bh = 0.8
                    y_top = y_bot - bh if val >= 0 else y_bot
                bits.append(
                    f'<rect x="{bx:.1f}" y="{y_top:.1f}" width="{bar_w:.1f}" height="{bh:.1f}" '
                    f'rx="4" fill="{color}"/>'
                )
                if show_values:
                    if labels_grid is not None and labels_grid[si][ci] is not None:
                        label = str(labels_grid[si][ci])
                    else:
                        label = _format_value(val, value_format)
                    ly = (y_top - 8) if val >= 0 else (y_bot + 17)
                    bits.append(
                        f'<text x="{bx + bar_w / 2:.1f}" y="{ly:.1f}" fill="{ACCENT if ci in highlight_idx else TEXT}" '
                        f'font-size="13" text-anchor="middle">{esc(label)}</text>'
                    )
        if show_legend:
            entries = [(s["name"], s["color"]) for s in items if s.get("name")]
            bits.append(_bar_legend(entries, x1 - 10, y0 + 10))
    else:
        max_cat = max(len(c) for c in cats)
        left = max(88, min(240, 28 + max_cat * 8))
        right, top, bottom = 68, 24, 50
        x0, x1 = left, width - right
        y0, y1 = top, height - bottom
        plot_w, plot_h = x1 - x0, y1 - y0

        def H(value):
            return x0 + (value - vlo) / (vhi - vlo) * plot_w

        if grid:
            bits.append(f'<g stroke="{LINE_SOFT}" stroke-width="1">')
            for t in ticks:
                px = H(t)
                if x0 - 0.1 <= px <= x1 + 0.1:
                    bits.append(
                        f'<line x1="{px:.1f}" y1="{y0}" x2="{px:.1f}" y2="{y1}"/>'
                    )
            bits.append("</g>")
        bits.append(
            f'<line x1="{x0}" y1="{y1}" x2="{x1}" y2="{y1}" stroke="{MUTED}" stroke-width="1.4"/>'
        )
        bits.append(
            f'<line x1="{x0}" y1="{y0}" x2="{x0}" y2="{y1}" stroke="{MUTED}" stroke-width="1.4"/>'
        )
        baseline = H(0)
        bits.append(
            f'<line x1="{baseline:.1f}" y1="{y0}" x2="{baseline:.1f}" y2="{y1}" stroke="{MUTED}" stroke-width="1.2"/>'
        )
        bits.append(f'<g fill="{MUTED}" font-size="13" text-anchor="middle">')
        for t in ticks:
            px = H(t)
            if x0 - 0.1 <= px <= x1 + 0.1:
                bits.append(
                    f'<text x="{px:.1f}" y="{y1 + 23}">{esc(_format_value(t, value_format, step))}</text>'
                )
        bits.append("</g>")

        slot = plot_h / len(cats)
        group_h = slot * 0.68
        gap = 3 if n_series > 1 else 0
        bar_h = (group_h - gap * (n_series - 1)) / n_series
        bits.append(f'<g font-size="{category_size}" fill="{MUTED}" text-anchor="end">')
        for ci, cat in enumerate(cats):
            cy = y0 + ci * slot + slot / 2
            bits.append(f'<text x="{x0 - 10}" y="{cy + 4.5:.1f}">{esc(cat)}</text>')
        bits.append("</g>")

        for ci in range(len(cats)):
            slot_y = y0 + ci * slot
            group_y = slot_y + (slot - group_h) / 2
            for si, s in enumerate(items):
                val = s["values"][ci]
                color = bar_color(si, ci)
                by = group_y + si * (bar_h + gap)
                x_left = H(min(val, 0))
                x_right = H(max(val, 0))
                bw = x_right - x_left
                if bw < 0.8:
                    bw = 0.8
                    if val >= 0:
                        x_right = x_left + bw
                    else:
                        x_left = x_right - bw
                bits.append(
                    f'<rect x="{x_left:.1f}" y="{by:.1f}" width="{bw:.1f}" height="{bar_h:.1f}" '
                    f'rx="4" fill="{color}"/>'
                )
                if show_values:
                    if labels_grid is not None and labels_grid[si][ci] is not None:
                        label = str(labels_grid[si][ci])
                    else:
                        label = _format_value(val, value_format)
                    if val >= 0:
                        lx, anchor = x_right + 8, "start"
                    else:
                        lx, anchor = x_left - 8, "end"
                    bits.append(
                        f'<text x="{lx:.1f}" y="{by + bar_h / 2 + 4.5:.1f}" '
                        f'fill="{ACCENT if ci in highlight_idx else TEXT}" font-size="13" '
                        f'text-anchor="{anchor}">{esc(label)}</text>'
                    )
        if show_legend:
            entries = [(s["name"], s["color"]) for s in items if s.get("name")]
            bits.append(_bar_legend(entries, x1 - 10, y0 + 10))

    bits.append("</svg>")
    return "".join(bits)
