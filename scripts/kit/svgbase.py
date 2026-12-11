"""Shared SVG scaffolding: document wrapper, base CSS, backdrop, brackets."""
from .util import FONT, esc, tpl

BASE_CSS = """
text{font-family:@@FONT@@}
.l{font-size:9px;letter-spacing:1.8px;fill:@@DIM@@}
.s{font-size:8.5px;letter-spacing:1.4px;fill:@@DIM@@}
.t{fill:@@TEXT@@}
.b{font-weight:700}
.in{animation:fadein .9s ease-out both}
@keyframes fadein{from{opacity:0}}
.rise{animation:slide 1s cubic-bezier(.2,.8,.2,1) both}
@keyframes slide{from{opacity:0;transform:translateY(8px)}}
.blink{animation:blink 1.1s steps(1) infinite}
@keyframes blink{50%{opacity:0}}
.bar{transform-box:fill-box;transform-origin:0 50%;animation:grow 1.4s cubic-bezier(.2,.8,.2,1) both}
@keyframes grow{from{transform:scaleX(0)}}
.col{transform-box:fill-box;transform-origin:50% 100%;animation:up 1.2s cubic-bezier(.2,.8,.2,1) both}
@keyframes up{from{transform:scaleY(0)}}
@media (prefers-reduced-motion:reduce){.in,.rise,.blink,.bar,.col,.f,.pk{animation:none!important}}
"""


def base_css(th: dict) -> str:
    kw = {k.upper(): v for k, v in th.items() if isinstance(v, str)}
    css = tpl(BASE_CSS, FONT=FONT, **kw)
    for i, c in enumerate(th["ramp"]):
        css += f".c{i}{{fill:{c}}}"
    return css


def open_svg(w, h, th, title, css="", defs="", glow=None) -> str:
    glow_def = ""
    if glow:
        gx, gy, gr = glow
        glow_def = (
            f'<radialGradient id="bgglow" gradientUnits="userSpaceOnUse" cx="{gx}" cy="{gy}" r="{gr}">'
            f'<stop offset="0" stop-color="{th["primary"]}" stop-opacity=".13"/>'
            f'<stop offset="1" stop-color="{th["primary"]}" stop-opacity="0"/></radialGradient>'
        )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
        f'role="img" aria-label="{esc(title)}"><title>{esc(title)}</title><defs>'
        f"<style>{base_css(th)}{css}</style>"
        f'<filter id="glow" x="-60%" y="-60%" width="220%" height="220%">'
        f'<feGaussianBlur stdDeviation="2.4" result="b"/><feMerge><feMergeNode in="b"/>'
        f'<feMergeNode in="SourceGraphic"/></feMerge></filter>'
        f'<pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse">'
        f'<rect width="4" height="1" fill="#fff" opacity=".04"/></pattern>'
        f'<pattern id="grid" width="24" height="24" patternUnits="userSpaceOnUse">'
        f'<path d="M24 0H0V24" fill="none" stroke="{th["grid"]}" stroke-width=".7"/></pattern>'
        f'<linearGradient id="tg" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0" stop-color="{th["primary"]}"/><stop offset="1" stop-color="{th["secondary"]}"/></linearGradient>'
        f"{glow_def}{defs}</defs>"
    )


def backdrop(w, h, th, rx=14, glow=False, grid=True) -> str:
    out = [
        f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="{rx}" fill="{th["bg"]}" stroke="{th["line"]}"/>'
    ]
    if grid:
        out.append(f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="{rx}" fill="url(#grid)" opacity=".55"/>')
    if glow:
        out.append(f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="{rx}" fill="url(#bgglow)"/>')
    out.append(f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="{rx}" fill="url(#scan)"/>')
    return "".join(out)


def brackets(w, h, th, m=10, s=20, sw=1.6) -> str:
    c = th["primary"]
    return (
        f'<g fill="none" stroke="{c}" stroke-width="{sw}" stroke-linecap="square" opacity=".9">'
        f'<path d="M{m} {m + s}V{m}H{m + s}"/>'
        f'<path d="M{w - m - s} {m}H{w - m}V{m + s}"/>'
        f'<path d="M{m} {h - m - s}V{h - m}H{m + s}"/>'
        f'<path d="M{w - m - s} {h - m}H{w - m}V{h - m - s}"/></g>'
    )


def txt(x, y, s, cls="l", anchor=None, extra="") -> str:
    a = f' text-anchor="{anchor}"' if anchor else ""
    return f'<text x="{x:g}" y="{y:g}" class="{cls}"{a}{(" " + extra) if extra else ""}>{esc(s)}</text>'
