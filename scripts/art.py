"""Draws the hero and the project cards. Run by hand after a change: python scripts/art.py (needs Pillow)."""
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

from svg import AMBER, CYAN, DIM, INK, LILAC, PINK, block, row, svg, timeline

ROOT = Path(__file__).parent
OUT = ROOT.parent / "assets"
random.seed(7)


# ---------- portrait: frames of the 3D character from the portfolio, turned into text ----------
TONES = [(0.17, "%", "#332953"), (0.33, "%", "#4a3d78"), (0.47, "=", "#6b57ad"), (0.58, "+", "#8f79e0"), (0.67, "*", "#ab96f7"), (0.755, "#", "#c9baff"), (9, "@", "#ece6ff")]


def portrait(i, cols, rows):
    """Text layers, one per tone. Dark areas keep solid characters, so black hair still shows on black."""
    im = Image.open(ROOT / f"frames/{i}.png").convert("RGBA")
    alpha = im.getchannel("A")
    im = im.convert("RGB").filter(ImageFilter.UnsharpMask(3, 160, 0))  # brows, eyes and beard must survive the shrink
    im.putalpha(alpha)
    im = im.resize((cols, rows), Image.LANCZOS)
    layers = {c: [[" "] * cols for _ in range(rows)] for c in [PINK] + [t[2] for t in TONES]}
    for y in range(rows):
        fade = min(1, (rows - y) / (rows * 0.2))  # the shoulders dissolve
        for x in range(cols):
            r, g, b, a = im.getpixel((x, y))
            if a < 110 or random.random() > fade * 1.25:
                continue
            lum = (0.3 * r + 0.59 * g + 0.11 * b) / 255 * (0.55 + 0.45 * fade)
            ch, colour = next((c, f) for top, c, f in TONES if lum < top)
            layers[PINK if lum > 0.38 and (r - g) / r > 0.4 else colour][y][x] = ch
    return {c: ["".join(r) for r in rs] for c, rs in layers.items()}


def head_turn(x, y, cols, rows, cell, line):
    n, step, hold = 9, 0.09, 1.5
    order = list(range(n)) + list(range(n - 2, 0, -1))
    spans, t = {i: [] for i in range(n)}, 0
    for i in order:
        d = hold if i in (0, 4, n - 1) else step
        spans[i].append((t, t + d))
        t += d
    css, body = "", ""
    for i in range(n):
        layers = "".join(block(rs, x, y, cell, line, c) for c, rs in portrait(i, cols, rows).items())
        css += timeline(f"p{i}", spans[i], t)
        rest = " rest" if i == 4 else ""
        body += f'<g class="p{i}{rest}">{layers}</g>'
    return css, f'<g font-size="{cell / 0.6:.2f}">{body}</g>'


# ---------- name: big letters made of characters, decoded out of noise ----------
def letters(word, cols, rows):
    k = 10
    font = ImageFont.truetype("C:/Windows/Fonts/ariblk.ttf", 200)
    l, t, r, b = font.getbbox(word)
    im = Image.new("L", (r - l, b - t))
    ImageDraw.Draw(im).text((-l, -t), word, 255, font)
    im = im.resize((cols * k, rows * k)).resize((cols, rows), Image.BOX)
    return ["".join(" " if (v := im.getpixel((x, y))) < 70 else "#" if v > 150 else "+" for x in range(cols)) for y in range(rows)]


def name(x, y, cols, rows, cell, line, gap):
    art = letters("SHOAIB", cols, rows) + [""] * gap + letters("AHMED", cols, rows)
    total, steps, d = 13.86, 9, 0.09
    css = timeline("n9", [(steps * d, total)], total)
    body = f'<g class="n9 rest">{block(art, x, y, cell, line, INK)}</g>'
    for s in range(steps):
        keep = s / steps
        noise = [
            "".join(
                c if c != " " and random.random() < keep
                else random.choice("01<>/\\{}[]=+*;:$") if random.random() < (0.75 if c != " " else 0.16 * (1 - keep))
                else " "
                for c in r.ljust(cols)
            )
            for r in art
        ]
        css += timeline(f"n{s}", [(s * d, (s + 1) * d)], total)
        body += f'<g class="n{s}">{block(noise, x, y, cell, line, CYAN if s % 2 else LILAC)}</g>'
    return css, f'<g font-size="{cell / 0.6:.2f}">{body}</g>'


