"""My year on GitHub as a crocheted blanket, one stitch a day. .github/workflows/dailies.yml redraws it every night.

Usage: python3 assets/year.py <calendar.json> <out.svg>, where calendar.json is GitHub's contributionCalendar reply.
The paper and the doll behind it are a picture made by the website (src/paper/pictures.ts there); the blanket and the words are drawn here.
"""
import base64
import datetime
import json
import pathlib
import statistics
import sys

HERE = pathlib.Path(__file__).parent
INK, CREAM, GREEN, TOMATO = "#211d18", "#fbf7ec", "#3f9d68", "#ee4a2c"
LEVELS = ["#f3ead6", "#fbc4e2", "#f27dbd", TOMATO, "#8f1f14"]  # quiet to busy
W, H, LEFT, RIGHT, TOP, ROW = 1280, 510, 52, 1228, 214, 21


def streaks(counts):
    """(current, longest, total). A quiet today does not end the current streak: the day is not over yet."""
    best = run = 0
    for n in counts:
        run = run + 1 if n else 0
        best = max(best, run)
    done = counts if counts[-1] else counts[:-1]
    current = next((i for i, n in enumerate(reversed(done)) if not n), len(done))
    return current, best, sum(counts)


assert streaks([1, 1, 0, 2, 3]) == (2, 2, 7) and streaks([3, 1, 0]) == (2, 2, 4) and streaks([0, 0]) == (0, 0, 0)


def days_of(n):
    return f"{n} day" if n == 1 else f"{n} days"


def embedded(name, kind):
    return f"data:{kind};base64,{base64.b64encode((HERE / name).read_bytes()).decode()}"


def stitch(name, colour, w):
    """One crochet stitch: two fat strands leaning into a V, lit from the upper left. It hangs a little into the row below."""
    m = w / 2
    strand = f"M{m:.2f} 26C{m - 6:.2f} 23 -.6 14 .1 5.5C.5 .5 {m - 4:.2f} -1 {m - 1.6:.2f} 3.200C{m + .2:.2f} 8 {m + .5:.2f} 16 {m:.2f} 26Z"
    half = (f'<path d="{strand}" fill="{colour}" stroke="{INK}" stroke-opacity=".34" stroke-width=".9"/>'
            f'<path d="M3 5.500Q5 13 {m - 2:.2f} 19" fill="none" stroke="#fff" stroke-opacity=".38" stroke-width="1.5" stroke-linecap="round"/>'
            f'<path d="M6.500 6Q{m - 1:.2f} 12 {m - 1:.2f} 19" fill="none" stroke="{INK}" stroke-opacity=".16" stroke-width="1.3" stroke-linecap="round"/>')
    return f'<g id="{name}">{half}<g transform="matrix(-1 0 0 1 {w:.2f} 0)">{half}</g></g>'


