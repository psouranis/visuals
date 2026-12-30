"""3D and field visuals rendered as SVG projections."""

from __future__ import annotations

import math

from .charts import _format_value, _nice_ticks, _tick_step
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

_counter = 0


def _next_id(prefix="vk"):
    global _counter
    _counter += 1
    return f"{prefix}-{_counter}"


def _mix(c1, c2, t):
    t = max(0.0, min(1.0, t))
    a = c1.lstrip("#")
    b = c2.lstrip("#")
    if len(a) == 3:
        a = "".join(ch * 2 for ch in a)
    if len(b) == 3:
        b = "".join(ch * 2 for ch in b)
    return "#" + "".join(
        f"{int(round(int(a[i : i + 2], 16) + (int(b[i : i + 2], 16) - int(a[i : i + 2], 16)) * t)):02x}"
        for i in (0, 2, 4)
    )


def _shade(color, factor):
    color = color.lstrip("#")
    if len(color) == 3:
        color = "".join(ch * 2 for ch in color)
    return "#" + "".join(
        f"{max(0, min(255, int(int(color[i : i + 2], 16) * factor))):02x}"
        for i in (0, 2, 4)
    )


def _linspace(a, b, n):
    if n <= 1:
        return [a]
    return [a + (b - a) * i / (n - 1) for i in range(n)]


def _matrix_bounds(Z):
    rows = len(Z)
    cols = max((len(r) for r in Z), default=0)
    if rows == 0 or cols == 0:
        raise ValueError("Z must be a non-empty 2D matrix.")
    values = [float(v) for row in Z for v in row]
    return rows, cols, values


class _Projector:
    def __init__(self, bounds, box, azimuth, elevation):
        self.xmin, self.xmax, self.ymin, self.ymax, self.zmin, self.zmax = [
            float(v) for v in bounds
        ]
        sx = max(self.xmax - self.xmin, 1e-9)
        sy = max(self.ymax - self.ymin, 1e-9)
        sz = max(self.zmax - self.zmin, 1e-9)
        self.span = max(sx, sy, sz)
        self.xc = (self.xmin + self.xmax) / 2
        self.yc = (self.ymin + self.ymax) / 2
        self.zc = (self.zmin + self.zmax) / 2
        self.az = math.radians(azimuth)
        self.el = math.radians(elevation)
        self.box = box

        corners = []
        for x in (self.xmin, self.xmax):
            for y in (self.ymin, self.ymax):
                for z in (self.zmin, self.zmax):
                    corners.append(self.raw(x, y, z))
        xs = [p[0] for p in corners]
        ys = [p[1] for p in corners]
        self.min_x, self.max_x = min(xs), max(xs)
        self.min_y, self.max_y = min(ys), max(ys)
        bx0, by0, bx1, by1 = box
        bw, bh = bx1 - bx0, by1 - by0
        self.scale = min(
            bw / max(self.max_x - self.min_x, 1e-9),
            bh / max(self.max_y - self.min_y, 1e-9),
        )
        self.off_x = (
            bx0
            + (bw - (self.max_x - self.min_x) * self.scale) / 2
            - self.min_x * self.scale
        )
        self.off_y = (
            by0
            + (bh - (self.max_y - self.min_y) * self.scale) / 2
            - self.min_y * self.scale
        )

    def raw(self, x, y, z):
        nx = (x - self.xc) / self.span
        ny = (y - self.yc) / self.span
        nz = (z - self.zc) / self.span
        ca, sa = math.cos(self.az), math.sin(self.az)
        ce, se = math.cos(self.el), math.sin(self.el)
        xr = nx * ca - ny * sa
        yr = nx * sa + ny * ca
        sx = xr
        sy = -(nz * ce - yr * se)
        depth = yr * ce + nz * se
        return sx, sy, depth

    def __call__(self, x, y, z):
        sx, sy, depth = self.raw(x, y, z)
        return self.off_x + sx * self.scale, self.off_y + sy * self.scale, depth


