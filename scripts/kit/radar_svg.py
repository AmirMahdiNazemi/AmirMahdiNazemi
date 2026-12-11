"""The dynamic centrepiece: an animated polar contribution radar ("Chrono Radar")."""
import math
from datetime import date, timedelta

from .data import WEEKDAYS, MONTHS, sunday_index
from .heading import heading, heading_width
from .svgbase import backdrop, brackets, open_svg, txt
from .util import CHAR, esc, fmt_int, text_w

PERIOD = 14  # seconds per sweep; cell flashes are synced to it


def polar(cx, cy, r, deg):
    a = math.radians(deg)
    return cx + r * math.sin(a), cy - r * math.cos(a)


def sector(cx, cy, r0, r1, a0, a1):
    x0, y0 = polar(cx, cy, r1, a0)
    x1, y1 = polar(cx, cy, r1, a1)
    x2, y2 = polar(cx, cy, r0, a1)
    x3, y3 = polar(cx, cy, r0, a0)
    big = 1 if (a1 - a0) > 180 else 0
    return (
        f"M{x0:.1f} {y0:.1f}A{r1:.1f} {r1:.1f} 0 {big} 1 {x1:.1f} {y1:.1f}"
        f"L{x2:.1f} {y2:.1f}A{r0:.1f} {r0:.1f} 0 {big} 0 {x3:.1f} {y3:.1f}Z"
    )


RADAR_CSS = """
.f{fill:@HI;opacity:0;animation:fl @Ps linear infinite}
@keyframes fl{0%{opacity:0}.6%{opacity:.9}15%{opacity:0}100%{opacity:0}}
.pk{animation:pk 2.2s ease-in-out infinite}
@keyframes pk{50%{opacity:.25}}
.v{font-size:26px;font-weight:700;fill:@TEXT}
.u{font-size:10px;letter-spacing:1.5px;fill:@PRIMARY}
.n{font-size:12px;font-weight:700;fill:@TEXT}
.m{font-size:9px;letter-spacing:1.6px;fill:@DIM}
.ttl{font-size:10px;letter-spacing:3.4px;fill:@TEXT}
"""


