"""Small helpers shared by every renderer."""
from xml.sax.saxutils import escape as _esc

FONT = (
    "ui-monospace,SFMono-Regular,'SF Mono','JetBrains Mono',Menlo,Consolas,"
    "'DejaVu Sans Mono','Liberation Mono',monospace"
)
CHAR = 0.602  # advance width of a monospace glyph, in em


def esc(value) -> str:
    return _esc(str(value), {'"': "&quot;"})


def tpl(text: str, **kw) -> str:
    """Replace @@KEY@@ tokens (keeps CSS braces readable)."""
    for key, val in kw.items():
        text = text.replace(f"@@{key}@@", str(val))
    return text


def fmt_int(n) -> str:
    return f"{int(n):,}"


def text_w(s: str, size: float, ls: float = 0.0) -> float:
    return len(s) * (size * CHAR + ls)


def wrap(text: str, width: int, max_lines: int) -> list:
    words = str(text).split()
    lines, cur = [], ""
    for w in words:
        if len(cur) + len(w) + (1 if cur else 0) <= width:
            cur = f"{cur} {w}" if cur else w
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    if len(lines) > max_lines:
        lines = lines[:max_lines]
        lines[-1] = lines[-1][: max(1, width - 1)].rstrip() + "…"
    return lines