def _axis_lines(
    proj,
    bounds,
    width,
    height,
    x_label=None,
    y_label=None,
    z_label=None,
    show_ticks=True,
    x_format=None,
    y_format=None,
    z_format=None,
):
    xmin, xmax, ymin, ymax, zmin, zmax = bounds
    bits = []
    origin = (xmin, ymin, zmin)
    axes = [
        ((xmax, ymin, zmin), x_label, x_format, xmin, xmax),
        ((xmin, ymax, zmin), y_label, y_format, ymin, ymax),
        ((xmin, ymin, zmax), z_label, z_format, zmin, zmax),
    ]
    for end, label, fmt, lo, hi in axes:
        p0 = proj(*origin)
        p1 = proj(*end)
        bits.append(
            f'<line x1="{p0[0]:.1f}" y1="{p0[1]:.1f}" x2="{p1[0]:.1f}" y2="{p1[1]:.1f}" '
            f'stroke="{MUTED}" stroke-width="1.3" stroke-opacity="0.75"/>'
        )
        if label:
            lx = (p0[0] + p1[0]) / 2
            ly = (p0[1] + p1[1]) / 2
            bits.append(
                f'<text x="{lx:.1f}" y="{ly:.1f}" fill="{MUTED}" font-size="12" text-anchor="middle">{esc(label)}</text>'
            )
        if show_ticks:
            ticks = _nice_ticks(lo, hi, 4)
            step = _tick_step(ticks)
            for t in ticks:
                point = (
                    (xmax, ymin, zmin)
                    if end[0] == xmax
                    else ((xmin, ymax, zmin) if end[1] == ymax else (xmin, ymin, zmax))
                )
                if point[0] == xmax and end[0] == xmax:
                    pass
                if end[0] == xmax and end[1] == ymin and end[2] == zmin:
                    pt = (t, ymin, zmin)
                elif end[0] == xmin and end[1] == ymax and end[2] == zmin:
                    pt = (xmin, t, zmin)
                else:
                    pt = (xmin, ymin, t)
                pp = proj(*pt)
                bits.append(
                    f'<circle cx="{pp[0]:.1f}" cy="{pp[1]:.1f}" r="2.2" fill="{MUTED}" fill-opacity="0.7"/>'
                )
                bits.append(
                    f'<text x="{pp[0]:.1f}" y="{pp[1] + 14:.1f}" fill="{MUTED}" font-size="11" text-anchor="middle">'
                    f"{esc(_format_value(t, fmt, step))}</text>"
                )
    return "".join(bits)


def surface_3d(
    Z,
    *,
    x=None,
    y=None,
    width: int = 1120,
    height: int = 520,
    azimuth: float = 45.0,
    elevation: float = 28.0,
    wireframe: bool = False,
    show_axes: bool = True,
    x_label: str | None = "x",
    y_label: str | None = "y",
    z_label: str | None = "z",
    low_color: str = PANEL_2,
    high_color: str = ACCENT,
    grid_color: str = "rgba(255,255,255,0.20)",
    background: str = PANEL,
    z_range=None,
) -> str:
    """3D surface mesh or wireframe from a 2D matrix of heights."""

    rows, cols, values = _matrix_bounds(Z)
    grid = [[float(v) for v in row] for row in Z]
    for row in grid:
        if len(row) != cols:
            raise ValueError("Every row of Z must have the same length.")
    xs = [float(v) for v in x] if x is not None else _linspace(0.0, cols - 1.0, cols)
    ys = [float(v) for v in y] if y is not None else _linspace(0.0, rows - 1.0, rows)
    if len(xs) != cols or len(ys) != rows:
        raise ValueError("x must match Z columns and y must match Z rows.")
    if z_range is not None:
        zmin, zmax = map(float, z_range)
    else:
        zmin, zmax = min(values), max(values)
        if zmax <= zmin:
            zmax = zmin + 1.0
    zmin_plot = min(zmin, min(values))
    zmax_plot = max(zmax, max(values))
    bounds = (min(xs), max(xs), min(ys), max(ys), zmin_plot, zmax_plot)
    proj = _Projector(bounds, (50, 38, width - 50, height - 44), azimuth, elevation)
    bits = [
        f'<svg viewBox="0 0 {width} {height}" width="100%" height="100%" '
        f'xmlns="http://www.w3.org/2000/svg" font-family="JetBrains Mono, monospace" class="vk-chart" role="img">',
        f'<rect x="0" y="0" width="{width}" height="{height}" rx="12" fill="{background}" stroke="{LINE}"/>',
    ]
    if show_axes:
        bits.append(_axis_lines(proj, bounds, width, height, x_label, y_label, z_label))
    quads = []
    for i in range(rows - 1):
        for j in range(cols - 1):
            p00 = (xs[j], ys[i], grid[i][j])
            p10 = (xs[j + 1], ys[i], grid[i][j + 1])
            p11 = (xs[j + 1], ys[i + 1], grid[i + 1][j + 1])
            p01 = (xs[j], ys[i + 1], grid[i + 1][j])
            avg = (p00[2] + p10[2] + p11[2] + p01[2]) / 4.0
            q = [proj(*p) for p in (p00, p10, p11, p01)]
            depth = sum(p[2] for p in q) / 4.0
            quads.append((depth, avg, q))
    quads.sort(key=lambda item: item[0])
    for _, avg, q in quads:
        t = (avg - zmin) / (zmax - zmin) if zmax > zmin else 0.0
        fill = "none" if wireframe else _mix(low_color, high_color, t)
        points = " ".join(f"{px:.1f},{py:.1f}" for px, py, _ in q)
        bits.append(
            f'<polygon points="{points}" fill="{fill}" fill-opacity="{"0.92" if not wireframe else "1"}" '
            f'stroke="{grid_color}" stroke-width="{0.9 if not wireframe else 1.0}" stroke-linejoin="round"/>'
        )
    bits.append("</svg>")
    return "".join(bits)