def render_radar(rep: dict, cfg: dict, th: dict) -> str:
    rc = cfg.get("radar", {})
    W, H = 1000, 560
    cx, cy = 262, 292
    R0, R = 86.0, 198.0
    ring_t = (R - R0) / 7
    START, SPAN = 6.0, 348.0

    counts = {date.fromisoformat(k): v for k, v in rep["counts"].items()}
    today = date.fromisoformat(rep["today"])
    first = min(counts)
    start_sun = first - timedelta(days=sunday_index(first))
    nweeks = (today - start_sun).days // 7 + 1
    step = SPAN / nweeks
    t1, t2, t3 = rep["thresholds"]

    def lvl(v):
        if v <= 0:
            return 0
        return 1 if v <= t1 else 2 if v <= t2 else 3 if v <= t3 else 4

    css = (
        RADAR_CSS.replace("@HI", th["hi"]).replace("@TEXT", th["text"])
        .replace("@PRIMARY", th["primary"]).replace("@DIM", th["dim"]).replace("@P", str(PERIOD))
    )
    p = open_svg(W, H, th, rc.get("alt", "Contribution radar"), css, glow=(cx, cy, 280))
    p += backdrop(W, H, th, glow=True) + brackets(W, H, th)

    # ---- title bar
    title = rc.get("title", "CHRONO RADAR") + "  //  " + rc.get("subtitle", "CONTRIBUTION ORBIT  //  LAST 12 MONTHS")
    p += txt(34, 28, title, "ttl")
    status = rc.get("status", "SWEEP ACTIVE")
    sx = 966 - text_w(status, 9, 1.6)
    p += txt(966, 28, status, "m", "end")
    p += (
        f'<circle cx="{sx - 12:.0f}" cy="25" r="3" fill="{th["primary"]}">'
        f'<animate attributeName="opacity" values="1;.2;1" dur="1.6s" repeatCount="indefinite"/></circle>'
    )
    p += f'<path d="M30 42H970" stroke="{th["line"]}" stroke-dasharray="2 5"/>'

    # ---- decorative rings
    p += f'<circle cx="{cx}" cy="{cy}" r="{R + 9}" fill="none" stroke="{th["line"]}"/>'
    p += f'<circle cx="{cx}" cy="{cy}" r="{R + 36}" fill="none" stroke="{th["line"]}" stroke-dasharray="1 7" opacity=".8"/>'
    p += f'<circle cx="{cx}" cy="{cy}" r="{R0 - 8}" fill="none" stroke="{th["line"]}"/>'

    # ---- cells
    cells, flashes = [], []
    peak_d = date.fromisoformat(rep["peak"]["date"])
    peak_path, today_xy = None, None
    d = start_sun
    while d <= today:
        if d >= first:
            idx = (d - start_sun).days
            wi, wd = idx // 7, idx % 7
            a0, a1 = START + wi * step + 0.3, START + (wi + 1) * step - 0.3
            r0, r1 = R0 + wd * ring_t + 0.8, R0 + (wd + 1) * ring_t - 0.8
            path = sector(cx, cy, r0, r1, a0, a1)
            lv = lvl(counts.get(d, 0))
            cells.append(f'<path class="c{lv}" d="{path}"/>')
            if lv:
                delay = ((a0 + a1) / 2) / 360 * PERIOD
                flashes.append(f'<path class="f" style="animation-delay:{delay:.2f}s" d="{path}"/>')
            if d == peak_d:
                peak_path = path
            if d == today:
                today_xy = polar(cx, cy, (r0 + r1) / 2, (a0 + a1) / 2)
        d += timedelta(days=1)
    p += "<g>" + "".join(cells) + "</g><g>" + "".join(flashes) + "</g>"
    if peak_path:
        p += f'<path class="pk" d="{peak_path}" fill="none" stroke="#fff" stroke-width="1.4"/>'
    if today_xy:
        x, y = today_xy
        p += (
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.6" fill="#fff"/>'
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3" fill="none" stroke="{th["accent"]}" stroke-width="1.4">'
            f'<animate attributeName="r" values="3;13;3" dur="2.4s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="1;0;1" dur="2.4s" repeatCount="indefinite"/></circle>'
        )

    # ---- weekday ring labels (in the gap at 12 o'clock)
    for i, ch in enumerate("SMTWTFS"):
        p += txt(cx, cy - (R0 + (i + 0.5) * ring_t) + 2.6, ch, "s", "middle", 'style="font-size:7.5px;letter-spacing:0"')

    # ---- month ticks + labels
    seen = set()
    d = first
    while d <= today:
        if d.day == 1 and (d.year, d.month) not in seen:
            seen.add((d.year, d.month))
            wi = (d - start_sun).days // 7
            a_edge = START + wi * step
            a_mid = START + (wi + 0.5) * step
            x1, y1 = polar(cx, cy, R + 10, a_edge)
            x2, y2 = polar(cx, cy, R + 16, a_edge)
            p += f'<path d="M{x1:.1f} {y1:.1f}L{x2:.1f} {y2:.1f}" stroke="{th["dim"]}"/>'
            lx, ly = polar(cx, cy, R + 27, a_mid)
            p += txt(lx, ly + 3, MONTHS[d.month - 1], "m", "middle")
        d += timedelta(days=1)

    # ---- sweep (rotating)
    K = 16
    trail = "".join(
        f'<path d="{sector(cx, cy, R0 - 4, R + 8, -(k + 1) * 2.6, -k * 2.6)}" fill="{th["primary"]}" '
        f'opacity="{0.34 * (1 - k / K) ** 1.6:.3f}"/>'
        for k in range(K)
    )
    p += (
        "<g>"
        f'<animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="360 {cx} {cy}" '
        f'dur="{PERIOD}s" repeatCount="indefinite"/>'
        f"{trail}"
        f'<line x1="{cx}" y1="{cy - (R0 - 4)}" x2="{cx}" y2="{cy - R - 12}" stroke="{th["primary"]}" '
        f'stroke-width="1.6" filter="url(#glow)"/>'
        f'<path d="M{cx} {cy - R - 14}l-4 -8h8z" fill="{th["primary"]}"/></g>'
    )

    # ---- centre read-out
    c = rep["center"]
    p += f'<circle cx="{cx}" cy="{cy}" r="{R0 - 15}" fill="{th["panel"]}" stroke="{th["line"]}"/>'
    p += (
        f'<circle cx="{cx}" cy="{cy}" r="{R0 - 17}" fill="none" stroke="{th["primary"]}" opacity=".4" '
        f'stroke-dasharray="2 6"><animateTransform attributeName="transform" type="rotate" '
        f'from="0 {cx} {cy}" to="360 {cx} {cy}" dur="60s" repeatCount="indefinite"/></circle>'
        f'<circle cx="{cx}" cy="{cy}" r="{R0 - 20}" fill="none" stroke="{th["secondary"]}" opacity=".7" '
        f'stroke-width="1.6" stroke-dasharray="46 400"><animateTransform attributeName="transform" '
        f'type="rotate" from="360 {cx} {cy}" to="0 {cx} {cy}" dur="22s" repeatCount="indefinite"/></circle>'
    )
    val = fmt_int(c["value"])
    size = 34.0
    while size > 14 and (heading_width(val, th, size) or 1e9) > 118:
        size -= 1
    if heading_width(val, th, size) is None:
        size = min(34, 112 / (len(val) * CHAR))
    p += txt(cx, cy - 22, c["top"], "m", "middle")
    p += heading(cx, cy + 10, val, th, size, anchor="middle", fill="url(#tg)", cls="in")
    p += txt(cx, cy + 27, c["label"], "m", "middle")
    p += txt(cx, cy + 39, c["sub"], "s", "middle", 'style="letter-spacing:.8px"')

    # ---- right panel: tiles
    X0, PW = 530, 430
    tw, th_, gap = 136, 62, 11
    for i, (label, value, unit, sub) in enumerate(rep["tiles"]):
        tx = X0 + (i % 3) * (tw + gap)
        ty = 62 + (i // 3) * (th_ + 10)
        p += f'<g class="rise" style="animation-delay:{0.1 + i * 0.08:.2f}s">'
        p += f'<rect x="{tx}" y="{ty}" width="{tw}" height="{th_}" rx="4" fill="{th["panel2"]}" stroke="{th["line"]}"/>'
        p += f'<rect x="{tx}" y="{ty + 8}" width="2.4" height="{th_ - 16}" fill="{th["primary"]}"/>'
        p += txt(tx + 12, ty + 17, label, "l")
        unit_w = (len(unit) * (10 * CHAR + 1.5) + 6) if unit else 0
        vs = min(26, (tw - 24 - unit_w) / (max(1, len(value)) * CHAR))
        p += f'<text x="{tx + 12}" y="{ty + 42}" class="v" style="font-size:{vs:.1f}px">{esc(value)}</text>'
        if unit:
            p += txt(tx + 12 + len(value) * vs * CHAR + 5, ty + 42, unit, "u")
        p += txt(tx + 12, ty + 55, sub, "s")
        p += "</g>"

    # ---- activity mix
    y = 216
    p += txt(X0, y, "ACTIVITY MIX", "l") + f'<path d="M{X0 + 100} {y - 3}H{X0 + PW}" stroke="{th["line"]}"/>'
    rows = rep["breakdown"]
    mx = max((v for _, v in rows), default=1) or 1
    pitch = 21 if len(rows) <= 4 else 18
    for i, (label, v) in enumerate(rows):
        ry = y + 20 + i * pitch
        col = th["palette"][i % len(th["palette"])]
        p += txt(X0, ry + 3, label, "m")
        p += f'<rect x="{X0 + 112}" y="{ry - 4}" width="262" height="7" rx="3.5" fill="{th["grid"]}"/>'
        wbar = max(4, 262 * v / mx)
        p += f'<rect class="bar" style="animation-delay:{0.2 + i * 0.12:.2f}s" x="{X0 + 112}" y="{ry - 4}" width="{wbar:.1f}" height="7" rx="3.5" fill="{col}"/>'
        p += f'<text x="{X0 + PW}" y="{ry + 4}" text-anchor="end" class="n">{fmt_int(v)}</text>'

    # ---- weekly pulse + 12-month wave
    y2 = 216 + 20 + len(rows) * pitch + 12
    p += txt(X0, y2, "WEEKLY PULSE", "l") + txt(X0 + 214, y2, "12-MONTH WAVE", "l")
    base = y2 + 66
    wk, wmax = rep["weekday"], max(rep["weekday"]) or 1
    for i in range(7):
        h = max(2, 46 * wk[i] / wmax)
        bx = X0 + i * 22
        col = th["accent"] if wk[i] == wmax else th["primary"]
        p += f'<rect class="col" style="animation-delay:{0.3 + i * 0.07:.2f}s" x="{bx}" y="{base - h:.1f}" width="14" height="{h:.1f}" rx="2" fill="{col}" opacity="{0.55 + 0.45 * wk[i] / wmax:.2f}"/>'
        p += txt(bx + 7, base + 12, "SMTWTFS"[i], "s", "middle")
    mo, mmax = rep["months"], max(v for _, v in rep["months"]) or 1
    for i, (name, v) in enumerate(mo):
        h = max(2, 46 * v / mmax)
        bx = X0 + 214 + i * 18
        col = th["accent"] if v == mmax else th["secondary"]
        p += f'<rect class="col" style="animation-delay:{0.4 + i * 0.05:.2f}s" x="{bx}" y="{base - h:.1f}" width="11" height="{h:.1f}" rx="2" fill="{col}" opacity="{0.5 + 0.5 * v / mmax:.2f}"/>'
        p += txt(bx + 5.5, base + 12, name[0], "s", "middle")

    # ---- languages
    y3 = base + 36
    langs = rep["languages"]
    if langs:
        p += txt(X0, y3, "LANGUAGE MIX", "l") + f'<path d="M{X0 + 104} {y3 - 3}H{X0 + PW}" stroke="{th["line"]}"/>'
        x = X0
        for i, (name, frac) in enumerate(langs):
            wseg = max(3, (PW - 3 * (len(langs) - 1)) * frac)
            p += f'<rect class="bar" style="animation-delay:{0.5 + i * 0.1:.2f}s" x="{x:.1f}" y="{y3 + 10}" width="{wseg:.1f}" height="7" rx="3" fill="{th["palette"][i % len(th["palette"])]}"/>'
            x += wseg + 3
        lx = X0
        for i, (name, frac) in enumerate(langs):
            label = f"{name[:11]} {round(frac * 100)}%"
            need = text_w(label, 9, 0.6) + 22
            if lx + need > X0 + PW + 4:
                break
            p += f'<rect x="{lx}" y="{y3 + 26}" width="7" height="7" rx="1.5" fill="{th["palette"][i % len(th["palette"])]}"/>'
            p += txt(lx + 12, y3 + 33, label, "m", extra='style="letter-spacing:.6px"')
            lx += need

    # ---- last 30 days
    y4 = y3 + 58
    last = rep["last30"]
    active = sum(1 for c in last if c > 0)
    p += txt(X0, y4, "ACTIVE DAYS  //  LAST 30", "l")
    for i, v in enumerate(last):
        cell = lvl(v)
        p += f'<rect class="in c{cell}" style="animation-delay:{0.6 + i * 0.03:.2f}s" x="{X0 + i * 13}" y="{y4 + 8}" width="10" height="10" rx="1.5"/>'
    p += f'<text x="{X0 + PW}" y="{y4 + 17}" text-anchor="end" class="n">{active}/30</text>'

    # ---- footer
    p += f'<path d="M30 {H - 30}H970" stroke="{th["line"]}" stroke-dasharray="2 5"/>'
    p += txt(34, H - 14, rep["meta"], "m")
    p += txt(966, H - 14, f"LAST SYNC {rep['synced']}", "s", "end")
    return p + "</svg>"
