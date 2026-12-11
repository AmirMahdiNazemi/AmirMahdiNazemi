"""Display-font headings rendered as glyph-outline paths.

GitHub serves profile SVGs through camo as <img>, where webfonts do not
reliably load. Outlining the heading glyphs (Cinzel for the aion theme,
Orbitron for nebula) makes them pixel-identical on every viewer, while
all small/data text stays in the monospace stack. Characters without a
glyph fall back to a plain <text> element so nothing ever disappears.
"""
from .glyphs_cinzel import GLYPHS as _CINZEL, UPEM as _CINZEL_UPEM
from .glyphs_orbitron import GLYPHS as _ORBITRON, UPEM as _ORBITRON_UPEM
from .util import esc

_FONTS = {
    "cinzel": (_CINZEL, _CINZEL_UPEM),
    "orbitron": (_ORBITRON, _ORBITRON_UPEM),
}
_DEFAULT = {"aion": "cinzel", "nebula": "orbitron"}


def _glyphs(th: dict):
    name = th.get("heading_font") or _DEFAULT.get(th.get("name", ""), "orbitron")
    return _FONTS.get(name, _FONTS["orbitron"])


def heading_width(text: str, th: dict, size: float, tracking: float = 0.0):
    """Advance width in px at `size`, or None if any char lacks a glyph."""
    glyphs, upem = _glyphs(th)
    total = 0.0
    for ch in text:
        g = glyphs.get(ch)
        if g is None:
            return None
        total += g[0] * size / upem + tracking
    return total


def heading(x, y, text, th, size, tracking=0.0, anchor=None, fill=None, cls="", extra=""):
    """SVG for `text` with the baseline starting at (x, y).

    `tracking` is extra px after every glyph (mirrors SVG letter-spacing).
    """
    text = str(text)
    glyphs, upem = _glyphs(th)
    width = heading_width(text, th, size, tracking)
    if width is None:  # uncovered character: plain text fallback
        a = f' text-anchor="{anchor}"' if anchor else ""
        f = f' fill="{fill}"' if fill else ""
        c = f' class="{cls}"' if cls else ""
        return (
            f'<text x="{x:g}" y="{y:g}" font-size="{size:g}" letter-spacing="{tracking:g}"'
            f'{a}{f}{c}{(" " + extra) if extra else ""}>{esc(text)}</text>'
        )
    if anchor == "middle":
        start = x - width / 2
    elif anchor == "end":
        start = x - width
    else:
        start = x
    scale = size / upem
    track_units = tracking / scale if scale else 0.0
    parts = []
    off = 0.0
    for ch in text:
        adv, d = glyphs[ch]
        if d:
            parts.append(f'<path d="{d}" transform="translate({off:.1f} 0)"/>')
        off += adv + track_units
    f = f' fill="{fill}"' if fill else ""
    inner = (
        f'<g transform="translate({start:.1f} {y:g}) scale({scale:.4f} {-scale:.4f})"'
        f'{f}>' + "".join(parts) + "</g>"
    )
    if cls or extra:
        # CSS animation transform must not override the positioning transform
        # attribute, so the animated/filtered group wraps the positioned one.
        c = f' class="{cls}"' if cls else ""
        e = f' {extra}' if extra else ""
        return f"<g{c}{e}>{inner}</g>"
    return inner