def _normalize_point_series(x=None, y=None, z=None, *, series=None):
    if series is None:
        if x is None or y is None or z is None:
            raise ValueError("Provide x, y, z, or series=.")
        series = [{"name": None, "x": x, "y": y, "z": z}]
    elif isinstance(series, dict):
        if "points" in series:
            pts = series["points"]
            series = [
                {
                    "name": series.get("name"),
                    "x": [p[0] for p in pts],
                    "y": [p[1] for p in pts],
                    "z": [p[2] for p in pts],
                    "color": series.get("color"),
                }
            ]
        else:
            series = [series]
    else:
        converted = []
        for item in series:
            if isinstance(item, dict) and "points" in item:
                pts = item["points"]
                converted.append(
                    {
                        "name": item.get("name"),
                        "x": [p[0] for p in pts],
                        "y": [p[1] for p in pts],
                        "z": [p[2] for p in pts],
                        "color": item.get("color"),
                    }
                )
            else:
                converted.append(item)
        series = converted
    out = []
    for index, item in enumerate(series):
        xs = [float(v) for v in item["x"]]
        ys = [float(v) for v in item["y"]]
        zs = [float(v) for v in item["z"]]
        if not (len(xs) == len(ys) == len(zs)):
            raise ValueError("x, y and z must have the same length.")
        color = item.get("color") or SERIES_COLORS[index % len(SERIES_COLORS)]
        out.append(
            {"name": item.get("name"), "x": xs, "y": ys, "z": zs, "color": color}
        )
    return out


def scatter_3d(
    x=None,
    y=None,
    z=None,
    *,
    series=None,
    width: int = 1120,
    height: int = 520,
    azimuth: float = 45.0,
    elevation: float = 28.0,
    show_axes: bool = True,
    show_legend: bool = True,
    marker_size: float = 5.0,
    drop_lines: bool = False,
    color_by_z: bool = False,
    low_color: str = PANEL_2,
    high_color: str = ACCENT,
    background: str = PANEL,
    x_label: str | None = "x",
    y_label: str | None = "y",
    z_label: str | None = "z",
) -> str:
    """3D scatter plot with depth-sorted points."""

    items = _normalize_point_series(x, y, z, series=series)
    xs_all = [v for s in items for v in s["x"]]
    ys_all = [v for s in items for v in s["y"]]
    zs_all = [v for s in items for v in s["z"]]
    if not xs_all:
        raise ValueError("scatter_3d needs at least one point.")
    bounds = (
        min(xs_all),
        max(xs_all),
        min(ys_all),
        max(ys_all),
        min(zs_all),
        max(zs_all),
    )
    if bounds[1] == bounds[0]:
        bounds = (bounds[0] - 0.5, bounds[1] + 0.5, *bounds[2:])
    if bounds[3] == bounds[2]:
        bounds = (bounds[0], bounds[1], bounds[2] - 0.5, bounds[3] + 0.5, *bounds[4:])
    if bounds[5] == bounds[4]:
        bounds = (*bounds[:4], bounds[4] - 0.5, bounds[5] + 0.5)
    proj = _Projector(bounds, (50, 38, width - 50, height - 44), azimuth, elevation)
    bits = [
        f'<svg viewBox="0 0 {width} {height}" width="100%" height="100%" '
        f'xmlns="http://www.w3.org/2000/svg" font-family="JetBrains Mono, monospace" class="vk-chart" role="img">',
        f'<rect x="0" y="0" width="{width}" height="{height}" rx="12" fill="{background}" stroke="{LINE}"/>',
    ]
    if show_axes:
        bits.append(_axis_lines(proj, bounds, width, height, x_label, y_label, z_label))
    points = []
    for si, item in enumerate(items):
        for px, py, pz in zip(item["x"], item["y"], item["z"]):
            sx, sy, depth = proj(px, py, pz)
            if color_by_z:
                t = (
                    (pz - bounds[4]) / (bounds[5] - bounds[4])
                    if bounds[5] > bounds[4]
                    else 0.0
                )
                color = _mix(low_color, high_color, t)
            else:
                color = item["color"]
            points.append((depth, sx, sy, color, px, py, pz))
    points.sort(key=lambda p: p[0])
    if drop_lines:
        for _, sx, sy, color, px, py, pz in points:
            bx, by, _ = proj(px, py, bounds[4])
            bits.append(
                f'<line x1="{sx:.1f}" y1="{sy:.1f}" x2="{bx:.1f}" y2="{by:.1f}" '
                f'stroke="{color}" stroke-width="0.8" stroke-opacity="0.28"/>'
            )
    for _, sx, sy, color, *_ in points:
        bits.append(
            f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="{marker_size:g}" fill="{color}" '
            f'stroke="{INK}" stroke-width="1"/>'
        )
    if show_legend:
        entries = [(s["name"], s["color"], "point") for s in items if s.get("name")]
        bits.append(_legend_items(entries, width - 36, 35))
    bits.append("</svg>")
    return "".join(bits)