def blanket(days):
    """days: (date, count) pairs, oldest first, ending today."""
    counts = [n for _, n in days]
    current, best, total = streaks(counts)
    busy = [n for n in counts if n]
    cuts = statistics.quantiles(busy, n=4) if len(busy) > 1 else [0, 0, 0]  # four busy levels, split by quartile
    weekday = lambda day: (day.weekday() + 1) % 7  # sunday on top, like GitHub
    first = weekday(days[0][0])
    cols = (first + len(days) - 1) // 7 + 1
    w = (RIGHT - LEFT) / (cols + 2)  # and one stitch of border on each side

    cells = {(c, r): "edge" for c in range(cols + 2) for r in range(9) if c in (0, cols + 1) or r in (0, 8)}
    months, labelled = [], -9
    for i, (day, n) in enumerate(days):
        col, row = (first + i) // 7, (first + i) % 7
        cells[col + 1, row + 1] = f"s{1 + sum(n > q for q in cuts) if n else 0}"
        if day.day == 1 and col - labelled >= 3 and col < cols - 1:
            labelled = col
            months.append(f'<text x="{LEFT + (col + 1) * w:.1f}" y="447" class="small">{day.strftime("%b")}</text>')
    knit = "".join(f'<use href="#{cells[c, r]}" x="{LEFT + c * w:.2f}" y="{TOP + r * ROW}"/>' for r in range(9) for c in range(cols + 2) if (c, r) in cells)

    bottom = TOP + 9 * ROW
    fringe = "".join(f'<path d="M{x} {TOP + 12 + k * 13}q{s * 13} {(-3, 4, 1)[k % 3]} {s * (25 + (k * 7) % 6)} {(3, -2, 5, 0)[k % 4]}" stroke="{GREEN}" stroke-width="5" stroke-linecap="round" fill="none"/>'
                     for x, s in ((LEFT + 4, -1), (RIGHT - 4, 1)) for k in range(14))
    # the working yarn hangs from the last column and runs to the ball
    sx, bx, by = LEFT + (cols + .5) * w, 1096, 480
    yarn = f'<path d="M{sx:.1f} {bottom - 14}C{sx + 14:.1f} {bottom + 62} {bx + 80} {by + 34} {bx + 16} {by + 12}" fill="none" stroke="{TOMATO}" stroke-width="5" stroke-linecap="round"/>'
    wound = "".join(f'<path d="M{bx - 26} {by + o}Q{bx} {by + o - 13} {bx + 26} {by + o}" transform="rotate({a} {bx} {by})"/>' for a in (-38, 34) for o in (-13, -4, 5, 14, 23))
    ball = (f'<g filter="url(#lies)"><clipPath id="round"><circle cx="{bx}" cy="{by}" r="25"/></clipPath><circle cx="{bx}" cy="{by}" r="25" fill="{TOMATO}"/>'
            f'<g clip-path="url(#round)" fill="none" stroke="{INK}" stroke-opacity=".3" stroke-width="2">{wound}</g>'
            f'<path d="M{bx - 17} {by - 10}Q{bx - 9} {by - 20} {bx + 3} {by - 20}" fill="none" stroke="#fff" stroke-opacity=".5" stroke-width="3" stroke-linecap="round"/></g>')
    legend = '<text x="52" y="488" class="small">Quiet</text>' + "".join(f'<use href="#s{i}" x="{116 + i * (w + 2):.1f}" y="466"/>' for i in range(5)) + f'<text x="{124 + 5 * (w + 2):.1f}" y="488" class="small">Busy</text>'

    said = f"{total:,} contributions in the last year. {days_of(current)} in a row right now, {days_of(best)} at best."
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="A crocheted blanket of the last year, one stitch a day. {said}"><style>'
            f'@font-face{{font-family:Big;font-weight:500 800;src:url({embedded("fonts/bricolage-grotesque.woff2", "font/woff2")}) format("woff2")}}'
            f'@font-face{{font-family:Read;font-weight:400 800;src:url({embedded("fonts/figtree.woff2", "font/woff2")}) format("woff2")}}'
            f'text{{fill:{CREAM};font-family:Read,sans-serif;font-weight:600}}.big{{font:800 104px Big,sans-serif;letter-spacing:-1px}}.mid{{font-size:30px}}.small{{font-size:22px}}</style><defs>'
            + "".join(stitch(f"s{i}", c, w) for i, c in enumerate(LEVELS)) + stitch("edge", GREEN, w)
            + '<filter id="lies" x="-5%" y="-10%" width="110%" height="130%"><feDropShadow dx="1" dy="3" stdDeviation="3" flood-color="#000" flood-opacity=".38"/></filter></defs>'
            f'<image href="{embedded("github-year-scene.webp", "image/webp")}" width="{W}" height="{H}"/>'
            f'<text x="48" y="112" class="big">{total:,}</text><text x="52" y="156" class="mid">contributions in the last year</text>'
            f'<text x="52" y="194" class="small">{days_of(current)} in a row right now, {days_of(best)} at best</text>'
            f'{yarn}<g filter="url(#lies)">{fringe}<rect x="{LEFT + 2}" y="{TOP + 5}" width="{RIGHT - LEFT - 4}" height="{9 * ROW - 4}" fill="#b9a67d"/>{knit}</g>'
            f'{"".join(months)}{legend}{ball}</svg>')


if __name__ == "__main__":
    calendar = json.load(open(sys.argv[1]))["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    pathlib.Path(sys.argv[2]).write_text(blanket(sorted(
        (datetime.date.fromisoformat(d["date"]), d["contributionCount"]) for week in calendar["weeks"] for d in week["contributionDays"])), encoding="utf-8")