FACTS = [
    ("role", "AI & Full-Stack Developer"),
    ("builds", "AI agents, voice, WhatsApp"),
    ("ships", "SaaS and CRM platforms"),
    ("stack", "Node.js  React  Python"),
    ("keeps up", "Linux and Google Cloud"),
]


def facts(x, y, size, line):
    cell = size * 0.6
    out, css = "", "@keyframes in{from{opacity:0}}@keyframes blink{50%{opacity:0}}.c{animation:blink 1.1s step-end infinite}"
    for i, (k, v) in enumerate(FACTS):
        css += f".f{i}{{animation:in .01s {0.9 + i * 0.22:.2f}s both}}"
        out += f'<g class="f{i}">{row(k, x, y + i * line, cell, LILAC)}{row(v, x + 10 * cell, y + i * line, cell, INK)}</g>'
    yy = y + len(FACTS) * line
    out += row(">", x, yy, cell, CYAN) + f'<rect class="c" x="{x + 2 * cell:.1f}" y="{yy - size * 0.82:.1f}" width="{cell:.1f}" height="{size}" fill="{CYAN}"/>'
    return css, f'<g font-size="{size}">{out}</g>'


ALT = "Shoaib Ahmed, AI and Full-Stack Developer. An ASCII portrait of a 3D character turns its head."


def hero():
    c1, b1 = head_turn(20, 24, 204, 99, 2.0, 3.4)
    c2, b2 = name(448, 48, 78, 11, 4.8, 7.4, 1)
    c3, b3 = facts(448, 247, 15.5, 23)
    (OUT / "hero.svg").write_text(svg(850, 384, ALT, b1 + b2 + b3, c1 + c2 + c3), "utf8")
    c1, b1 = head_turn(20, 24, 190, 92, 2.0, 3.4)
    c2, b2 = name(28, 342, 76, 11, 4.8, 7.4, 1)
    c3, b3 = facts(28, 546, 16, 25)
    (OUT / "hero-mobile.svg").write_text(svg(420, 694, ALT, b1 + b2 + b3, c1 + c2 + c3), "utf8")


# ---------- project cards ----------
W, H, C, L = 410, 236, 7.2, 16  # 12px text


def card(file, title, tag, line1, line2, scene, css=""):
    head = (
        f'<g font-size="19" font-weight="700">{row(title, 22, 176, 11.4, INK)}</g>'
        f'<g font-size="12">{"".join(f"<text x=\"{W - 22}\" y=\"175\" text-anchor=\"end\" fill=\"{CYAN}\">{tag}</text>")}</g>'
        f'<g font-size="13.5">{row(line1, 22, 198, 8.1, DIM)}{row(line2, 22, 216, 8.1, DIM)}</g>'
    )
    body = f'<g font-size="12">{scene}</g><path d="M22 148H{W - 22}" stroke="#2c2433"/>{head}'
    (OUT / f"{file}.svg").write_text(svg(W, H, f"{title}: {line1} {line2}", body, css), "utf8")