def bars_3d(
    Z,
    *,
    x=None,
    y=None,
    width: int = 1120,
    height: int = 540,
    azimuth: float = 45.0,
    elevation: float = 28.0,
    show_axes: bool = True,
    x_label: str | None = "x",
    y_label: str | None = "y",
    z_label: str | None = "z",
    low_color: str = PANEL_2,
    high_color: str = ACCENT,
    background: str = PANEL,
    bar_scale: float = 0.62,
) -> str:
    """3D bars from a 2D grid of heights."""

    rows, cols, values = _matrix_bounds(Z)
    grid = [[float(v) for v in row] for row in Z]
    for row in grid:
        if len(row) != cols:
            raise ValueError("Every row of Z must have the same length.")
    xs = [float(v) for v in x] if x is not None else [float(i) for i in range(cols)]
    ys = [float(v) for v in y] if y is not None else [float(i) for i in range(rows)]
    if len(xs) != cols or len(ys) != rows:
        raise ValueError("x must match Z columns and y must match Z rows.")
    dx = (max(xs) - min(xs)) / max(cols - 1, 1) if cols > 1 else 1.0
    dy = (max(ys) - min(ys)) / max(rows - 1, 1) if rows > 1 else 1.0
    if dx == 0:
        dx = 1.0
    if dy == 0:
        dy = 1.0
    zmin, zmax = min(0.0, min(values)), max(0.0, max(values))
    if zmax <= zmin:
        zmax = zmin + 1.0
    bounds = (
        min(xs) - dx / 2,
        max(xs) + dx / 2,
        min(ys) - dy / 2,
        max(ys) + dy / 2,
        zmin,
        zmax,
    )
    proj = _Projector(bounds, (50, 38, width - 50, height - 44), azimuth, elevation)
    bits = [
        f'<svg viewBox="0 0 {width} {height}" width="100%" height="100%" '
        f'xmlns="http://www.w3.org/2000/svg" font-family="JetBrains Mono, monospace" class="vk-chart" role="img">',
        f'<rect x="0" y="0" width="{width}" height="{height}" rx="12" fill="{background}" stroke="{LINE}"/>',
    ]
    if show_axes:
        bits.append(_axis_lines(proj, bounds, width, height, x_label, y_label, z_label))
    bars = []
    for i in range(rows):
        for j in range(cols):
            value = grid[i][j]
            cx, cy = xs[j], ys[i]
            hx, hy = dx * bar_scale / 2, dy * bar_scale / 2
            zb, zt = min(0.0, value), max(0.0, value)
            corners = [
                (cx - hx, cy - hy),
                (cx + hx, cy - hy),
                (cx + hx, cy + hy),
                (cx - hx, cy + hy),
            ]
            center = proj(cx, cy, (zb + zt) / 2)
            bars.append((center[2], value, zb, zt, corners))
    bars.sort(key=lambda item: item[0])
    for _, value, zb, zt, corners in bars:
        t = (
            (value - min(values)) / (max(values) - min(values))
            if max(values) > min(values)
            else 0.5
        )
        color = _mix(low_color, high_color, t)
        if abs(zt - zb) < 1e-12:
            zt = zb + 1e-6
        top = [proj(x, y, zt) for x, y in corners]
        bottom = [proj(x, y, zb) for x, y in corners]
        for k in range(4):
            p1, p2 = bottom[k], bottom[(k + 1) % 4]
            p3, p4 = top[(k + 1) % 4], top[k]
            shade = (0.72, 0.88, 0.56, 0.78)[k]
            bits.append(
                f'<polygon points="{p1[0]:.1f},{p1[1]:.1f} {p2[0]:.1f},{p2[1]:.1f} '
                f'{p3[0]:.1f},{p3[1]:.1f} {p4[0]:.1f},{p4[1]:.1f}" '
                f'fill="{_shade(color, shade)}" stroke="rgba(255,255,255,0.18)" stroke-width="0.8"/>'
            )
        top_points = " ".join(f"{p[0]:.1f},{p[1]:.1f}" for p in top)
        bits.append(
            f'<polygon points="{top_points}" fill="{color}" stroke="rgba(255,255,255,0.25)" stroke-width="0.9"/>'
        )
    bits.append("</svg>")
    return "".join(bits)


