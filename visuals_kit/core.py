"""Core canvas, theming and rendering for the visuals kit."""

from __future__ import annotations

import html
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

BG = "#3d3d3d"
PANEL = "#47474e"
PANEL_2 = "#414147"
TEXT = "#f3f3f3"
MUTED = "#b2b2ba"
ACCENT = "#ccc0fc"
INK = "#2c2c30"
CODE = "#303035"
LINE = "rgba(255, 255, 255, 0.15)"
LINE_SOFT = "rgba(255, 255, 255, 0.09)"

# First colour is the site accent; the rest stay muted enough for dark panels.
SERIES_COLORS = [
    ACCENT,
    TEXT,
    "#9fc6ff",
    "#f0b9a8",
    "#a8d8c0",
    "#d7c47a",
]

_STYLES_PATH = Path(__file__).with_name("styles.css")


def esc(value) -> str:
    return html.escape(str(value), quote=True)


def color_alpha(color: str, alpha: float) -> str:
    """Return a CSS rgba() for a #rgb / #rrggbb colour."""
    value = color.strip()
    if value.startswith("#"):
        raw = value[1:]
        if len(raw) == 3:
            raw = "".join(ch * 2 for ch in raw)
        if len(raw) == 6:
            try:
                r, g, b = (int(raw[i : i + 2], 16) for i in (0, 2, 4))
                return f"rgba({r},{g},{b},{alpha:g})"
            except ValueError:
                pass
    if value.startswith("rgb(") and value.endswith(")"):
        return value[:-1].replace("rgb(", "rgba(", 1) + f",{alpha:g})"
    return value


def find_browser(override=None) -> str:
    candidates = [override] if override else []
    if os.environ.get("VISUALS_BROWSER"):
        candidates.append(os.environ["VISUALS_BROWSER"])
    candidates += ["chromium", "chromium-browser", "google-chrome"]
    for candidate in candidates:
        if not candidate:
            continue
        path = shutil.which(candidate) if os.sep not in candidate else candidate
        if path and os.path.exists(path):
            return path
    raise RuntimeError(
        "No Chromium browser found. Install chromium or set VISUALS_BROWSER=/path/to/chromium."
    )


class Figure:
    """A dark CV-style canvas that renders to PNG through headless Chromium."""

    def __init__(
        self,
        *,
        width: int = 1200,
        height: int = 600,
        title: str | None = None,
        subtitle: str | None = None,
        meta: str | None = None,
        padding: str | None = None,
        extra_css: str = "",
        out: str | os.PathLike | None = None,
    ):
        self.width = int(width)
        self.height = int(height)
        self.title = title
        self.subtitle = subtitle
        self.meta = meta
        self.padding = padding
        self.extra_css = extra_css
        self.out = Path(out).expanduser() if out else None
        self._parts: list[str] = []

    def add(self, *parts) -> "Figure":
        for part in parts:
            if part is None:
                continue
            if isinstance(part, (list, tuple)):
                self._parts.extend(str(item) for item in part if item is not None)
            else:
                self._parts.append(str(part))
        return self

    def header_html(self) -> str:
        if not (self.meta or self.title or self.subtitle):
            return ""
        bits = ['<header class="vk-header">']
        if self.meta:
            bits.append(f'<div class="vk-meta">{esc(self.meta)}</div>')
        if self.title:
            bits.append(f'<h1 class="vk-title">{esc(self.title)}</h1>')
        if self.subtitle:
            bits.append(f'<div class="vk-subtitle">{esc(self.subtitle)}</div>')
        bits.append("</header>")
        return "".join(bits)

    def to_html(self) -> str:
        styles = _STYLES_PATH.read_text(encoding="utf-8")
        padding = f' style="padding:{self.padding}"' if self.padding else ""
        extra = f"\n{self.extra_css}\n" if self.extra_css else ""
        content = "\n".join(self._parts)
        return (
            '<!doctype html><html><head><meta charset="utf-8">'
            f"<style>{styles}{extra}</style></head><body>"
            f'<div class="vk-frame"{padding}>'
            f"{self.header_html()}"
            f'<main class="vk-content">{content}</main>'
            "</div></body></html>"
        )

    def save_html(self, path: str | os.PathLike) -> Path:
        out = Path(path).expanduser().resolve()
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(self.to_html(), encoding="utf-8")
        return out

    def save(
        self,
        path: str | os.PathLike | None = None,
        *,
        browser: str | None = None,
        scale: float = 1.0,
    ) -> Path:
        target = Path(path).expanduser() if path else self.out
        if target is None:
            raise ValueError(
                "No output path given; pass fig.save('out.png') or Figure(out=...)."
            )
        target = target.resolve()
        if target.suffix.lower() != ".png":
            target = target.with_suffix(".png")
        target.parent.mkdir(parents=True, exist_ok=True)
        browser_path = find_browser(browser)
        with tempfile.TemporaryDirectory(prefix="visuals-kit-") as tmp:
            html_path = Path(tmp) / "figure.html"
            html_path.write_text(self.to_html(), encoding="utf-8")
            cmd = [
                browser_path,
                "--headless=new",
                "--no-sandbox",
                "--disable-gpu",
                "--hide-scrollbars",
                f"--force-device-scale-factor={scale:g}",
                f"--window-size={self.width},{self.height}",
                "--virtual-time-budget=2500",
                f"--screenshot={target}",
                html_path.as_uri(),
            ]
            proc = subprocess.run(cmd, text=True, capture_output=True)
            if proc.returncode != 0 or not target.is_file():
                detail = (proc.stderr or proc.stdout).strip().splitlines()
                raise RuntimeError(
                    f"Failed to render {target}:\n" + "\n".join(detail[-6:])
                )
        return target


def row(*parts, gap: int = 18) -> str:
    return (
        f'<div class="vk-row" style="gap:{gap}px">'
        + "".join(str(p) for p in parts)
        + "</div>"
    )


def col(*parts, gap: int = 14) -> str:
    return (
        f'<div class="vk-col" style="gap:{gap}px">'
        + "".join(str(p) for p in parts)
        + "</div>"
    )


def panel(
    content: str, *, title: str | None = None, accent: bool = False, flex: float = 1
) -> str:
    bits = [f'<div class="vk-panel" style="flex:{flex:g}">']
    if title:
        cls = "vk-panel-title accent" if accent else "vk-panel-title"
        bits.append(f'<div class="{cls}">{esc(title)}</div>')
    bits.append(str(content))
    bits.append("</div>")
    return "".join(bits)


def note(text: str) -> str:
    return f'<div class="vk-note">{esc(text)}</div>'


def code_block(code: str) -> str:
    return f'<div class="vk-code">{esc(code)}</div>'
