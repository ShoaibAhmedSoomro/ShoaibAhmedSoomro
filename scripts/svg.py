"""Shared SVG helpers (standard library only, because the daily GitHub Action uses them)."""
from html import escape

BG, INK, DIM, LILAC, CYAN, PINK, AMBER = "#0b080c", "#eae5ec", "#8d8496", "#b388ff", "#4de1ff", "#ff7ac2", "#ffd479"
FONT = "ui-monospace,SFMono-Regular,Menlo,Consolas,'DejaVu Sans Mono',monospace"


def row(s, x, y, cell, fill="", extra=""):
    """One line of monospace text. textLength pins the grid, so any viewer's font lines up."""
    body = s.rstrip()
    lead = len(body) - len(body.lstrip())
    body = body.lstrip()
    if not body:
        return ""
    fit = f' textLength="{len(body) * cell:.1f}"' if len(body) > 1 else ""
    f = f' fill="{fill}"' if fill else ""
    return f'<text x="{x + lead * cell:.1f}" y="{y:.1f}"{fit}{f}{extra}>{escape(body, quote=False)}</text>'


def block(rows, x, y, cell, line, fill=""):
    return "".join(row(r, x, y + i * line, cell, fill) for i, r in enumerate(rows))


def timeline(name, spans, total):
    """Keyframes that show an element only during spans [(start, end)] seconds of a loop."""
    pts = {0: 0}
    for a, b in spans:
        pts[a] = 1
        if b < total:
            pts.setdefault(b, 0)
    pts[total] = pts[0]
    ks = "".join(f"{t / total * 100:.3f}%{{visibility:{'visible' if v else 'hidden'}}}" for t, v in sorted(pts.items()))
    return f"@keyframes {name}{{{ks}}}.{name}{{visibility:hidden;animation:{name} {total:.2f}s step-end infinite}}"


def svg(w, h, title, body, css="", defs=""):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" '
        f'aria-label="{escape(title)}" xml:space="preserve"><title>{escape(title)}</title><defs>{defs}'
        f'<linearGradient id="g" x1="0" y1="0" x2="{w}" y2="{h}" gradientUnits="userSpaceOnUse">'
        f'<stop stop-color="{LILAC}"/><stop offset="1" stop-color="{CYAN}"/></linearGradient></defs>'
        f"<style>text{{font-family:{FONT};white-space:pre}}{css}"
        "@media (prefers-reduced-motion:reduce){*{animation:none!important}.rest{visibility:visible!important}}</style>"
        f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="14" fill="{BG}" stroke="#2c2433"/>{body}</svg>'
    )