def _marching_segments(xs, ys, grid, level):
    rows, cols = len(ys), len(xs)
    segments = []
    for i in range(rows - 1):
        for j in range(cols - 1):
            x0, x1 = xs[j], xs[j + 1]
            y0, y1 = ys[i], ys[i + 1]
            corners = [
                (x0, y0, grid[i][j]),
                (x1, y0, grid[i][j + 1]),
                (x1, y1, grid[i + 1][j + 1]),
                (x0, y1, grid[i + 1][j]),
            ]
            pts = []
            for k in range(4):
                ax, ay, av = corners[k]
                bx, by, bv = corners[(k + 1) % 4]
                if av == bv:
                    continue
                if (av < level <= bv) or (bv < level <= av):
                    t = (level - av) / (bv - av)
                    pts.append((ax + (bx - ax) * t, ay + (by - ay) * t))
            if len(pts) == 2:
                segments.append((pts[0], pts[1]))
            elif len(pts) == 4:
                segments.append((pts[0], pts[1]))
                segments.append((pts[2], pts[3]))
    return segments


def colorbar(
    low: float = 0.0,
    high: float = 1.0,
    *,
    label: str | None = None,
    low_color: str = PANEL_2,
    high_color: str = ACCENT,
    low_label: str | None = None,
    high_label: str | None = None,
    value_format=None,
    orientation: str = "vertical",
    width: int = 92,
    height: int = 320,
    background: str = PANEL,
) -> str:
    """Standalone colourbar as an SVG fragment."""

    grad_id = _next_id("vk-cb")
    if orientation == "horizontal":
        width = max(width, 320)
        height = max(height, 86)
        bar_x, bar_y, bar_w, bar_h = 16, 30 if label else 16, width - 32, 14
    else:
        bar_x, bar_y, bar_w, bar_h = 14, 26, 16, max(height - 62, 40)
    bits = [
        f'<svg viewBox="0 0 {width} {height}" width="100%" height="100%" '
        f'xmlns="http://www.w3.org/2000/svg" font-family="JetBrains Mono, monospace" class="vk-chart" role="img">',
        f'<rect x="0" y="0" width="{width}" height="{height}" rx="12" fill="{background}" stroke="{LINE}"/>',
        f'<defs><linearGradient id="{grad_id}" x1="0" y1="1" x2="0" y2="0">'
        f'<stop offset="0%" stop-color="{low_color}"/><stop offset="100%" stop-color="{high_color}"/>'
        f"</linearGradient></defs>",
        f'<rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="4" fill="url(#{grad_id})" stroke="{LINE}"/>',
    ]
    lo_text = low_label if low_label is not None else _format_value(low, value_format)
    hi_text = (
        high_label if high_label is not None else _format_value(high, value_format)
    )
    if orientation == "horizontal":
        bits.append(
            f'<text x="{bar_x}" y="{bar_y + bar_h + 20}" fill="{MUTED}" font-size="12">{esc(lo_text)}</text>'
        )
        bits.append(
            f'<text x="{bar_x + bar_w}" y="{bar_y + bar_h + 20}" fill="{MUTED}" font-size="12" text-anchor="end">{esc(hi_text)}</text>'
        )
        if label:
            bits.append(
                f'<text x="{width / 2}" y="17" fill="{MUTED}" font-size="12" text-anchor="middle">{esc(label)}</text>'
            )
    else:
        bits.append(
            f'<text x="{bar_x + bar_w + 10}" y="{bar_y + 10}" fill="{MUTED}" font-size="12">{esc(hi_text)}</text>'
        )
        bits.append(
            f'<text x="{bar_x + bar_w + 10}" y="{bar_y + bar_h}" fill="{MUTED}" font-size="12">{esc(lo_text)}</text>'
        )
        if label:
            bits.append(
                f'<text x="{width / 2}" y="{height - 12}" fill="{MUTED}" font-size="12" text-anchor="middle">{esc(label)}</text>'
            )
    bits.append("</svg>")
    return "".join(bits)


