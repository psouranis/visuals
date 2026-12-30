"""Matrix/heatmap, table and flow diagram components for the visuals kit."""

from __future__ import annotations

from .core import ACCENT, INK, MUTED, PANEL_2, TEXT, esc


def _hex_to_rgb(color: str) -> tuple[int, int, int]:
    value = color.lstrip("#")
    if len(value) == 3:
        value = "".join(ch * 2 for ch in value)
    return tuple(int(value[i : i + 2], 16) for i in (0, 2, 4))


def _rgb_to_hex(rgb) -> str:
    return "#" + "".join(f"{max(0, min(255, int(round(c)))):02x}" for c in rgb)


def _mix(c1: str, c2: str, t: float) -> str:
    a, b = _hex_to_rgb(c1), _hex_to_rgb(c2)
    return _rgb_to_hex(tuple(a[i] + (b[i] - a[i]) * t for i in range(3)))


def _luminance(color: str) -> float:
    r, g, b = _hex_to_rgb(color)
    return 0.299 * r + 0.587 * g + 0.114 * b


def _format_cell(value, fmt=None) -> str:
    if fmt is not None:
        if callable(fmt):
            return str(fmt(value))
        if isinstance(fmt, str):
            return fmt.format(value) if "{" in fmt else format(value, fmt)
    if isinstance(value, float):
        if value == 0:
            return "0"
        if value.is_integer():
            return f"{int(value)}"
        return f"{value:.3g}"
    return str(value)


def matrix(
    data,
    *,
    row_labels=None,
    col_labels=None,
    cell_w: int = 54,
    cell_h: int = 32,
    gap: int = 4,
    fmt=None,
    heatmap: bool = False,
    min_value=None,
    max_value=None,
    highlight=None,
    highlight_zeros: bool = False,
    highlight_color: str = ACCENT,
    highlight_text: str = INK,
    base_color: str = "#5a5a63",
    low_color: str = PANEL_2,
    high_color: str = ACCENT,
    caption: str | None = None,
    show_colorbar: bool = False,
    colorbar_label: str | None = None,
    colorbar_width: int = 86,
) -> str:
    """Render a matrix grid, optionally as a numeric heatmap.

    `highlight` can be a callable `(row, col, value) -> bool` or a set of
    `(row, col)` tuples. `highlight_zeros=True` highlights zero cells.
    """

    rows = [list(row) for row in data]
    if not rows:
        raise ValueError("matrix needs at least one row.")
    ncols = max(len(row) for row in rows)
    for row in rows:
        row.extend([""] * (ncols - len(row)))
    nrows = len(rows)

    numeric = [
        v
        for row in rows
        for v in row
        if isinstance(v, (int, float)) and not isinstance(v, bool)
    ]
    if heatmap:
        if not numeric:
            raise ValueError("heatmap matrix needs numeric values.")
        lo = float(min_value) if min_value is not None else float(min(numeric))
        hi = float(max_value) if max_value is not None else float(max(numeric))
        if hi <= lo:
            hi = lo + 1

    def highlighted(r, c, v) -> bool:
        if (
            highlight_zeros
            and isinstance(v, (int, float))
            and not isinstance(v, bool)
            and v == 0
        ):
            return True
        if highlight is None:
            return False
        if callable(highlight):
            return bool(highlight(r, c, v))
        return (r, c) in highlight

    if row_labels is not None and len(row_labels) != nrows:
        raise ValueError("row_labels must match the number of rows.")
    if col_labels is not None and len(col_labels) != ncols:
        raise ValueError("col_labels must match the number of columns.")

    bits = ['<div class="vk-matrix-wrap">']
    if caption:
        bits.append(f'<div class="vk-matrix-cap">{esc(caption)}</div>')
    columns = "auto " if row_labels is not None else ""
    columns += f"repeat({ncols}, {cell_w}px)"
    grid_bits = [
        f'<div class="vk-matrix-grid" style="grid-template-columns:{columns};gap:{gap}px">'
    ]
    if col_labels is not None:
        if row_labels is not None:
            grid_bits.append("<div></div>")
        for label in col_labels:
            grid_bits.append(f'<div class="vk-matrix-col-label">{esc(label)}</div>')
    for ri, row in enumerate(rows):
        if row_labels is not None:
            grid_bits.append(
                f'<div class="vk-matrix-label" style="height:{cell_h}px">{esc(row_labels[ri])}</div>'
            )
        for ci, value in enumerate(row):
            is_highlight = highlighted(ri, ci, value)
            background = base_color
            text_color = TEXT
            border = "1px solid rgba(255,255,255,0.08)"
            if is_highlight:
                background = highlight_color
                text_color = highlight_text
                border = f"1px solid {highlight_color}"
            elif (
                heatmap
                and isinstance(value, (int, float))
                and not isinstance(value, bool)
            ):
                t = max(0.0, min(1.0, (float(value) - lo) / (hi - lo)))
                background = _mix(low_color, high_color, t)
                text_color = INK if _luminance(background) > 140 else TEXT
            grid_bits.append(
                f'<div class="vk-matrix-cell" style="width:{cell_w}px;height:{cell_h}px;'
                f'background:{background};color:{text_color};border:{border}">'
                f"{esc(_format_cell(value, fmt))}</div>"
            )
    grid_bits.append("</div>")
    if show_colorbar and heatmap:
        from .threed import colorbar

        cb_height = max(160, min(340, nrows * cell_h + 60))
        bar = colorbar(
            lo,
            hi,
            low_color=low_color,
            high_color=high_color,
            label=colorbar_label,
            width=colorbar_width,
            height=cb_height,
            value_format=fmt if isinstance(fmt, str) and "{" not in str(fmt) else None,
        )
        bits.append('<div class="vk-matrix-row">')
        bits.extend(grid_bits)
        bits.append(f'<div class="vk-matrix-colorbar">{bar}</div>')
        bits.append("</div>")
    else:
        bits.extend(grid_bits)
    bits.append("</div>")
    return "".join(bits)


