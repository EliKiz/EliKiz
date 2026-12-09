"""SVG primitives for the profile images.

Visual language, taken from the profile banner: a deep slate sky, layers of
misty mountains, thin flowing lines, light geometric type (Montserrat), and
dark frosted-glass panels with a hairline rim. Monochrome on purpose.

GitHub shows README images through <img>, which never loads external fonts or
files, so each SVG carries its own subset of the font.
"""

from __future__ import annotations

import base64
import html
import io
import math
import os
import random
import re
from dataclasses import dataclass, field

from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

ROOT = os.path.dirname(os.path.abspath(__file__))
FONT_PATH = os.path.join(ROOT, "fonts", "Montserrat.ttf")
ICON_DIR = os.path.join(ROOT, "icons")

# --------------------------------------------------------------------------
# Palette
# --------------------------------------------------------------------------

SKY_TOP = "#1A2130"
SKY_BOTTOM = "#2C3648"
MIST = "#9AA6B8"
RIDGES = ["#3A4558", "#2D3646", "#222A37", "#1A202B"]

TEXT = "#EEF1F5"
TEXT2 = "#AEB7C4"
TEXT3 = "#768295"
HAIRLINE = "rgba(255,255,255,0.10)"
GLYPH = "#D5DBE4"

# Heatmap: empty, then four steps from slate to near white.
LEVELS = ["rgba(255,255,255,0.06)", "#4B5669", "#6E7A8E", "#A3ADBC", "#E4E8EE"]
# Languages bar: monochrome steps, lightest first.
LANG_SHADES = ["#E4E8EE", "#B7C0CC", "#8D98A9", "#677387", "#4B5669", "#384254", "#2A3242"]


# --------------------------------------------------------------------------
# Fonts
# --------------------------------------------------------------------------

_instances: dict[int, bytes] = {}
_metrics: dict[int, tuple[dict, dict, int]] = {}


def _instance(weight: int) -> TTFont:
    if weight not in _instances:
        inst = instancer.instantiateVariableFont(TTFont(FONT_PATH), {"wght": weight})
        buf = io.BytesIO()
        inst.save(buf)
        _instances[weight] = buf.getvalue()
    return TTFont(io.BytesIO(_instances[weight]))


def text_width(text: str, size: float, weight: int = 400, tracking: float = 0.0) -> float:
    if weight not in _metrics:
        f = _instance(weight)
        _metrics[weight] = (f.getBestCmap(), f["hmtx"].metrics, f["head"].unitsPerEm)
    cmap, hmtx, upm = _metrics[weight]
    space = cmap[32]
    units = sum(hmtx[cmap.get(ord(c), space)][0] for c in text)
    return units * size / upm + tracking * size * max(0, len(text) - 1)


def _embedded_font(weight: int, chars: set[str]) -> str:
    font = _instance(weight)
    opts = subset.Options()
    opts.flavor = "woff2"
    opts.layout_features = ["kern", "liga", "tnum", "lnum"]
    opts.name_IDs = []
    sub = subset.Subsetter(opts)
    sub.populate(text="".join(sorted(chars)) + " ")
    sub.subset(font)
    font.flavor = "woff2"
    buf = io.BytesIO()
    font.save(buf)
    return base64.b64encode(buf.getvalue()).decode()


# --------------------------------------------------------------------------
# Icons
# --------------------------------------------------------------------------

def simple_icon(slug: str) -> str:
    with open(os.path.join(ICON_DIR, f"{slug}.svg"), encoding="utf-8") as fh:
        return re.search(r'<path d="([^"]+)"', fh.read()).group(1)