def contour_plot(
    Z,
    *,
    x=None,
    y=None,
    levels: int | list = 8,
    filled: bool = True,
    show_lines: bool = True,
    show_colorbar: bool = True,
    width: int = 1120,
    height: int = 500,
    x_label: str | None = "x",
    y_label: str | None = "y",
    low_color: str = PANEL_2,
    high_color: str = ACCENT,
    line_color: str = "rgba(243,243,243,0.48)",
    background: str = PANEL,
    value_format=None,
) -> str:
    """Filled contour and/or contour-line plot with a colourbar."""

    rows, cols, values = _matrix_bounds(Z)
    grid = [[float(v) for v in row] for row in Z]
    for row in grid:
        if len(row) != cols:
            raise ValueError("Every row of Z must have the same length.")
    xs = [float(v) for v in x] if x is not None else _linspace(0.0, cols - 1.0, cols)
    ys = [float(v) for v in y] if y is not None else _linspace(0.0, rows - 1.0, rows)
    if len(xs) != cols or len(ys) != rows:
        raise ValueError("x must match Z columns and y must match Z rows.")
    low_value, high_value = min(values), max(values)
    if high_value <= low_value:
        high_value = low_value + 1.0
    if isinstance(levels, int):
        n_intervals = max(2, levels)
        level_values = _linspace(low_value, high_value, n_intervals + 1)[1:-1]
    else:
        level_values = sorted(float(v) for v in levels)
        n_intervals = len(level_values) + 1
    if not level_values:
        level_values = [
            low_value + (high_value - low_value) * (i + 1) / (n_intervals + 1)
            for i in range(n_intervals - 1)
        ]
        n_intervals = len(level_values) + 1

    cb_space = 96 if show_colorbar else 0
    left, right, top, bottom = 64, 28 + cb_space, 24, 58
    x0, x1 = left, width - right
    y0, y1 = top, height - bottom
    plot_w, plot_h = x1 - x0, y1 - y0
    xlo, xhi = min(xs), max(xs)
    ylo, yhi = min(ys), max(ys)
    if xhi <= xlo:
        xlo, xhi = xlo - 0.5, xhi + 0.5
    if yhi <= ylo:
        ylo, yhi = ylo - 0.5, yhi + 0.5

    def X(v):
        return x0 + (v - xlo) / (xhi - xlo) * plot_w

    def Y(v):
        return y1 - (v - ylo) / (yhi - ylo) * plot_h

    bits = [
        f'<svg viewBox="0 0 {width} {height}" width="100%" height="100%" '
        f'xmlns="http://www.w3.org/2000/svg" font-family="JetBrains Mono, monospace" class="vk-chart" role="img">',
        f'<rect x="0" y="0" width="{width}" height="{height}" rx="12" fill="{background}" stroke="{LINE}"/>',
    ]
    if filled:
        step = (high_value - low_value) / n_intervals
        for i in range(rows - 1):
            for j in range(cols - 1):
                v = (
                    grid[i][j] + grid[i][j + 1] + grid[i + 1][j + 1] + grid[i + 1][j]
                ) / 4.0
                band = min(n_intervals - 1, max(0, int((v - low_value) / step)))
                color = _mix(
                    low_color,
                    high_color,
                    band / (n_intervals - 1) if n_intervals > 1 else 0,
                )
                rx0, rx1 = X(xs[j]), X(xs[j + 1])
                ry0, ry1 = Y(ys[i + 1]), Y(ys[i])
                bits.append(
                    f'<rect x="{rx0:.1f}" y="{ry0:.1f}" width="{max(rx1 - rx0, 0.6):.1f}" '
                    f'height="{max(ry1 - ry0, 0.6):.1f}" fill="{color}"/>'
                )
    if show_lines:
        for level in level_values:
            segs = _marching_segments(xs, ys, grid, level)
            if not segs:
                continue
            path = " ".join(
                f"M {X(a[0]):.1f} {Y(a[1]):.1f} L {X(b[0]):.1f} {Y(b[1]):.1f}"
                for a, b in segs
            )
            bits.append(
                f'<path d="{path}" fill="none" stroke="{line_color}" stroke-width="0.95"/>'
            )

    xticks = _nice_ticks(xlo, xhi, max(3, min(7, int(plot_w / 150))))
    yticks = _nice_ticks(ylo, yhi, 5)
    xstep, ystep = _tick_step(xticks), _tick_step(yticks)
    bits.append(
        f'<rect x="{x0}" y="{y0}" width="{plot_w}" height="{plot_h}" fill="none" stroke="{MUTED}" stroke-width="1.2"/>'
    )
    bits.append(f'<g fill="{MUTED}" font-size="13" text-anchor="middle">')
    for t in xticks:
        bits.append(
            f'<text x="{X(t):.1f}" y="{y1 + 22}">{esc(_format_value(t, None, xstep))}</text>'
        )
    bits.append("</g>")
    bits.append(f'<g fill="{MUTED}" font-size="13" text-anchor="end">')
    for t in yticks:
        bits.append(
            f'<text x="{x0 - 10}" y="{Y(t) + 4.5:.1f}">{esc(_format_value(t, None, ystep))}</text>'
        )
    bits.append("</g>")
    if x_label:
        bits.append(
            f'<text x="{x0 + plot_w / 2:.1f}" y="{height - 16}" fill="{MUTED}" font-size="13" text-anchor="middle">{esc(x_label)}</text>'
        )
    if y_label:
        cy = y0 + plot_h / 2
        bits.append(
            f'<text transform="translate(18 {cy:.1f}) rotate(-90)" fill="{MUTED}" font-size="13" '
            f'text-anchor="middle">{esc(y_label)}</text>'
        )
    if show_colorbar:
        grad_id = _next_id("vk-contour")
        bits.append(
            f'<defs><linearGradient id="{grad_id}" x1="0" y1="1" x2="0" y2="0">'
            f'<stop offset="0%" stop-color="{low_color}"/><stop offset="100%" stop-color="{high_color}"/>'
            f"</linearGradient></defs>"
        )
        cbx, cby, cbw, cbh = x1 + 28, y0 + 16, 16, plot_h - 32
        bits.append(
            f'<rect x="{cbx}" y="{cby}" width="{cbw}" height="{cbh}" rx="4" fill="url(#{grad_id})" stroke="{LINE}"/>'
        )
        bits.append(
            f'<text x="{cbx + cbw + 10}" y="{cby + 10}" fill="{MUTED}" font-size="12">{esc(_format_value(high_value, value_format))}</text>'
        )
        bits.append(
            f'<text x="{cbx + cbw + 10}" y="{cby + cbh}" fill="{MUTED}" font-size="12">{esc(_format_value(low_value, value_format))}</text>'
        )
    bits.append("</svg>")
    return "".join(bits)


