"""Static (but animated) SVG pieces: header, section bars, chips, stack, project cards, footer."""
import math
from datetime import date

from .heading import heading, heading_width
from .radar_svg import polar
from .svgbase import backdrop, brackets, open_svg, txt
from .util import CHAR, esc, text_w, wrap


def _scanner(th, w, y, seg=140, dur=6, x0=20):
    """A thin highlight that travels along a line (SMIL)."""
    return (
        f'<rect y="{y}" width="{seg}" height="1.6" fill="url(#sg)">'
        f'<animate attributeName="x" values="{x0 - seg};{w - x0};{x0 - seg}" dur="{dur}s" repeatCount="indefinite"/></rect>'
    )


def _sg(th):
    return (
        f'<linearGradient id="sg" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{th["primary"]}" stop-opacity="0"/>'
        f'<stop offset=".5" stop-color="{th["primary"]}"/><stop offset="1" stop-color="{th["primary"]}" stop-opacity="0"/></linearGradient>'
    )


# --------------------------------------------------------------------------- header

def _dial(cx, cy, r, th, label):
    out = [f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{th["panel"]}" stroke="{th["line"]}"/>']
    for i in range(60):
        long = i % 5 == 0
        x1, y1 = polar(cx, cy, r - 2, i * 6)
        x2, y2 = polar(cx, cy, r - (11 if long else 6), i * 6)
        out.append(
            f'<path d="M{x1:.1f} {y1:.1f}L{x2:.1f} {y2:.1f}" stroke="{th["primary"] if long else th["dim"]}" '
            f'stroke-width="{1.6 if long else 1}" opacity="{1 if long else .55}"/>'
        )
    rot = lambda dur, rev=False: (
        f'<animateTransform attributeName="transform" type="rotate" from="{360 if rev else 0} {cx} {cy}" '
        f'to="{0 if rev else 360} {cx} {cy}" dur="{dur}s" repeatCount="indefinite"/>'
    )
    out.append(
        f'<circle cx="{cx}" cy="{cy}" r="{r + 11}" fill="none" stroke="{th["primary"]}" opacity=".45" '
        f'stroke-dasharray="3 10">{rot(120)}</circle>'
    )
    out.append(
        f'<circle cx="{cx}" cy="{cy}" r="{r - 22}" fill="none" stroke="{th["secondary"]}" opacity=".6" '
        f'stroke-dasharray="1 5">{rot(70, True)}</circle>'
    )
    for rad, dur, col, rev in [(r - 22, 9, th["primary"], False), (r - 40, 15, th["secondary"], True), (r - 58, 23, th["accent"], False)]:
        out.append(f'<circle cx="{cx}" cy="{cy}" r="{rad}" fill="none" stroke="{th["line"]}" opacity=".8"/>')
        out.append(
            f'<g>{rot(dur, rev)}<circle cx="{cx}" cy="{cy - rad}" r="3.2" fill="{col}" filter="url(#glow)"/></g>'
        )
    out.append(heading(cx, cy + 40, label, th, 13, 5, anchor="middle", fill="url(#tg)"))
    out.append(
        f'<g>{rot(60)}<path d="M{cx} {cy + 12}V{cy - r + 14}" stroke="{th["accent"]}" stroke-width="1.6" '
        f'filter="url(#glow)"/></g><circle cx="{cx}" cy="{cy}" r="3.6" fill="{th["accent"]}"/>'
    )
    return "".join(out)


def header_svg(cfg, th):
    h = cfg["header"]
    W, H = 1000, 270
    name = cfg["display_name"]
    p = open_svg(W, H, th, f"{name} profile header", defs=_sg(th), glow=(820, 130, 320))
    p += backdrop(W, H, th, glow=True) + brackets(W, H, th)
    p += txt(48, 38, h.get("top", ""), "l")
    status = h.get("status", "LINK STABLE")
    dot_x = W - 48 - text_w(status, 9, 1.8) - 14
    p += f'<circle cx="{dot_x:.0f}" cy="35" r="3" fill="{th["primary"]}"><animate attributeName="opacity" values="1;.2;1" dur="1.6s" repeatCount="indefinite"/></circle>'
    p += txt(W - 48, 38, status, "l", "end")
    p += f'<path d="M48 54H{W - 48}" stroke="{th["line"]}" stroke-dasharray="2 5"/>'

    ls_ratio = 0.10
    fs = 54.0
    while fs > 12 and (heading_width(name, th, fs, fs * ls_ratio) or 1e9) > 600:
        fs -= 1
    if heading_width(name, th, fs, fs * ls_ratio) is None:
        fs = min(54, 600 / (len(name) * (CHAR + 0.14)))
        ls_ratio = 0.14
    p += heading(48, 130, name, th, fs, fs * ls_ratio, fill="url(#tg)", cls="rise",
                 extra='filter="url(#glow)"')
    p += f'<text x="50" y="164" class="rise t" style="animation-delay:.25s" font-size="14" letter-spacing="3.4" opacity=".92">{esc(h.get("tagline", ""))}</text>'
    lines = wrap("MISSION: " + h.get("mission", ""), 74, 2)
    y = 204
    for i, line in enumerate(lines):
        prefix = "> " if i == 0 else "  "
        p += f'<text x="48" y="{y + i * 20}" class="in" style="animation-delay:{0.5 + i * 0.2}s" font-size="11.5" letter-spacing=".6" fill="{th["dim"]}">{esc(prefix + line)}</text>'
    last = prefix + lines[-1] if lines else "> "
    cx_ = 48 + len(last) * (11.5 * CHAR + 0.6) + 4
    p += f'<rect class="blink" x="{cx_:.0f}" y="{y + (len(lines) - 1) * 20 - 11}" width="8" height="13" fill="{th["primary"]}"/>'
    p += txt(48, 250, h.get("bottom", ""), "s")

    p += _dial(820, 154, 80, th, cfg.get("dial_text", name[:3]))
    p += txt(820, 262, h.get("dial_caption", f"EPOCH {date.today().year}"), "s", "middle")
    return p + "</svg>"


# --------------------------------------------------------------------------- section bar

def section_svg(th, n, title, tag):
    W, H = 1000, 46
    p = open_svg(W, H, th, f"{n} {title}", defs=_sg(th))
    p += f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="6" fill="{th["panel"]}" stroke="{th["line"]}"/>'
    p += f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="6" fill="url(#scan)"/>'
    p += f'<rect x="16" y="11" width="46" height="24" rx="3" fill="{th["panel2"]}" stroke="{th["primary"]}"/>'
    p += f'<text x="39" y="28" text-anchor="middle" font-size="13" font-weight="700" fill="{th["primary"]}">{esc(n)}</text>'
    ls = 6
    p += heading(80, 29, title, th, 15, ls, fill=th["text"])
    tw = heading_width(title, th, 15, ls)
    cur_x = 80 + (tw if tw is not None else len(title) * (15 * CHAR + ls)) + 4
    p += f'<rect class="blink" x="{cur_x:.0f}" y="14" width="9" height="18" fill="{th["primary"]}"/>'
    p += txt(W - 24, 28, tag, "l", "end")
    p += f'<path d="M6 14V6H14M{W - 14} 6H{W - 6}V14M6 {H - 14}V{H - 6}H14M{W - 14} {H - 6}H{W - 6}V{H - 14}" fill="none" stroke="{th["primary"]}" opacity=".8"/>'
    p += _scanner(th, W, H - 3, 160, 7, 12)
    return p + "</svg>"


# --------------------------------------------------------------------------- chips

def chip_svg(th, label, value):
    fs, ls = 10, 2.4
    w1 = text_w(label, fs, ls) + 26
    w2 = text_w(value, fs, ls) + 26
    W, H = round(w1 + w2), 30
    p = open_svg(W, H, th, f"{label} {value}")
    p += f'<rect x=".5" y=".5" width="{w1:.1f}" height="{H - 1}" rx="3" fill="{th["panel2"]}" stroke="{th["line"]}"/>'
    p += f'<rect x="{w1:.1f}" y=".5" width="{w2:.1f}" height="{H - 1}" rx="3" fill="{th["primary"]}"/>'
    p += f'<text x="{w1 / 2:.1f}" y="19" text-anchor="middle" font-size="{fs}" letter-spacing="{ls}" fill="{th["dim"]}">{esc(label)}</text>'
    p += f'<text x="{w1 + w2 / 2:.1f}" y="19" text-anchor="middle" font-size="{fs}" font-weight="700" letter-spacing="{ls}" fill="{th["bg"]}">{esc(value)}</text>'
    return p + "</svg>"


# --------------------------------------------------------------------------- stack

def stack_svg(cfg, th):
    groups = cfg.get("stack", [])
    W, PAD = 1000, 28
    tile_w, tile_h, pitch, gap = 74, 70, 82, 34
    rows, row, x = [], [], PAD
    for g in groups:
        gw = len(g["items"]) * pitch - (pitch - tile_w)
        if row and x + gw > W - PAD:
            rows.append(row)
            row, x = [], PAD
        row.append((x, g, gw))
        x += gw + gap
    if row:
        rows.append(row)
    row_h = 24 + tile_h + 22
    H = PAD + len(rows) * row_h
    p = open_svg(W, H, th, "Technology stack", defs=_sg(th))
    p += backdrop(W, H, th, rx=10) + brackets(W, H, th, m=8, s=16, sw=1.4)
    idx = 0
    for ri, row in enumerate(rows):
        y0 = 30 + ri * row_h
        for gx, g, gw in row:
            p += txt(gx, y0, g["title"], "l") + f'<path d="M{gx + text_w(g["title"], 9, 1.8) + 8:.0f} {y0 - 3}H{gx + gw}" stroke="{th["line"]}"/>'
            for k, it in enumerate(g["items"]):
                idx += 1
                tx, ty = gx + k * pitch, y0 + 14
                p += f'<g class="rise" style="animation-delay:{idx * 0.05:.2f}s">'
                p += f'<rect x="{tx}" y="{ty}" width="{tile_w}" height="{tile_h}" rx="8" fill="{th["panel2"]}" stroke="{th["line"]}"/>'
                p += f'<rect x="{tx + 29}" y="{ty}" width="16" height="2" fill="{th["primary"]}"/>'
                p += txt(tx + 7, ty + 13, f"{idx:02d}", "s", extra='style="font-size:7px"')
                p += f'<text x="{tx + tile_w / 2}" y="{ty + 39}" text-anchor="middle" font-size="22" font-weight="700" fill="url(#tg)">{esc(it.get("abbr", it["name"][:2]))}</text>'
                p += txt(tx + tile_w / 2, ty + tile_h - 9, it["name"], "s", "middle", 'style="font-size:8px;letter-spacing:1px"')
                p += "</g>"
    return p + "</svg>"


# --------------------------------------------------------------------------- project cards

def card_svg(cfg, th, i, proj):
    W, H = 320, 218
    inner = W - 36
    p = open_svg(W, H, th, f"Project {proj['name']}", defs=_sg(th))
    p += backdrop(W, H, th, rx=10, grid=False) + brackets(W, H, th, m=7, s=13, sw=1.3)
    p += txt(18, 28, f"FILE {i:02d}  //  {proj.get('kind', 'PROJECT').upper()[:18]}", "l")
    status = proj.get("status", "ACTIVE").upper()
    live = status in ("ACTIVE", "LIVE", "STABLE", "SHIPPED")
    col = th["primary"] if live else th["dim"]
    p += txt(W - 32, 28, status, "l", "end")
    p += f'<circle cx="{W - 22}" cy="25" r="3" fill="{col}">' + (
        '<animate attributeName="opacity" values="1;.25;1" dur="1.8s" repeatCount="indefinite"/>' if live else ""
    ) + "</circle>"
    name = proj["name"]
    disp = name.upper()
    if heading_width(disp, th, 22.0) is None:
        disp = name
        fs = min(22, inner / (len(name) * CHAR))
    else:
        fs = 22.0
        while fs > 10 and heading_width(disp, th, fs) > inner:
            fs -= 0.5
    p += heading(18, 66, disp, th, fs, fill="url(#tg)")
    for k, line in enumerate(wrap(proj.get("desc", ""), int(inner / (11.5 * CHAR + 0.1)), 3)):
        p += f'<text x="18" y="{94 + k * 17}" font-size="11.5" class="t" opacity=".82">{esc(line)}</text>'
    tx = 18
    for tag in proj.get("tags", [])[:5]:
        w = text_w(tag.upper(), 8.5, 1) + 14
        if tx + w > W - 18:
            break
        p += f'<rect x="{tx}" y="158" width="{w:.0f}" height="18" rx="3" fill="none" stroke="{th["line"]}"/>'
        p += f'<text x="{tx + w / 2:.1f}" y="170" text-anchor="middle" font-size="8.5" letter-spacing="1" fill="{th["primary"]}">{esc(tag.upper())}</text>'
        tx += w + 6
    p += f'<path d="M18 190H{W - 18}" stroke="{th["line"]}" stroke-dasharray="2 4"/>'
    p += txt(18, 207, proj.get("cta", "OPEN REPOSITORY  ▸"), "l", extra=f'style="fill:{th["primary"]}"')
    if proj.get("meta"):
        p += txt(W - 18, 207, proj["meta"], "s", "end")
    p += _scanner(th, W, 2, 90, 5, 8)
    return p + "</svg>"


# --------------------------------------------------------------------------- footer

def footer_svg(cfg, th):
    W, H = 1000, 58
    f = cfg.get("footer", {})
    p = open_svg(W, H, th, "End of transmission", defs=_sg(th))
    p += backdrop(W, H, th, rx=8, grid=False) + brackets(W, H, th, m=6, s=12, sw=1.3)
    p += txt(30, 34, f.get("left", "//  END OF TRANSMISSION"), "l")
    p += txt(W - 30, 34, f.get("right", "CHANNEL OPEN"), "l", "end")
    lx = 30 + text_w(f.get("left", "//  END OF TRANSMISSION"), 9, 1.8) + 20
    rx = W - 30 - text_w(f.get("right", "CHANNEL OPEN"), 9, 1.8) - 20
    p += f'<path d="M{lx:.0f} 30H{rx:.0f}" stroke="{th["line"]}" stroke-dasharray="1 5"/>'
    p += (
        f'<circle cx="{lx:.0f}" cy="30" r="2.6" fill="{th["primary"]}" filter="url(#glow)">'
        f'<animate attributeName="cx" values="{lx:.0f};{rx:.0f};{lx:.0f}" dur="7s" repeatCount="indefinite"/></circle>'
    )
    return p + "</svg>"
