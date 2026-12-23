"""Draws the last year of contributions as a city, one tower per week. Runs daily in GitHub Actions."""
import json
import os
import random
import urllib.request
from datetime import date
from pathlib import Path

from svg import AMBER, CYAN, DIM, INK, LILAC, PINK, row, svg

OUT = Path(__file__).parent.parent / "assets"
USER = "ShoaibAhmedSoomro"
FLOORS = 17


def fetch():
    q = '{user(login:"%s"){contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}}' % USER
    req = urllib.request.Request("https://api.github.com/graphql", json.dumps({"query": q}).encode(), {"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}"})
    with urllib.request.urlopen(req, timeout=30) as r:
        cal = json.load(r)["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    weeks = [(w["contributionDays"][0]["date"], sum(d["contributionCount"] for d in w["contributionDays"])) for w in cal["weeks"]]
    return cal["totalContributions"], weeks


def floors(n, top):
    """Square root scale, so one huge week does not flatten the rest. Any work at all gets a floor."""
    return 0 if n == 0 else max(1, round((n / top) ** 0.5 * FLOORS))


def draw(file, w, total, weeks, size):
    rnd = random.Random(3)
    cols = len(weeks) * 3
    cell = (w - 44) / cols
    line = cell * 1.75
    top_n = max(n for _, n in weeks) or 1
    ground = 58 + (FLOORS + 4) * line
    h = round(ground + line * 3 + size * 2 + 26)
    grid, lit = {}, []
    for i, (_, n) in enumerate(weeks):
        f = floors(n, top_n)
        x = i * 3
        for k in range(f):
            grid[x, k] = grid[x + 2, k] = "|"
            if rnd.random() < 0.62:
                lit.append((x + 1, k))
            else:
                grid[x + 1, k] = "."
        if f:
            for d in range(3):
                grid[x + d, f] = "_"
        if n == top_n:
            for k in (f + 1, f + 2):
                grid[x + 1, k] = "|"
            spire = (x + 1, f + 3)
    X = lambda c: 22 + c * cell
    Y = lambda k: ground - k * line
    art = "".join(row("".join(grid.get((c, k), " ") for c in range(cols)), 22, Y(k), cell, "url(#g)") for k in range(FLOORS + 4))
    windows = "".join(f'<text x="{X(c):.1f}" y="{Y(k):.1f}" fill="{AMBER}"{f" class=\"t{rnd.randrange(5)}\"" if rnd.random() < 0.4 else ""}>o</text>' for c, k in lit)
    stars = "".join(
        f'<text x="{rnd.uniform(24, w - 24):.0f}" y="{rnd.uniform(56, 56 + 9 * line):.0f}" fill="{DIM}" class="t{rnd.randrange(5)}">{rnd.choice(".+*")}</text>' for _ in range(w // 22)
    )
    # Hide stars behind towers by painting each tower's silhouette first.
    walls = "".join(f'<rect x="{X(i * 3):.1f}" y="{Y(floors(n, top_n) - 0.2):.1f}" width="{3 * cell:.1f}" height="{(floors(n, top_n)) * line:.1f}" fill="#120d16"/>' for i, (_, n) in enumerate(weeks) if n)
    water = "".join(f'<g class="w{k}">{row("".join(rnd.choice("~~- ") for _ in range(cols)), 22, ground + (k + 1.1) * line, cell, [LILAC, "#5b4a78"][k])}</g>' for k in range(2))
    beacon = f'<text x="{X(spire[0]):.1f}" y="{Y(spire[1]):.1f}" fill="{PINK}" class="t0">*</text>'
    best = max(weeks, key=lambda v: v[1])
    day = date.fromisoformat(best[0])
    head = row(f"{sum(n for _, n in weeks):,} contributions" + ("" if len(weeks) > 40 else " in 6 months"), 22, 36, size * 0.6, INK)
    y = h - 18
    cap = row("one tower = one week" if w > 600 else "1 tower = 1 week", 22, y, size * 0.54, DIM)
    cap += f'<text x="{w - 22}" y="{y}" text-anchor="end" fill="{DIM}">{"tallest: " if w > 600 else "top: "}{best[1]:,} (week of {day.day} {day:%b})</text>'
    css = "@keyframes tw{0%,60%,to{opacity:1}75%{opacity:.1}}" + "".join(f".t{i}{{animation:tw {3 + i * 1.3:.1f}s {i * 0.7:.1f}s step-end infinite}}" for i in range(5))
    css += "@keyframes dr{50%{transform:translateX(5px)}}.w0{animation:dr 4s ease-in-out infinite}.w1{animation:dr 5.5s ease-in-out infinite reverse}"
    body = f'<g font-size="{cell / 0.6:.2f}">{stars}{walls}{art}{windows}{water}{beacon}</g><g font-size="{size}">{head}</g><g font-size="{size * 0.9:.1f}">{cap}</g>'
    (OUT / file).write_text(svg(w, h, f"{total:,} contributions in the last year, drawn as an ASCII city. Each tower is one week.", body, css), "utf8")


if __name__ == "__main__":
    assert floors(0, 100) == 0 and floors(1, 10_000) == 1 and floors(100, 100) == FLOORS
    total, weeks = fetch()
    draw("skyline.svg", 850, total, weeks, 16)
    draw("skyline-mobile.svg", 420, total, weeks[-26:], 15)
    print(total, "contributions,", len(weeks), "weeks")