def vector_field(
    U,
    V,
    *,
    X=None,
    Y=None,
    width: int = 1120,
    height: int = 500,
    x_label: str | None = "x",
    y_label: str | None = "y",
    normalize: bool = True,
    color_by_magnitude: bool = True,
    arrow_scale: float = 0.85,
    grid: bool = True,
    low_color: str = MUTED,
    high_color: str = ACCENT,
    background: str = PANEL,
) -> str:
    """Quiver plot from grid components U and V."""

    u_rows = [list(map(float, row)) for row in U]
    v_rows = [list(map(float, row)) for row in V]
    if len(u_rows) != len(v_rows):
        raise ValueError("U and V must have the same number of rows.")
    rows = len(u_rows)
    if rows == 0 or not u_rows[0]:
        raise ValueError("U and V must be non-empty.")
    cols = len(u_rows[0])
    for row in u_rows + v_rows:
        if len(row) != cols:
            raise ValueError("U and V must be rectangular and the same shape.")
    if X is None:
        xgrid = [[float(j) for j in range(cols)] for _ in range(rows)]
    elif X and isinstance(X[0], (list, tuple)):
        xgrid = [[float(v) for v in row] for row in X]
    else:
        xvec = [float(v) for v in X]
        xgrid = [[xvec[j] for j in range(cols)] for _ in range(rows)]
    if Y is None:
        ygrid = [[float(i) for _ in range(cols)] for i in range(rows)]
    elif Y and isinstance(Y[0], (list, tuple)):
        ygrid = [[float(v) for v in row] for row in Y]
    else:
        yvec = [float(v) for v in Y]
        ygrid = [[yvec[i] for _ in range(cols)] for i in range(rows)]
    if len(xgrid) != rows or len(ygrid) != rows:
        raise ValueError("X and Y must match U and V shape.")

    magnitudes = [
        math.hypot(u_rows[i][j], v_rows[i][j]) for i in range(rows) for j in range(cols)
    ]
    max_mag = max(magnitudes) or 1.0
    xs = [xgrid[i][j] for i in range(rows) for j in range(cols)]
    ys = [ygrid[i][j] for i in range(rows) for j in range(cols)]
    if max(xs) == min(xs):
        xs = [v + 0.5 for v in xs]
    if max(ys) == min(ys):
        ys = [v + 0.5 for v in ys]
    dx_step = (max(xs) - min(xs)) / max(cols - 1, 1) if cols > 1 else 1.0
    dy_step = (max(ys) - min(ys)) / max(rows - 1, 1) if rows > 1 else 1.0

    left, right, top, bottom = 64, 28, 24, 58
    x0, x1 = left, width - right
    y0, y1 = top, height - bottom
    plot_w, plot_h = x1 - x0, y1 - y0
    xlo, xhi = min(xs), max(xs)
    ylo, yhi = min(ys), max(ys)
    pad_x, pad_y = (xhi - xlo) * 0.08, (yhi - ylo) * 0.08
    xlo, xhi = xlo - pad_x, xhi + pad_x
    ylo, yhi = ylo - pad_y, yhi + pad_y

    def Xp(value):
        return x0 + (value - xlo) / (xhi - xlo) * plot_w

    def Yp(value):
        return y1 - (value - ylo) / (yhi - ylo) * plot_h

    bits = [
        f'<svg viewBox="0 0 {width} {height}" width="100%" height="100%" '
        f'xmlns="http://www.w3.org/2000/svg" font-family="JetBrains Mono, monospace" class="vk-chart" role="img">',
        f'<rect x="0" y="0" width="{width}" height="{height}" rx="12" fill="{background}" stroke="{LINE}"/>',
    ]
    xticks = _nice_ticks(xlo, xhi, max(3, min(7, int(plot_w / 150))))
    yticks = _nice_ticks(ylo, yhi, 5)
    xstep, ystep = _tick_step(xticks), _tick_step(yticks)
    if grid:
        bits.append(f'<g stroke="{LINE_SOFT}" stroke-width="1">')
        for t in xticks:
            bits.append(
                f'<line x1="{Xp(t):.1f}" y1="{y0}" x2="{Xp(t):.1f}" y2="{y1}"/>'
            )
        for t in yticks:
            bits.append(
                f'<line x1="{x0}" y1="{Yp(t):.1f}" x2="{x1}" y2="{Yp(t):.1f}"/>'
            )
        bits.append("</g>")
    bits.append(
        f'<line x1="{x0}" y1="{y1}" x2="{x1}" y2="{y1}" stroke="{MUTED}" stroke-width="1.4"/>'
    )
    bits.append(
        f'<line x1="{x0}" y1="{y0}" x2="{x0}" y2="{y1}" stroke="{MUTED}" stroke-width="1.4"/>'
    )

    pixel_gap = min(plot_w / max(cols, 1), plot_h / max(rows, 1))
    max_len = pixel_gap * 0.42 * arrow_scale
    unit_to_px = min(plot_w / max(xhi - xlo, 1e-9), plot_h / max(yhi - ylo, 1e-9))
    for i in range(rows):
        for j in range(cols):
            u, v = u_rows[i][j], v_rows[i][j]
            mag = math.hypot(u, v)
            if mag == 0:
                continue
            if color_by_magnitude:
                color = _mix(low_color, high_color, mag / max_mag)
            else:
                color = ACCENT
            if normalize:
                scale = max_len / max_mag
            else:
                scale = unit_to_px * 0.85 * arrow_scale
            arrow_dx = u * scale
            arrow_dy = -v * scale
            sx, sy = Xp(xgrid[i][j]), Yp(ygrid[i][j])
            ex, ey = sx + arrow_dx, sy + arrow_dy
            length = math.hypot(arrow_dx, arrow_dy)
            if length < 1e-6:
                continue
            ux, uy = arrow_dx / length, arrow_dy / length
            head = min(9.0, max(5.0, length * 0.28))
            left_x, left_y = (
                ex - ux * head - uy * head * 0.5,
                ey - uy * head + ux * head * 0.5,
            )
            right_x, right_y = (
                ex - ux * head + uy * head * 0.5,
                ey - uy * head - ux * head * 0.5,
            )
            bits.append(
                f'<line x1="{sx:.1f}" y1="{sy:.1f}" x2="{ex:.1f}" y2="{ey:.1f}" '
                f'stroke="{color}" stroke-width="1.7" stroke-linecap="round"/>'
            )
            bits.append(
                f'<polygon points="{ex:.1f},{ey:.1f} {left_x:.1f},{left_y:.1f} {right_x:.1f},{right_y:.1f}" '
                f'fill="{color}"/>'
            )
    bits.append(f'<g fill="{MUTED}" font-size="13" text-anchor="end">')
    for t in yticks:
        bits.append(
            f'<text x="{x0 - 10}" y="{Yp(t) + 4.5:.1f}">{esc(_format_value(t, None, ystep))}</text>'
        )
    bits.append("</g>")
    bits.append(f'<g fill="{MUTED}" font-size="13" text-anchor="middle">')
    for t in xticks:
        bits.append(
            f'<text x="{Xp(t):.1f}" y="{y1 + 23}">{esc(_format_value(t, None, xstep))}</text>'
        )
    bits.append("</g>")
    if x_label:
        bits.append(
            f'<text x="{x0 + plot_w / 2:.1f}" y="{height - 16}" fill="{MUTED}" font-size="13" text-anchor="middle">{esc(x_label)}</text>'
        )
    if y_label:
        cy = y0 + plot_h / 2
        bits.append(
            f'<text transform="translate(18 {cy:.1f}) rotate(-90)" fill="{MUTED}" font-size="13" '
            f'text-anchor="middle">{esc(y_label)}</text>'
        )
    bits.append("</svg>")
    return "".join(bits)