def runqora():
    css, s = "@keyframes on{from{fill:#4a4152}}@keyframes pulse{50%{opacity:.35}}", row("$ runqora start", 22, 34, C, INK)
    for i, n in enumerate(["apache", "php", "mariadb"]):
        y = 60 + i * 20
        s += row(n + " " + "." * (30 - len(n)), 22, y, C, DIM)
        for k in range(10):
            css += f".r{i}{k}{{animation:on .01s {0.4 + i * 0.7 + k * 0.06:.2f}s both}}"
            s += row("#", 260 + k * C, y, C, LILAC, f' class="r{i}{k}"')
        css += f".u{i}{{animation:in .01s {1.05 + i * 0.7:.2f}s both,pulse 2.4s {3 + i * 0.5}s ease-in-out infinite}}"
        s += row("up", 350, y, C, CYAN, f' class="u{i}"')
    s += row("ready. open localhost", 22, 126, C, INK, ' class="z"') + f'<rect class="c" x="{22 + 22 * C}" y="116" width="7" height="12" fill="{CYAN}"/>'
    css += "@keyframes in{from{opacity:0}}@keyframes blink{50%{opacity:0}}.c{animation:blink 1.1s step-end infinite}.z{animation:in .01s 2.6s both}"
    card("runqora", "Runqora", "Rust", "Apache, PHP and MariaDB for your", "PC, run from one clean window.", s, css)


def nlp():
    total, s, css = 9, "", ""
    for j, (q, a) in enumerate([("draw a logo for my cafe", "image"), ("read this out loud", "audio"), ("fix the bug in app.py", "code")]):
        b = j * 3
        for k in range(1, len(q) + 1):
            css += timeline(f"q{j}x{k}", [(b + k * 0.045, b + (3 if k == len(q) else (k + 1) * 0.045))], total)
            rest = " rest" if j == 0 and k == len(q) else ""
            s += f'<g class="q{j}x{k}{rest}">{row("> " + q[:k], 22, 34, C, INK)}</g>'
        css += timeline(f"m{j}", [(b + 1.3, b + 3)], total)
        out = {"image": ["  /\\_/\\   ( (", " ( o.o )   ) )", "  > ^ <  c[__]"], "audio": ["   |  |     |  |", " |||||||.|||||||||.|", "   |  |     |  |"], "code": ["- if x = 1:", "+ if x == 1:", "  1 test passed"]}[a]
        s += f'<g class="m{j}{" rest" if j == 0 else ""}">{block(out, 150, 88, C, L, [PINK, AMBER, LILAC][j])}{row(a, 22, 104, C, CYAN)}{row("------>", 72, 104, C, DIM)}</g>'
    s += row("any model  /  your own key", 22, 58, C, DIM)
    card("shoaibnlp", "ShoaibNLP", "JavaScript", "One AI agent for any model: chat,", "tools, image, audio, video and 3D.", s, css)


def donut():
    n, cols, rows = 40, 44, 15
    s = css = ""
    for f in range(n):
        A, B = 2 * math.pi * f / n, 2 * math.pi * f / n
        z, o = [0.0] * (cols * rows), [" "] * (cols * rows)
        for ti in range(0, 628, 9):
            for pi in range(0, 628, 3):
                t, p = ti / 100, pi / 100
                ct, st, cp, sp, ca, sa, cb, sb = math.cos(t), math.sin(t), math.cos(p), math.sin(p), math.cos(A), math.sin(A), math.cos(B), math.sin(B)
                h = ct + 2
                D = 1 / (sp * h * sa + st * ca + 5)
                q = sp * h * ca - st * sa
                x, y = int(cols / 2 + 24 * D * (cp * h * cb - q * sb)), int(rows / 2 + 10 * D * (cp * h * sb + q * cb))
                N = int(8 * ((st * sa - sp * ct * ca) * cb - sp * ct * sa - st * ca - cp * ct * sb))
                if 0 <= x < cols and 0 <= y < rows and D > z[x + y * cols]:
                    z[x + y * cols], o[x + y * cols] = D, ".,-~:;=!*#$@"[max(N, 0)]
        art = ["".join(o[r * cols:(r + 1) * cols]) for r in range(rows)]
        css += timeline(f"d{f}", [(f * 0.09, (f + 1) * 0.09)], n * 0.09)
        s += f'<g class="d{f}{" rest" if f == 4 else ""}">{block(art, 73, 22, 6, 8.6, "url(#g)")}</g>'
    card("portfolio", "3D Portfolio", "TypeScript", "A site with a 3D character that", "watches your cursor. Three.js, GSAP.", f'<g font-size="10">{s}</g>', css)