def heatmap(data, **kwargs) -> str:
    """Alias for matrix(data, heatmap=True, ...)."""
    kwargs["heatmap"] = True
    return matrix(data, **kwargs)


def table(
    headers,
    rows,
    *,
    aligns=None,
    highlight_rows=None,
    highlight_cols=None,
    footer: str | None = None,
    font_size: int = 15,
) -> str:
    """Render a clean table. Cells are text-escaped; HTML is not interpreted."""

    headers = [str(h) for h in headers] if headers is not None else []
    rows = [list(row) for row in rows]
    ncols = max(len(headers), max((len(r) for r in rows), default=0))
    align_list = list(aligns) if aligns else ["left"] * ncols
    align_list += ["left"] * (ncols - len(align_list))
    highlight_rows = set(highlight_rows or [])
    highlight_cols = set(highlight_cols or [])

    bits = [f'<table class="vk-table" style="font-size:{font_size}px">']
    if headers:
        bits.append("<thead><tr>")
        for ci, header in enumerate(headers):
            bits.append(f'<th style="text-align:{align_list[ci]}">{esc(header)}</th>')
        bits.append("</tr></thead>")
    bits.append("<tbody>")
    for ri, row in enumerate(rows):
        cls = ' class="accent"' if ri in highlight_rows else ""
        bits.append(f"<tr{cls}>")
        for ci in range(ncols):
            value = row[ci] if ci < len(row) else ""
            style = [f"text-align:{align_list[ci]}"]
            if ci in highlight_cols:
                style.append(f"color:{ACCENT}")
            bits.append(f'<td style="{";".join(style)}">{esc(value)}</td>')
        bits.append("</tr>")
    bits.append("</tbody></table>")
    if footer:
        bits.append(f'<div class="vk-table-foot">{esc(footer)}</div>')
    return "".join(bits)


def flow(
    steps,
    *,
    vertical: bool = False,
    back: str | None = None,
    note: str | None = None,
    accent=None,
) -> str:
    """Render a simple flow of boxes with arrows.

    `steps` is a list of strings, `(name, detail)` tuples, or dicts with
    `name`, `detail`, and optional `number`. `back` adds a return-arrow line.
    `accent` is an index or list of indices to emphasise.
    """

    if accent is None:
        accent_set = set()
    elif isinstance(accent, int):
        accent_set = {accent}
    else:
        accent_set = set(accent)
    arrow = "↓" if vertical else "→"
    bits = [f'<div class="vk-flow{" vertical" if vertical else ""}">']
    for index, step in enumerate(steps):
        if isinstance(step, dict):
            name = step.get("name", "")
            detail = step.get("detail")
            number = step.get("number", f"{index + 1:02d}")
        elif isinstance(step, (tuple, list)):
            name = step[0] if len(step) > 0 else ""
            detail = step[1] if len(step) > 1 else None
            number = f"{index + 1:02d}"
        else:
            name = str(step)
            detail = None
            number = f"{index + 1:02d}"
        if index:
            bits.append(f'<div class="vk-flow-arrow">{arrow}</div>')
        cls = "vk-flow-step accent" if index in accent_set else "vk-flow-step"
        bits.append(f'<div class="{cls}">')
        bits.append(f'<div class="vk-flow-num">{esc(number)}</div>')
        bits.append(f'<div class="vk-flow-name">{esc(name)}</div>')
        if detail:
            bits.append(f'<div class="vk-flow-detail">{esc(detail)}</div>')
        bits.append("</div>")
    bits.append("</div>")
    if back:
        bits.append(
            '<div class="vk-flow-back"><span class="line"></span>'
            f'<span class="arrow">↺</span><span>{esc(back)}</span>'
            '<span class="line"></span></div>'
        )
    if note:
        bits.append(f'<div class="vk-note" style="margin-top:14px">{esc(note)}</div>')
    return "".join(bits)