# Hand-drawn 24x24 glyphs for things without a brand mark: ("fill" | "stroke", path)
CUSTOM_GLYPHS = {
    "agents": ("fill", "M12 1.8c.7 5.6 4.6 9.5 10.2 10.2-5.6.7-9.5 4.6-10.2 10.2C11.3 16.6 7.4 12.7 1.8 12 7.4 11.3 11.3 7.4 12 1.8Z"),
    "rag": ("stroke", "M13 3H6.5A1.5 1.5 0 0 0 5 4.5v15A1.5 1.5 0 0 0 6.5 21H10M13 3l5 5M13 3v5h5M18 8v2.5M15.5 19.5a3 3 0 1 0 0-6 3 3 0 0 0 0 6ZM17.7 17.7 20.5 20.5"),
    "tools": ("stroke", "M8.5 4C6.6 4 6 5 6 6.8v2.4C6 10.6 5.3 11.6 3.8 12c1.5.4 2.2 1.4 2.2 2.8v2.4C6 19 6.6 20 8.5 20M15.5 4C17.4 4 18 5 18 6.8v2.4c0 1.4.7 2.4 2.2 2.8-1.5.4-2.2 1.4-2.2 2.8v2.4c0 1.8-.6 2.8-2.5 2.8"),
    "orchestration": ("stroke", "M6 7.5a2.5 2.5 0 1 0 0-5 2.5 2.5 0 0 0 0 5ZM18 7.5a2.5 2.5 0 1 0 0-5 2.5 2.5 0 0 0 0 5ZM12 21.5a2.5 2.5 0 1 0 0-5 2.5 2.5 0 0 0 0 5ZM8.5 5h7M7.2 7.2l3.6 9.6M16.8 7.2l-3.6 9.6"),
    "evals": ("stroke", "M4 20h16M6.5 16.5v-4M11 16.5V9M15.5 16.5v-6M17 6.5l1.5 1.5L21.5 5"),
    "langfuse": ("stroke", "M3 12h3.5l2.2-5.5 3.6 11 2.6-7.5 1.6 2H21"),
    "websocket": ("stroke", "M4 8.5h14M14.5 5 18 8.5 14.5 12M20 15.5H6M9.5 12 6 15.5 9.5 19"),
    "database": ("stroke", "M12 8c4.4 0 8-1.3 8-3s-3.6-3-8-3-8 1.3-8 3 3.6 3 8 3ZM4 5v14c0 1.7 3.6 3 8 3s8-1.3 8-3V5M4 12c0 1.7 3.6 3 8 3s8-1.3 8-3"),
    "mail": ("stroke", "M3.5 6.5h17v11h-17zM4 7l8 6 8-6"),
    "sse": ("stroke", "M12 12h.01M8.5 8.5a5 5 0 0 0 0 7M15.5 8.5a5 5 0 0 1 0 7M5.6 5.6a9 9 0 0 0 0 12.8M18.4 5.6a9 9 0 0 1 0 12.8"),
    "external": ("stroke", "M14 4h6v6M20 4l-9 9M18 14v5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1h5"),
    "linkedin": ("fill", "M4 3h16a1 1 0 0 1 1 1v16a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1Zm2.5 7.5V18h2.6v-7.5H6.5Zm1.3-4a1.5 1.5 0 1 0 0 3 1.5 1.5 0 0 0 0-3Zm3.3 4V18h2.6v-4c0-1.1.4-1.9 1.5-1.9s1.3.9 1.3 2V18H19v-4.6c0-2.3-1.2-3.1-2.8-3.1-1.3 0-2 .6-2.4 1.2v-1h-2.7Z"),
}


def glyph_svg(name: str, x: float, y: float, size: float, color: str = GLYPH) -> str:
    s = size / 24
    if name in CUSTOM_GLYPHS:
        kind, d = CUSTOM_GLYPHS[name]
        if kind == "fill":
            return f'<path d="{d}" fill="{color}" fill-rule="evenodd" transform="translate({x:.2f} {y:.2f}) scale({s:.4f})"/>'
        return (f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{1.6 / s:.2f}" '
                f'stroke-linecap="round" stroke-linejoin="round" transform="translate({x:.2f} {y:.2f}) scale({s:.4f})"/>')
    return f'<path d="{simple_icon(name)}" fill="{color}" transform="translate({x:.2f} {y:.2f}) scale({s:.4f})"/>'


# --------------------------------------------------------------------------
# Landscape
# --------------------------------------------------------------------------

def _ridge(width: float, height: float, base: float, amp: float, rng: random.Random) -> str:
    waves = [(rng.uniform(0.002, 0.004), rng.uniform(0, 6.28), amp),
             (rng.uniform(0.006, 0.010), rng.uniform(0, 6.28), amp * 0.45),
             (rng.uniform(0.016, 0.024), rng.uniform(0, 6.28), amp * 0.05)]
    pts = []
    x = -10.0
    while x <= width + 10:
        y = base - sum(a * math.sin(x * f + p) for f, p, a in waves)
        pts.append(f"{x:.0f},{y:.1f}")
        x += 10
    return f"M{pts[0]} L{' '.join(pts[1:])} L{width + 10:.0f},{height + 10} L-10,{height + 10} Z"