def odoo():
    box = lambda t: ["+" + "-" * 12 + "+", "|" + " " * 12 + "|", "|" + t.center(12) + "|", "|" + " " * 12 + "|", "+" + "-" * 12 + "+"]
    s = block(box("Odoo"), 22, 48, C, 15, LILAC) + block(box("RealEstate"), 287, 48, C, 15, CYAN)
    css = "@keyframes go{0%{transform:translateX(0);opacity:0}12%,88%{opacity:1}to{transform:translateX(134px);opacity:0}}"
    for i, (w, y) in enumerate([("contacts", 64), ("leads", 80), ("contacts", 96)]):
        css += f".k{i}{{animation:go 2.7s {i * 0.9}s linear infinite both}}"
        s += row("." * 19, 130, y, C, "#3a3142") + row("[" + w[:4] + "]", 126, y, C, [PINK, AMBER, PINK][i], f' class="k{i}"')
    s += row("pairing code accepted. sync is on.", 22, 134, C, DIM)
    card("odoo", "Odoo Connector", "Python", "Links Odoo to RealEstateApp with", "one pairing code. Free, LGPL-3.", s, css)


def lovable():
    css, s = "@keyframes v{0%,to{transform:scaleY(.15)}50%{transform:scaleY(1)}}.b{transform-box:fill-box;transform-origin:center;animation:v 1.1s ease-in-out infinite}", ""
    for i in range(46):
        h = 14 + 44 * abs(math.sin(i * 0.33)) * (0.55 + 0.45 * math.cos(i * 1.7))
        n = max(1, round(h / 6))
        col = "".join(f'<tspan x="{26 + i * 7.9:.1f}" dy="{0 if k == 0 else 6}">=</tspan>' for k in range(n))
        s += f'<text class="b" style="animation-delay:-{(i * 0.137) % 1.1:.2f}s" y="{72 - n * 3 + 8:.1f}" fill="url(#g)">{col}</text>'
    s += row("listening", 22, 134, C, DIM) + row('"add a dark mode toggle"', 216, 134, C, INK)
    card("lovable", "Lovable Pro", "JavaScript", "Chrome extension: talk to Lovable.dev,", "polish prompts, sync projects.", s, css)


def muse():
    pairs = [("utilize", "use"), ("in order to", "to"), ("facilitate", "help"), ("commence", "start"), ("a myriad of", "many")]
    s, css = row("before", 22, 32, C, DIM) + row("after", 250, 32, C, DIM), "@keyframes st{from{stroke-dashoffset:110}}@keyframes in{from{opacity:0}}"
    for i, (a, b) in enumerate(pairs):
        y = 56 + i * 19
        w = len(a) * C
        s += row(a, 22, y, C, DIM) + f'<path class="s{i}" d="M20 {y - 4}h{w + 4:.0f}" stroke="{PINK}" stroke-width="1.6" stroke-dasharray="110"/>'
        s += f'<g class="w{i}">{row("-" * (26 - len(a)) + ">", 22 + w + 10, y, C, "#3a3142")}{row(b, 250, y, C, CYAN)}</g>'
        css += f".s{i}{{animation:st .35s {0.5 + i * 0.5:.1f}s both}}.w{i}{{animation:in .01s {0.85 + i * 0.5:.2f}s both}}"
    card("textmuse", "TextMuse", "JavaScript", "Turns stiff writing into natural", "writing. In your browser, offline.", s, css)


if __name__ == "__main__":
    for draw in (hero, runqora, nlp, donut, odoo, lovable, muse):
        draw()
    for f in sorted(OUT.glob("*.svg")):
        print(f"{f.name:20}{f.stat().st_size // 1024:5} KB")