def _flow_lines(x0: float, y0: float, w: float, h: float, n: int, rng: random.Random) -> str:
    out = []
    for i in range(n):
        y = y0 + h * i / n
        a1, a2 = rng.uniform(8, 18), rng.uniform(6, 14)
        out.append(
            f'<path d="M{x0:.0f} {y + a1:.1f} C{x0 + w * 0.3:.0f} {y - a1:.1f} {x0 + w * 0.55:.0f} {y + a2 + 10:.1f} '
            f'{x0 + w * 0.75:.0f} {y - 4:.1f} S{x0 + w:.0f} {y - a2:.1f} {x0 + w + 20:.0f} {y + 6:.1f}" '
            f'fill="none" stroke="#fff" stroke-opacity="{0.05 + 0.03 * (i % 3):.2f}" stroke-width="0.8"/>'
        )
    return "".join(out)


# --------------------------------------------------------------------------
# Document builder
# --------------------------------------------------------------------------

@dataclass
class Doc:
    width: int
    height: int
    prefix: str
    title: str
    seed: int = 1
    radius: int = 18
    parts: list[str] = field(default_factory=list)
    defs: list[str] = field(default_factory=list)
    css: list[str] = field(default_factory=list)
    fonts: dict[int, set[str]] = field(default_factory=dict)
    _n: int = 0

    def id(self, name: str) -> str:
        return f"{self.prefix}-{name}"

    def text(self, x: float, y: float, s: str, size: float, weight: int = 400,
             fill: str = TEXT, anchor: str = "start", tracking: float = 0.0) -> None:
        self.fonts.setdefault(weight, set()).update(s)
        ls = f' letter-spacing="{tracking * size:.2f}"' if tracking else ""
        self.parts.append(
            f'<text x="{x:.1f}" y="{y:.1f}" font-family="{self.prefix}w{weight}" font-size="{size}" '
            f'fill="{fill}" text-anchor="{anchor}"{ls}>{html.escape(s)}</text>'
        )

    # ---- landscape --------------------------------------------------------
    def landscape(self, horizon: float = 0.62, glow_x: float = 0.78, amp: float = 1.0, glow: float = 0.55,
                  lines: tuple[float, float, float, float] | None = None) -> None:
        """Sky, a soft mist glow and four mountain ridges, front to back darker."""
        w, h = self.width, self.height
        rng = random.Random(self.seed)
        ridge_svg = []
        for i, color in enumerate(RIDGES):
            base = h * (horizon + i * (1 - horizon) * 0.26)
            path = _ridge(w, h, base, (16 + 6 * i) * amp, rng)
            blur = f' filter="url(#{self.id("haze")})"' if i == 0 else ""
            ridge_svg.append(f'<path d="{path}" fill="{color}"{blur}/>')
            # mist sitting on each ridge
            ridge_svg.append(
                f'<rect x="0" y="{base - 40 * amp:.0f}" width="{w}" height="{60 * amp:.0f}" fill="url(#{self.id("mist")})" '
                f'opacity="{0.55 - i * 0.12:.2f}"/>'
            )
        flow = _flow_lines(*lines, 9, rng) if lines else ""
        self.defs.append(
            f'<linearGradient id="{self.id("sky")}" x1="0" y1="0" x2="0" y2="1">'
            f'<stop offset="0" stop-color="{SKY_TOP}"/><stop offset="{horizon:.2f}" stop-color="{SKY_BOTTOM}"/>'
            f'<stop offset="1" stop-color="{SKY_BOTTOM}"/></linearGradient>'
            f'<radialGradient id="{self.id("glow")}" cx="{glow_x}" cy="{horizon + 0.02:.2f}" r="0.55" '
            f'gradientTransform="translate({glow_x} {horizon}) scale(1 0.55) translate({-glow_x} {-horizon})">'
            f'<stop offset="0" stop-color="{MIST}" stop-opacity="{glow}"/>'
            f'<stop offset="1" stop-color="{MIST}" stop-opacity="0"/></radialGradient>'
            f'<linearGradient id="{self.id("mist")}" x1="0" y1="0" x2="0" y2="1">'
            f'<stop offset="0" stop-color="{MIST}" stop-opacity="0"/><stop offset="0.6" stop-color="{MIST}" stop-opacity="0.22"/>'
            f'<stop offset="1" stop-color="{MIST}" stop-opacity="0"/></linearGradient>'
            f'<filter id="{self.id("haze")}" x="-5%" y="-20%" width="110%" height="140%"><feGaussianBlur stdDeviation="1.6"/></filter>'
            f'<g id="{self.id("land")}">'
            f'<rect width="{w}" height="{h}" fill="url(#{self.id("sky")})"/>'
            f'<rect width="{w}" height="{h}" fill="url(#{self.id("glow")})"/>'
            f'{flow}{"".join(ridge_svg)}</g>'
            f'<filter id="{self.id("frost")}" x="-5%" y="-5%" width="110%" height="110%">'
            f'<feGaussianBlur stdDeviation="10"/></filter>'
            f'<filter id="{self.id("shadow")}" x="-20%" y="-20%" width="140%" height="160%">'
            f'<feGaussianBlur stdDeviation="10"/></filter>'
            f'<linearGradient id="{self.id("rim")}" x1="0" y1="0" x2="0" y2="1">'
            f'<stop offset="0" stop-color="#fff" stop-opacity="0.26"/>'
            f'<stop offset="0.5" stop-color="#fff" stop-opacity="0.06"/>'
            f'<stop offset="1" stop-color="#fff" stop-opacity="0.12"/></linearGradient>'
            f'<linearGradient id="{self.id("sheen")}" x1="0" y1="0" x2="0" y2="1">'
            f'<stop offset="0" stop-color="#fff" stop-opacity="0.06"/>'
            f'<stop offset="0.4" stop-color="#fff" stop-opacity="0"/></linearGradient>'
        )
        self.parts.append(f'<use href="#{self.id("land")}"/>')

    # ---- glass ------------------------------------------------------------
    def glass(self, x: float, y: float, w: float, h: float, r: float = 14, tint: float = 0.42) -> None:
        """A dark frosted panel: blurred landscape, slate tint, faint sheen, hairline rim."""
        self._n += 1
        cid = self.id(f"c{self._n}")
        geom = f'x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r}"'
        self.defs.append(f'<clipPath id="{cid}"><rect {geom}/></clipPath>')
        self.parts.append(
            f'<rect x="{x:.1f}" y="{y + 8:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r}" fill="#05070B" '
            f'fill-opacity="0.35" filter="url(#{self.id("shadow")})"/>'
            f'<g clip-path="url(#{cid})">'
            f'<use href="#{self.id("land")}" filter="url(#{self.id("frost")})"/>'
            f'<rect {geom} fill="#121821" fill-opacity="{tint}"/>'
            f'<rect {geom} fill="url(#{self.id("sheen")})"/></g>'
            f'<rect x="{x + 0.5:.1f}" y="{y + 0.5:.1f}" width="{w - 1:.1f}" height="{h - 1:.1f}" rx="{r - 0.5}" '
            f'fill="none" stroke="url(#{self.id("rim")})"/>'
        )

    def hairline(self, x1: float, y1: float, x2: float, y2: float) -> None:
        self.parts.append(f'<path d="M{x1:.1f} {y1:.1f}H{x2:.1f}" stroke="{HAIRLINE}"/>' if y1 == y2 else
                          f'<path d="M{x1:.1f} {y1:.1f}L{x2:.1f} {y2:.1f}" stroke="{HAIRLINE}"/>')

    # ---- output -----------------------------------------------------------
    def render(self) -> str:
        faces = "".join(
            f"@font-face{{font-family:{self.prefix}w{weight};"
            f"src:url(data:font/woff2;base64,{_embedded_font(weight, chars)}) format('woff2');}}"
            for weight, chars in sorted(self.fonts.items())
        )
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.width}" height="{self.height}" '
            f'viewBox="0 0 {self.width} {self.height}" role="img" aria-label="{html.escape(self.title)}">'
            f"<title>{html.escape(self.title)}</title><style>{faces}{''.join(self.css)}</style>"
            f'<defs>{"".join(self.defs)}'
            f'<clipPath id="{self.id("frame")}"><rect width="{self.width}" height="{self.height}" rx="{self.radius}"/></clipPath>'
            f'</defs><g clip-path="url(#{self.id("frame")})">{"".join(self.parts)}</g></svg>\n'
        )
