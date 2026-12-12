"""Generate animated SVG art and insert it into the portfolio site's index.html.

Idempotent: every inserted block sits between <!--art:...--> markers and is replaced on rerun.
"""
import math
import random
import re
import sys
from pathlib import Path

INDEX = Path(sys.argv[1] if len(sys.argv) > 1 else r"C:\Users\rkesseku\GitHub\rkesseku.github.io\index.html")

ACC, ACC2, GREEN, BLUE, RED = "#FF6B35", "#FF8A5C", "#4ADE80", "#60A5FA", "#F87171"
LINE, DIM, MUTE = "#2C2C2C", "#3A3A3A", "#8A8A8A"


def anim(attr, values, key_times, dur, begin=0.0, extra=""):
    values, key_times = list(values), list(key_times)
    if key_times[-1] < 1:  # SMIL ignores linear animations whose keyTimes do not end at 1
        key_times.append(1)
        values.append(values[-1])
    v = ";".join(str(x) for x in values)
    k = ";".join(f"{t:.3f}".rstrip("0").rstrip(".") if t not in (0, 1) else str(int(t)) for t in key_times)
    return (f'<animate attributeName="{attr}" values="{v}" keyTimes="{k}" dur="{dur}s" '
            f'begin="{begin:g}s" repeatCount="indefinite" {extra}/>')


def draw(d, color, dur, t0, t1, width=1.6, hold=0.92, extra=""):
    """A path that draws itself from t0 to t1 (fractions of dur), holds, then fades."""
    return (f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round" '
            f'stroke-linejoin="round" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1" {extra}>'
            + anim("stroke-dashoffset", [1, 1, 0, 0, 1], [0, t0, t1, hold, 1], dur)
            + anim("opacity", [1, 1, 0, 0], [0, hold, min(hold + 0.04, 0.99), 1], dur)
            + "</path>")


def appear(t0, dur, hold=0.92, fade=0.02):
    return anim("opacity", [0, 0, 1, 1, 0, 0], [0, t0, min(t0 + fade, 0.98), hold, min(hold + 0.03, 0.99), 1], dur)


POSTER = {"d": 6.0}  # seconds into the loop at which the art shows its full state (reduced motion)


def svg(view, body, label, poster=None):
    p = 0.8 * POSTER["d"] if poster is None else poster
    return (f'<svg viewBox="{view}" preserveAspectRatio="xMidYMid meet" role="img" aria-label="{label}" '
            f'data-poster="{p:g}">' + body + "</svg>")


def motion(path_id, dur, begin, r=2.6, color=ACC):
    return (f'<circle r="{r}" fill="{color}"><animateMotion dur="{dur}s" begin="{begin:g}s" '
            f'repeatCount="indefinite"><mpath href="#{path_id}"/></animateMotion></circle>')


# ───────────────────────────── featured panels (240 x 120) ─────────────────────────────

def feat_lora():
    dur = POSTER['d'] = 7.0
    rows = [[34, 22, 46, 28, 40], [26, 52, 30, 44], [40, 24, 36, 30, 34], [30, 46, 26, 50]]
    ents = {(0, 2): ACC, (1, 1): BLUE, (2, 3): ACC, (3, 3): BLUE}
    b = []
    order = sorted(ents)
    for r, widths in enumerate(rows):
        x, y = 8, 12 + r * 20
        for c, w in enumerate(widths):
            b.append(f'<rect x="{x}" y="{y}" width="{w}" height="8" rx="4" fill="{DIM}"/>')
            if (r, c) in ents:
                i = order.index((r, c))
                t0 = 0.12 + i * 0.13
                col = ents[(r, c)]
                b.append(f'<rect x="{x - 2}" y="{y - 2}" width="{w + 4}" height="12" rx="6" fill="{col}" '
                         f'fill-opacity=".18" stroke="{col}" stroke-width="1.2" opacity="0">{appear(t0, dur)}</rect>'
                         f'<rect x="{x}" y="{y}" width="{w}" height="8" rx="4" fill="{col}" opacity="0">'
                         f'{appear(t0, dur)}</rect>')
            x += w + 6
    # scanning caret
    b.append(f'<rect y="6" width="2" height="78" rx="1" fill="{ACC}" opacity=".55">'
             + anim("x", [0, 236, 236], [0, 0.7, 1], dur) + anim("opacity", [0, .55, .55, 0, 0], [0, .03, .68, .72, 1], dur)
             + "</rect>")
    b.append(f'<text x="8" y="108" font-family="JetBrains Mono, monospace" font-size="10.5" fill="{GREEN}" opacity="0">'
             f'{{"chemical": 2, "disease": 2}} ✓{appear(0.72, dur)}</text>')
    return svg("0 0 240 120", "".join(b), "Animated diagram of entities being tagged in text and returned as JSON")


def feat_retrieval():
    dur = POSTER['d'] = 7.0
    rnd = random.Random(7)
    docs = [(rnd.uniform(64, 166), rnd.uniform(10, 110)) for _ in range(22)]
    q = (18, 60)
    hits_dense = [3, 8, 14]
    hits_bm25 = [5, 8, 19]
    b = [f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3" fill="{DIM}"/>' for x, y in docs]
    for k, (i, col) in enumerate([(i, ACC) for i in hits_dense] + [(i, BLUE) for i in hits_bm25]):
        x, y = docs[i]
        t0 = 0.08 + k * 0.06
        b.append(draw(f"M{q[0]} {q[1]} Q{(q[0] + x) / 2:.1f} {q[1] - 28 if col == ACC else q[1] + 28} {x:.1f} {y:.1f}",
                      col, dur, t0, t0 + 0.12, width=1.1, extra='stroke-opacity=".75"'))
        b.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4" fill="{col}" opacity="0">{appear(t0 + 0.12, dur)}</circle>')
    b.append(f'<circle cx="{q[0]}" cy="{q[1]}" r="7" fill="{ACC}"/>'
             f'<circle cx="{q[0]}" cy="{q[1]}" r="7" fill="none" stroke="{ACC}">'
             + anim("r", [7, 18], [0, 1], 2.2) + anim("opacity", [.8, 0], [0, 1], 2.2) + "</circle>")
    # fused ranked list
    widths = [40, 34, 28, 22, 16]
    for k, w in enumerate(widths):
        t0 = 0.55 + k * 0.05
        col = ACC if k < 2 else (BLUE if k == 2 else MUTE)
        b.append(f'<rect x="186" y="{26 + k * 14}" height="8" rx="4" fill="{col}" width="0">'
                 + anim("width", [0, 0, w, w, 0], [0, t0, t0 + 0.06, 0.92, 0.96], dur) + "</rect>")
    b.append(f'<text x="186" y="18" font-family="JetBrains Mono, monospace" font-size="8.5" fill="{MUTE}" '
             f'letter-spacing=".06em" opacity="0">FUSED{appear(0.52, dur)}</text>')
    return svg("0 0 240 120", "".join(b), "Animated diagram of keyword and dense search results fused into one ranking")


def feat_sequential():
    dur = POSTER['d'] = 8.0
    x0, x1, yc = 12, 232, 62
    n = 60
    xs = [x0 + (x1 - x0) * i / (n - 1) for i in range(n)]

    def naive(i):  # fixed-sample 95% band, looks narrow
        return 40 / math.sqrt(1 + i * 0.55)

    def avalid(i):  # anytime-valid band, wider and smooth
        return 52 / math.sqrt(1 + i * 0.12)

    def crossings(e):
        return [i for i in range(3, n) if abs(e[i]) > naive(i) and abs(e[i - 1]) <= naive(i - 1)]

    # pick a deterministic walk that leaves the naive band 2-3 times, well apart, and never the anytime band
    for seed in range(500):
        rnd = random.Random(seed)
        s, est = 0.0, []
        for i in range(n):
            s += rnd.gauss(0, 1)
            est.append(s / (i + 1) * 30)
        cr = crossings(est)
        if (2 <= len(cr) <= 3 and all(b - a >= 10 for a, b in zip(cr, cr[1:]))
                and all(abs(e) < 0.8 * avalid(i) for i, e in enumerate(est))):
            break

    def poly(f, sign):
        return " ".join(f"{x:.1f},{yc - sign * f(i):.1f}" for i, x in enumerate(xs))

    band = poly(avalid, 1) + " " + " ".join(f"{x:.1f},{yc + avalid(i):.1f}" for i, x in reversed(list(enumerate(xs))))
    b = [f'<line x1="{x0}" y1="{yc}" x2="{x1}" y2="{yc}" stroke="{DIM}" stroke-dasharray="2 3"/>',
         f'<polygon points="{band}" fill="{ACC}" fill-opacity=".08" stroke="none"/>']
    up = "M" + " L".join(f"{x:.1f} {yc - avalid(i):.1f}" for i, x in enumerate(xs))
    lo = "M" + " L".join(f"{x:.1f} {yc + avalid(i):.1f}" for i, x in enumerate(xs))
    nu = "M" + " L".join(f"{x:.1f} {yc - naive(i):.1f}" for i, x in enumerate(xs))
    nl = "M" + " L".join(f"{x:.1f} {yc + naive(i):.1f}" for i, x in enumerate(xs))
    b += [f'<path d="{up}" fill="none" stroke="{ACC}" stroke-width="1.3"/>',
          f'<path d="{lo}" fill="none" stroke="{ACC}" stroke-width="1.3"/>',
          f'<path d="{nu}" fill="none" stroke="{MUTE}" stroke-width="1" stroke-dasharray="3 3"/>',
          f'<path d="{nl}" fill="none" stroke="{MUTE}" stroke-width="1" stroke-dasharray="3 3"/>']
    path = "M" + " L".join(f"{x:.1f} {yc - e:.1f}" for x, e in zip(xs, est))
    b.append(draw(path, "#F5F5F5", dur, 0.04, 0.78, width=1.5))
    # false wins: where the estimate leaves the naive band
    k = 0
    for i, e in enumerate(est):
        if i > 2 and abs(e) > naive(i) and abs(est[i - 1]) <= naive(i - 1):
            t = 0.04 + 0.74 * i / (n - 1)
            x, y = xs[i], yc - e
            b.append(f'<g opacity="0" stroke="{RED}" stroke-width="1.6" stroke-linecap="round">'
                     f'<path d="M{x - 3.5:.1f} {y - 3.5:.1f} l7 7 M{x + 3.5:.1f} {y - 3.5:.1f} l-7 7"/>{appear(t, dur)}</g>')
            k += 1
    return svg("0 0 240 120", "".join(b), "Animated chart of an A/B test estimate staying inside anytime-valid bounds while crossing naive bounds"), k


# ───────────────────────────── card strips (320 x 72) ─────────────────────────────

def card_agents():
    dur = POSTER['d'] = 4.8
    b = [f'<g fill="none" stroke="{LINE}" stroke-width="1.2">'
         '<path id="dq1" d="M52 16 C100 16 118 36 160 36"/><path id="dq2" d="M52 36 L160 36"/>'
         '<path id="dq3" d="M52 56 C100 56 118 36 160 36"/><path d="M202 36 L244 36"/></g>']
    for y, c in ((16, ACC), (36, BLUE), (56, GREEN)):
        b.append(f'<circle cx="46" cy="{y}" r="6" fill="{c}"/><circle cx="46" cy="{y}" r="10" fill="none" stroke="{c}" stroke-opacity=".25"/>')
    for i, c in enumerate((ACC, BLUE, GREEN)):
        b.append(motion(f"dq{i + 1}", 2.4, -0.8 * i, color=c))
    b.append(f'<rect x="162" y="16" width="38" height="40" rx="5" fill="#161616" stroke="{DIM}"/>')
    for k, w in enumerate((24, 18, 22)):
        t0 = 0.1 + k * 0.12
        b.append(f'<rect x="169" y="{25 + k * 9}" height="3.5" rx="1.75" fill="{MUTE}" width="0">'
                 + anim("width", [0, 0, w, w, 0], [0, t0, t0 + 0.1, 0.9, 0.95], dur) + "</rect>")
    b.append(f'<circle cx="268" cy="36" r="14" fill="{GREEN}" fill-opacity=".08" stroke="{GREEN}" stroke-opacity=".3"/>')
    b.append(draw("M261 36 l5 5 l9 -10", GREEN, dur, 0.5, 0.62, width=2.2))
    return svg("0 0 320 72", "".join(b), "Three AI agents sending findings into one data-quality report")


def card_judge():
    dur = POSTER['d'] = 6.0
    b = []
    n, x0, step = 13, 22, 21.5
    for i in range(n):
        x = x0 + i * step
        t = 0.05 + 0.75 * (x + 7 - 16) / 288
        missed = i == 8
        b.append(f'<rect x="{x:.1f}" y="30" width="15" height="15" rx="3" fill="#232323" stroke="{DIM}"/>')
        if missed:
            b.append(f'<rect x="{x:.1f}" y="30" width="15" height="15" rx="3" fill="none" stroke="{ACC}" '
                     f'stroke-dasharray="2 2" opacity="0">{appear(t, dur)}</rect>')
        else:
            b.append(f'<rect x="{x:.1f}" y="30" width="15" height="15" rx="3" fill="{ACC}" opacity="0">{appear(t, dur)}</rect>')
            b.append(f'<path d="M{x + 3.5:.1f} 20 l3 3 l5 -6" fill="none" stroke="{GREEN}" stroke-width="1.6" '
                     f'stroke-linecap="round" stroke-linejoin="round" opacity="0">{appear(t + 0.03, dur)}</path>')
    b.append(f'<rect y="12" width="2" height="48" rx="1" fill="#F5F5F5" opacity=".5">'
             + anim("x", [14, 302, 302], [0, 0.8, 1], dur) + anim("opacity", [0, .5, .5, 0, 0], [0, .03, .78, .82, 1], dur)
             + "</rect>")
    b.append(f'<text x="22" y="62" font-family="JetBrains Mono, monospace" font-size="9" fill="{MUTE}" opacity="0">'
             f'judge caught 12 of 13{appear(0.8, dur)}</text>')
    return svg("0 0 320 72", "".join(b), "An LLM judge scanning summaries and flagging unfaithful ones")


def card_mlops():
    dur = POSTER['d'] = 6.0
    b = [f'<line x1="18" y1="62" x2="304" y2="62" stroke="{LINE}"/>']
    for x in range(18, 305, 26):
        b.append(f'<line x1="{x}" y1="60" x2="{x}" y2="64" stroke="{LINE}"/>')
    b.append(draw("M18 18 C90 22 160 34 304 54", MUTE, dur, 0.05, 0.7, width=1.4, extra='stroke-dasharray="1"'))
    saw = "M18 18 L110 34 L110 21 L200 36 L200 23 L304 37"
    b.append(draw(saw, GREEN, dur, 0.05, 0.7, width=1.8))
    for x, y, t in ((110, 21, 0.05 + 0.65 * 0.32), (200, 23, 0.05 + 0.65 * 0.63)):
        b.append(f'<circle cx="{x}" cy="{y}" r="3.5" fill="{ACC}" opacity="0">{appear(t, dur)}</circle>')
        b.append(f'<circle cx="{x}" cy="{y}" r="4" fill="none" stroke="{ACC}" opacity="0">'
                 + anim("r", [4, 4, 14, 14], [0, t, t + 0.12, 1], dur)
                 + anim("opacity", [0, 0, .8, 0, 0], [0, t, t + 0.01, t + 0.12, 1], dur) + "</circle>")
    b.append(f'<text x="250" y="14" font-family="JetBrains Mono, monospace" font-size="9" fill="{GREEN}" opacity="0">retrained{appear(0.7, dur)}</text>'
             f'<text x="250" y="70" font-family="JetBrains Mono, monospace" font-size="9" fill="{MUTE}" opacity="0">frozen{appear(0.7, dur)}</text>')
    return svg("0 0 320 72", "".join(b), "Model performance decaying while retrained versions recover")


def card_recsys():
    dur = POSTER['d'] = 4.5
    b = []
    xs = [22 + i * 36 for i in range(7)]
    y = 40
    for i, x in enumerate(xs):
        b.append(f'<rect x="{x}" y="{y}" width="20" height="24" rx="3" fill="#1d1d1d" stroke="{DIM}"/>'
                 f'<path d="M{x + 8} {y + 8} l6 4 l-6 4z" fill="{MUTE}"/>')
    last = xs[-1] + 10
    for i, x in enumerate(xs[:-1]):
        cx = x + 10
        h = 8 + (last - cx) * 0.16
        t0 = 0.1 + i * 0.05
        op = [0.25, 0.9, 0.45, 0.7, 0.3, 0.95][i]
        b.append(f'<path d="M{last} {y} Q{(last + cx) / 2:.1f} {y - h - 10:.1f} {cx} {y}" fill="none" stroke="{ACC}" stroke-width="1.3" opacity="0">'
                 + anim("opacity", [0, 0, op, op, 0], [0, t0, t0 + 0.1, 0.85, 0.92], dur) + "</path>")
    nx = xs[-1] + 40
    b.append(f'<path d="M{xs[-1] + 24} {y + 12} L{nx - 4} {y + 12}" stroke="{DIM}" stroke-width="1.2" marker-end=""/>')
    b.append(f'<g opacity="0"><rect x="{nx}" y="{y - 4}" width="26" height="32" rx="4" fill="{ACC}" fill-opacity=".15" stroke="{ACC}" stroke-width="1.5"/>'
             f'<path d="M{nx + 10} {y + 6} l8 6 l-8 6z" fill="{ACC}"/>{appear(0.5, dur, hold=0.88)}</g>')
    return svg("0 0 320 72", "".join(b), "A sequence model attending to past films to recommend the next one")


def card_sql():
    dur = POSTER['d'] = 6.0
    mono = 'font-family="JetBrains Mono, monospace" font-size="10.5"'
    b = ['<defs><clipPath id="sqlc1"><rect x="16" y="10" height="22" width="0">'
         + anim("width", [0, 0, 190, 190, 0], [0, 0.04, 0.3, 0.92, 0.96], dur) + '</rect></clipPath>'
         '<clipPath id="sqlc2"><rect x="16" y="30" height="18" width="0">'
         + anim("width", [0, 0, 190, 190, 0], [0, 0.3, 0.52, 0.92, 0.96], dur) + '</rect></clipPath></defs>']
    b.append(f'<text x="18" y="26" {mono} fill="#D0D0D0" clip-path="url(#sqlc1)"><tspan fill="{ACC}">SELECT</tspan> region, SUM(sales)</text>')
    b.append(f'<text x="18" y="44" {mono} fill="#D0D0D0" clip-path="url(#sqlc2)"><tspan fill="{ACC}">FROM</tspan> orders <tspan fill="{ACC}">GROUP BY</tspan> 1</text>')
    b.append(f'<text x="18" y="62" font-family="JetBrains Mono, monospace" font-size="9" fill="{GREEN}" opacity="0">✓ read-only check passed{appear(0.55, dur)}</text>')
    b.append(f'<line x1="226" y1="62" x2="304" y2="62" stroke="{LINE}"/>')
    for k, h in enumerate((30, 44, 22, 36)):
        t0 = 0.6 + k * 0.05
        x = 232 + k * 18
        b.append(f'<rect x="{x}" width="11" rx="2" fill="{ACC if k == 1 else BLUE}" fill-opacity="{1 if k == 1 else .7}" y="62" height="0">'
                 + anim("height", [0, 0, h, h, 0], [0, t0, t0 + 0.08, 0.92, 0.96], dur)
                 + anim("y", [62, 62, 62 - h, 62 - h, 62], [0, t0, t0 + 0.08, 0.92, 0.96], dur) + "</rect>")
    return svg("0 0 320 72", "".join(b), "A SQL query typed out and turned into a bar chart")


def card_graph():
    dur = POSTER['d'] = 5.5
    rnd = random.Random(11)
    pts = [(rnd.uniform(20, 300), rnd.uniform(10, 62)) for _ in range(18)]
    pts[0] = (196, 36)
    cluster = [0, 3, 7, 12]
    for j, (dx, dy) in zip(cluster[1:], ((-22, -16), (24, 14), (-18, 18))):
        pts[j] = (196 + dx, 36 + dy)
    edges = set()
    for i, (x, y) in enumerate(pts):
        near = sorted(range(len(pts)), key=lambda j: (pts[j][0] - x) ** 2 + (pts[j][1] - y) ** 2)[1:3]
        for j in near:
            edges.add(tuple(sorted((i, j))))
    b = []
    for i, j in sorted(edges):
        (x1, y1), (x2, y2) = pts[i], pts[j]
        hot = i in cluster and j in cluster
        b.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{LINE}" stroke-width="1.1"/>')
        if hot:
            b.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{ACC}" stroke-width="1.4" opacity="0">{appear(0.35, dur, hold=0.85)}</line>')
    for i, j in ((0, 3), (0, 7), (0, 12)):
        if tuple(sorted((i, j))) not in edges:
            (x1, y1), (x2, y2) = pts[i], pts[j]
            b.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{ACC}" stroke-width="1.4" opacity="0">{appear(0.35, dur, hold=0.85)}</line>')
    for i, (x, y) in enumerate(pts):
        b.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.6" fill="#4a4a4a"/>')
        if i in cluster:
            b.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4.2" fill="{ACC}" opacity="0">{appear(0.2 + 0.05 * cluster.index(i), dur, hold=0.85)}</circle>')
    x, y = pts[0]
    b.append(f'<circle cx="{x}" cy="{y}" r="5" fill="none" stroke="{ACC}" opacity="0">'
             + anim("r", [5, 5, 30, 30], [0, 0.4, 0.7, 1], dur) + anim("opacity", [0, 0, .7, 0, 0], [0, .4, .41, .7, 1], dur) + "</circle>")
    return svg("0 0 320 72", "".join(b), "A transaction graph where a suspicious cluster lights up")


def card_readmit():
    dur = POSTER['d'] = 6.0
    b = [f'<line x1="16" y1="62" x2="196" y2="62" stroke="{LINE}"/>']
    hs = [46, 41, 37, 34, 30, 27, 25, 23, 21, 19, 17, 16, 14, 13, 12, 11, 10, 9, 8, 7]
    for k, h in enumerate(hs):
        t0 = 0.04 + k * 0.018
        x = 18 + k * 9
        col = ACC if k < 4 else "#4a4a4a"
        b.append(f'<rect x="{x}" width="6" rx="1.5" fill="{col}" y="62" height="0">'
                 + anim("height", [0, 0, h, h, 0], [0, t0, t0 + 0.06, 0.92, 0.96], dur)
                 + anim("y", [62, 62, 62 - h, 62 - h, 62], [0, t0, t0 + 0.06, 0.92, 0.96], dur) + "</rect>")
    bx0, bx1, by0, by1 = 222, 302, 62, 12
    b.append(f'<path d="M{bx0} {by1} V{by0} H{bx1}" fill="none" stroke="{LINE}"/>')
    b.append(f'<path d="M{bx0} {by0} L{bx1} {by1}" stroke="{DIM}" stroke-dasharray="2 3"/>')
    gain = "M222 62 C232 38 250 26 302 12"
    b.append(draw(gain, ACC, dur, 0.45, 0.7, width=1.8))
    gx, gy = bx0 + 0.2 * (bx1 - bx0), by0 - 0.42 * (by0 - by1)
    b.append(f'<g opacity="0"><path d="M{gx:.1f} {by0} V{gy:.1f} H{bx0}" fill="none" stroke="{ACC}" stroke-opacity=".5" stroke-dasharray="2 2"/>'
             f'<circle cx="{gx:.1f}" cy="{gy:.1f}" r="3.5" fill="{ACC}"/>{appear(0.62, dur)}</g>')
    b.append(f'<text x="246" y="46" font-family="JetBrains Mono, monospace" font-size="9" fill="{ACC}" opacity="0">20% → 42%{appear(0.66, dur)}</text>')
    return svg("0 0 320 72", "".join(b), "Patients ranked by readmission risk, with the top fifth reaching 42 percent of readmissions")


def card_forecast():
    dur = POSTER['d'] = 6.5
    pts = []
    for i in range(47):
        x = 14 + i * 4
        y = 42 - 7 * math.sin(i * 2 * math.pi / 7) - i * 0.12
        if 24 <= i <= 27:
            y -= 14
        pts.append((x, y))
    hist = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
    fpts, up, lo = [], [], []
    for j in range(27):
        i = 46 + j
        x = 14 + i * 4
        y = 42 - 7 * math.sin(i * 2 * math.pi / 7) - i * 0.12
        w = 3 + j * 0.55
        fpts.append((x, y))
        up.append((x, y - w))
        lo.append((x, y + w))
    fc = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in fpts)
    band = " ".join(f"{x:.1f},{y:.1f}" for x, y in up) + " " + " ".join(f"{x:.1f},{y:.1f}" for x, y in reversed(lo))
    b = [f'<rect x="108" y="6" width="16" height="60" fill="{ACC}" fill-opacity=".09"/>',
         f'<line x1="198" y1="6" x2="198" y2="66" stroke="{LINE}" stroke-dasharray="2 3"/>',
         draw(hist, "#E0E0E0", dur, 0.04, 0.5, width=1.5),
         f'<polygon points="{band}" fill="{BLUE}" fill-opacity=".14" opacity="0">{appear(0.55, dur)}</polygon>',
         draw(fc, ACC, dur, 0.5, 0.75, width=1.6, extra='stroke-dasharray="1"'),
         f'<text x="102" y="70" font-family="JetBrains Mono, monospace" font-size="8" fill="{ACC}" opacity="0">promo{appear(0.3, dur)}</text>']
    return svg("0 0 320 72", "".join(b), "A sales series with a promotion spike, then a forecast with an uncertainty band")


def card_turbofan():
    dur = POSTER['d'] = 6.5
    pts = [(14 + i * 4.2, 14 + 44 * (i / 64) ** 1.8) for i in range(65)]
    curve = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
    up = [(x, y - 3 - 9 * (i / 64)) for i, (x, y) in enumerate(pts)]
    lo = [(x, y + 3 + 9 * (i / 64)) for i, (x, y) in enumerate(pts)]
    band = " ".join(f"{x:.1f},{y:.1f}" for x, y in up) + " " + " ".join(f"{x:.1f},{y:.1f}" for x, y in reversed(lo))
    thr = 54
    i_low = next(i for i, (x, y) in enumerate(lo) if y >= thr)
    i_pt = next(i for i, (x, y) in enumerate(pts) if y >= thr)
    xl, xp = lo[i_low][0], pts[i_pt][0]
    b = [f'<line x1="14" y1="{thr}" x2="290" y2="{thr}" stroke="{RED}" stroke-opacity=".6" stroke-dasharray="3 3"/>',
         f'<polygon points="{band}" fill="{ACC}" fill-opacity=".13" opacity="0">{appear(0.5, dur)}</polygon>',
         draw(curve, "#E0E0E0", dur, 0.04, 0.55, width=1.6),
         f'<g opacity="0"><line x1="{xp:.1f}" y1="8" x2="{xp:.1f}" y2="66" stroke="{MUTE}" stroke-dasharray="2 2"/>{appear(0.6, dur)}</g>',
         f'<g opacity="0"><line x1="{xl:.1f}" y1="8" x2="{xl:.1f}" y2="66" stroke="{GREEN}" stroke-width="1.4"/>'
         f'<circle cx="{xl:.1f}" cy="10" r="4" fill="{GREEN}"/>{appear(0.68, dur)}</g>',
         f'<text x="{xl - 66:.1f}" y="70" font-family="JetBrains Mono, monospace" font-size="8" fill="{GREEN}" opacity="0">service early{appear(0.72, dur)}</text>',
         f'<text x="296" y="{thr + 3}" font-family="JetBrains Mono, monospace" font-size="8" fill="{RED}" fill-opacity=".8">fail</text>']
    return svg("0 0 320 72", "".join(b), "An engine degradation curve with a conformal band that triggers maintenance before failure")


def card_multiagent():
    POSTER['d'] = 6.0
    cx, cy = 104, 36
    b = [f'<ellipse cx="{cx}" cy="{cy}" rx="62" ry="24" fill="none" stroke="{LINE}" stroke-dasharray="2 4"/>',
         f'<ellipse cx="{cx}" cy="{cy}" rx="36" ry="14" fill="none" stroke="{LINE}" stroke-dasharray="2 4"/>']
    for k, (rx, ry, d, col, ph) in enumerate(((62, 24, 9, BLUE, 0), (62, 24, 9, GREEN, -4.5), (36, 14, 6, ACC2, -2))):
        path = f"M{cx + rx} {cy} A{rx} {ry} 0 1 1 {cx - rx} {cy} A{rx} {ry} 0 1 1 {cx + rx} {cy}"
        b.append(f'<path id="orb{k}" d="{path}" fill="none" stroke="none"/>')
        b.append(motion(f"orb{k}", d, ph, r=4.5, color=col))
    b.append(f'<circle cx="{cx}" cy="{cy}" r="8" fill="{ACC}"/><circle cx="{cx}" cy="{cy}" r="8" fill="none" stroke="{ACC}">'
             + anim("r", [8, 26], [0, 1], 2.6) + anim("opacity", [.7, 0], [0, 1], 2.6) + "</circle>")
    b.append(f'<path d="M172 36 L206 36" stroke="{DIM}" stroke-width="1.2"/>')
    b.append(f'<rect x="210" y="12" width="56" height="48" rx="5" fill="#161616" stroke="{DIM}"/>')
    for k, w in enumerate((40, 34, 42, 26)):
        t0 = 0.1 + k * 0.15
        b.append(f'<rect x="218" y="{21 + k * 9}" height="3.5" rx="1.75" fill="{MUTE if k else ACC}" width="0">'
                 + anim("width", [0, 0, w, w, 0], [0, t0, t0 + 0.12, 0.9, 0.95], 6) + "</rect>")
    b.append(f'<text x="276" y="40" font-family="JetBrains Mono, monospace" font-size="8" fill="{MUTE}">brief</text>')
    return svg("0 0 320 72", "".join(b), "Specialized agents orbiting an orchestrator and writing a cited brief")


# ───────────────────────────── hero showcase scenes (460 x 250) ─────────────────────────────
MONO = 'font-family="JetBrains Mono, monospace"'


def scene_stats():
    dur = POSTER['d'] = 6.5
    rnd = random.Random(5)
    x0, x1, y0, y1 = 44, 440, 222, 26
    b = [f'<path d="M{x0} {y1} V{y0} H{x1}" fill="none" stroke="{DIM}"/>']
    for k in range(5):
        y = y0 - k * 45
        b.append(f'<line x1="{x0}" y1="{y}" x2="{x1}" y2="{y}" stroke="#1e1e1e"/>')
    pts = []
    for i in range(38):
        x = rnd.uniform(60, 425)
        y = 70 + 0.34 * (x - 60) + rnd.gauss(0, 18)
        pts.append((x, y))
    for i, (x, y) in enumerate(pts):
        t0 = 0.03 + 0.25 * i / len(pts)
        col = BLUE if i % 7 == 0 else "#CFCFCF"
        b.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.4" fill="{col}" fill-opacity=".85" opacity="0">{appear(t0, dur, fade=0.03)}</circle>')
    # least-squares fit and a confidence band that is narrow at the mean
    n = len(pts)
    mx = sum(p[0] for p in pts) / n
    my = sum(p[1] for p in pts) / n
    sxx = sum((p[0] - mx) ** 2 for p in pts)
    beta = sum((p[0] - mx) * (p[1] - my) for p in pts) / sxx
    alpha = my - beta * mx
    xs = [60 + k * (365 / 24) for k in range(25)]
    s = math.sqrt(sum((p[1] - alpha - beta * p[0]) ** 2 for p in pts) / (n - 2))
    half = [2.03 * s * math.sqrt(1 / n + (x - mx) ** 2 / sxx) * 1.6 for x in xs]
    up = " ".join(f"{x:.1f},{alpha + beta * x - h:.1f}" for x, h in zip(xs, half))
    lo = " ".join(f"{x:.1f},{alpha + beta * x + h:.1f}" for x, h in reversed(list(zip(xs, half))))
    b.append(f'<polygon points="{up} {lo}" fill="{ACC}" fill-opacity=".14" opacity="0">{appear(0.46, dur, fade=0.06)}</polygon>')
    b.append(draw(f"M60 {alpha + beta * 60:.1f} L425 {alpha + beta * 425:.1f}", ACC, dur, 0.3, 0.46, width=2.4))
    # marginal density along the top
    dens = "M" + " L".join(f"{x:.1f} {y1 + 22 - 20 * math.exp(-((x - mx) / 80) ** 2):.1f}" for x in range(60, 426, 6))
    b.append(draw(dens, BLUE, dur, 0.5, 0.62, width=1.4, extra='stroke-opacity=".8"'))
    b.append(f'<g opacity="0">{appear(0.62, dur)}<rect x="58" y="172" width="150" height="42" rx="8" fill="#141414" stroke="{DIM}"/>'
             f'<text x="70" y="189" {MONO} font-size="11" fill="#E8E8E8">slope  {-beta:+.2f}</text>'
             f'<text x="70" y="206" {MONO} font-size="11" fill="{ACC}">95% CI shown</text></g>')
    return svg("0 0 460 250", "".join(b), "Animated scatter plot with a fitted regression line and confidence band")


def scene_ml():
    dur = POSTER['d'] = 6.5
    layers = [4, 6, 6, 3]
    xs = [40, 112, 184, 256]
    pos = []
    for n, x in zip(layers, xs):
        ys = [125 + (k - (n - 1) / 2) * 34 for k in range(n)]
        pos.append([(x, y) for y in ys])
    b = []
    pid = 0
    rnd = random.Random(2)
    for li in range(3):
        for (xa, ya) in pos[li]:
            for (xb, yb) in pos[li + 1]:
                b.append(f'<line x1="{xa}" y1="{ya:.1f}" x2="{xb}" y2="{yb:.1f}" stroke="#262626" stroke-width="1"/>')
        for k in range(5):
            (xa, ya), (xb, yb) = rnd.choice(pos[li]), rnd.choice(pos[li + 1])
            b.append(f'<path id="hsml{pid}" d="M{xa} {ya:.1f} L{xb} {yb:.1f}" fill="none"/>')
            t0 = 0.08 + li * 0.16 + k * 0.025
            b.append(f'<circle r="2.6" fill="{ACC}" opacity="0"><animateMotion dur="{dur}s" repeatCount="indefinite" '
                     f'calcMode="linear" keyPoints="0;0;1;1" keyTimes="0;{t0:.3f};{t0 + 0.14:.3f};1"><mpath href="#hsml{pid}"/></animateMotion>'
                     + anim("opacity", [0, 0, 1, 1, 0, 0], [0, t0, t0 + 0.01, t0 + 0.13, t0 + 0.14, 1], dur) + "</circle>")
            pid += 1
    for li, layer in enumerate(pos):
        t0 = 0.06 + li * 0.16
        for k, (x, y) in enumerate(layer):
            b.append(f'<circle cx="{x}" cy="{y:.1f}" r="8" fill="#1a1a1a" stroke="#4a4a4a" stroke-width="1.2"/>')
            col = GREEN if (li == 3 and k == 1) else ACC
            if li < 3 or k == 1:
                b.append(f'<circle cx="{x}" cy="{y:.1f}" r="8" fill="{col}" opacity="0">'
                         + anim("opacity", [0, 0, .95, .35 if li < 3 else .95, .35 if li < 3 else .95, 0],
                                [0, t0, t0 + 0.04, t0 + 0.16, 0.9, 0.95], dur) + "</circle>")
    b.append(f'<text x="272" y="129" {MONO} font-size="11" fill="{GREEN}" opacity="0">0.87{appear(0.6, dur)}</text>')
    # loss curve panel
    px0, px1, py0, py1 = 320, 444, 196, 62
    b.append(f'<rect x="{px0 - 10}" y="{py1 - 26}" width="{px1 - px0 + 20}" height="{py0 - py1 + 46}" rx="10" fill="#131313" stroke="#262626"/>')
    b.append(f'<path d="M{px0} {py1} V{py0} H{px1}" fill="none" stroke="{DIM}"/>')
    tr = "M" + " L".join(f"{px0 + i * 4:.1f} {py0 - 8 - 110 * math.exp(-i / 6) - 3 * math.sin(i * 1.7):.1f}" for i in range(32))
    va = "M" + " L".join(f"{px0 + i * 4:.1f} {py0 - 14 - 100 * math.exp(-i / 7) + 0.25 * max(0, i - 18) * 1.2:.1f}" for i in range(32))
    b.append(draw(tr, ACC, dur, 0.12, 0.7, width=1.8))
    b.append(draw(va, BLUE, dur, 0.12, 0.7, width=1.5, extra='stroke-dasharray="1"'))
    b.append(f'<text x="{px0}" y="{py1 - 10}" {MONO} font-size="10" fill="{MUTE}">loss</text>'
             f'<text x="{px0 + 34}" y="{py1 - 10}" {MONO} font-size="10" fill="{ACC}">train</text>'
             f'<text x="{px0 + 76}" y="{py1 - 10}" {MONO} font-size="10" fill="{BLUE}">valid</text>')
    return svg("0 0 460 250", "".join(b), "Animated neural network with signals flowing forward and a falling loss curve")


def scene_rag():
    dur = POSTER['d'] = 7.0
    b = ['<defs>'
         '<clipPath id="hsq"><rect x="40" y="22" height="26" width="0">' + anim("width", [0, 0, 270, 270, 0], [0, 0.02, 0.2, 0.93, 0.97], dur) + '</rect></clipPath>']
    lines = ["Prior inpatient stays [1], discharge",
             "to a facility [2] and a heavy",
             "comorbidity burden [1] raise the risk."]
    for k in range(3):
        t0 = 0.5 + k * 0.12
        b.append(f'<clipPath id="hsa{k}"><rect x="40" y="{118 + k * 22}" height="22" width="0">'
                 + anim("width", [0, 0, 290, 290, 0], [0, t0, t0 + 0.12, 0.93, 0.97], dur) + "</rect></clipPath>")
    b.append("</defs>")
    b.append(f'<rect x="20" y="16" width="304" height="38" rx="12" fill="#1a1a1a" stroke="{DIM}"/>')
    b.append(f'<circle cx="34" cy="35" r="5" fill="{MUTE}"/>')
    b.append(f'<text x="46" y="40" {MONO} font-size="12" fill="#EDEDED" clip-path="url(#hsq)">What raises 30-day readmission risk?</text>')
    docs = [(352, 16), (352, 66), (352, 116), (352, 166)]
    hot = {0: "[1]", 2: "[2]"}
    for k, (x, y) in enumerate(docs):
        b.append(f'<rect x="{x}" y="{y}" width="92" height="40" rx="7" fill="#151515" stroke="{DIM}"/>')
        for j, w in enumerate((60, 46, 54)):
            b.append(f'<rect x="{x + 10}" y="{y + 9 + j * 9}" width="{w}" height="3.5" rx="1.75" fill="#3a3a3a"/>')
        if k in hot:
            t0 = 0.22 + 0.08 * (k / 2)
            b.append(f'<rect x="{x}" y="{y}" width="92" height="40" rx="7" fill="{ACC}" fill-opacity=".1" stroke="{ACC}" stroke-width="1.4" opacity="0">{appear(t0, dur)}</rect>')
            b.append(f'<text x="{x + 70}" y="{y + 15}" {MONO} font-size="10" fill="{ACC}" opacity="0">{hot[k]}{appear(t0, dur)}</text>')
            b.append(draw(f"M324 35 C338 35 336 {y + 20} {x} {y + 20}", ACC, dur, t0 - 0.06, t0, width=1.2, extra='stroke-opacity=".7"'))
    b.append(f'<rect x="20" y="96" width="318" height="96" rx="12" fill="#161616" stroke="#2a2a2a"/>')
    b.append(f'<g opacity="0">{appear(0.45, dur)}<circle cx="34" cy="112" r="6" fill="{ACC}"/>'
             f'<path d="M34 107.5 l1.4 3.1 3.1 1.4 -3.1 1.4 -1.4 3.1 -1.4 -3.1 -3.1 -1.4 3.1 -1.4z" fill="#0A0A0A"/></g>')
    for k, ln in enumerate(lines):
        ln = ln.replace("[1]", f'<tspan fill="{ACC}">[1]</tspan>').replace("[2]", f'<tspan fill="{ACC}">[2]</tspan>')
        b.append(f'<text x="46" y="{132 + k * 22}" {MONO} font-size="11.5" fill="#DADADA" clip-path="url(#hsa{k})">{ln}</text>')
    b.append(f'<text x="20" y="222" {MONO} font-size="10" fill="{GREEN}" opacity="0">✓ every claim cites a retrieved source{appear(0.86, dur, hold=0.95)}</text>')
    return svg("0 0 460 250", "".join(b), "Animated retrieval-augmented answer: a question, retrieved sources, and a cited answer", poster=0.9 * dur)


def scene_mlops():
    dur = POSTER['d'] = 7.0
    names = ["Data", "Train", "Registry", "Serve", "Monitor"]
    xs = [16, 106, 196, 286, 376]
    y, w, h = 104, 72, 46
    b = []
    track = f"M{xs[0] + w} {y + h / 2} L{xs[-1]} {y + h / 2}"
    b.append(f'<path id="hstrack" d="{track}" fill="none" stroke="#2a2a2a" stroke-width="1.4"/>')
    for k in range(3):
        b.append(f'<circle r="3" fill="{ACC}"><animateMotion dur="2.6s" begin="{-k * 0.87:.2f}s" repeatCount="indefinite"><mpath href="#hstrack"/></animateMotion></circle>')
    for k, (nm, x) in enumerate(zip(names, xs)):
        b.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="9" fill="#151515" stroke="#3a3a3a"/>')
        b.append(f'<text x="{x + w / 2}" y="{y + h / 2 + 4}" text-anchor="middle" {MONO} font-size="11" fill="#E0E0E0">{nm}</text>')
    # monitor sparkline and drift alarm
    mx = xs[4]
    spark = "M" + " L".join(f"{mx + 8 + i * 3.6:.1f} {y + h + 30 - (6 * math.sin(i) + (i > 9) * (i - 9) * 2.2):.1f}" for i in range(16))
    b.append(f'<rect x="{mx - 4}" y="{y + h + 10}" width="80" height="40" rx="7" fill="#131313" stroke="#262626"/>')
    b.append(draw(spark, BLUE, dur, 0.1, 0.45, width=1.4))
    b.append(f'<rect x="{mx}" y="{y}" width="{w}" height="{h}" rx="9" fill="none" stroke="{RED}" stroke-width="1.8" opacity="0">'
             + anim("opacity", [0, 0, 1, .3, 1, .3, 1, 1, 0], [0, .45, .48, .52, .56, .6, .64, .9, .94], dur) + "</rect>")
    b.append(f'<text x="{mx + w}" y="{y + h + 64}" text-anchor="end" {MONO} font-size="10" fill="{RED}" opacity="0">drift alarm{appear(0.46, dur)}</text>')
    tx = xs[1] + w / 2
    loop = f"M{mx + w / 2} {y} C{mx + w / 2} {y - 64} {tx} {y - 64} {tx} {y}"
    b.append(draw(loop, ACC, dur, 0.6, 0.74, width=1.8))
    b.append(f'<text x="{(mx + tx) / 2 + 30}" y="{y - 52}" text-anchor="middle" {MONO} font-size="10" fill="{ACC}" opacity="0">retrain{appear(0.7, dur)}</text>')
    b.append(f'<rect x="{xs[1]}" y="{y}" width="{w}" height="{h}" rx="9" fill="{ACC}" fill-opacity=".12" stroke="{ACC}" stroke-width="1.6" opacity="0">{appear(0.74, dur)}</rect>')
    rx = xs[2] + w / 2
    b.append(f'<text x="{rx}" y="{y + h + 22}" text-anchor="middle" {MONO} font-size="10" fill="{MUTE}">'
             f'<tspan>v1</tspan></text>')
    b.append(f'<g opacity="0">{appear(0.82, dur)}<rect x="{rx - 18}" y="{y + h + 11}" width="36" height="15" rx="4" fill="#0e0e0e"/>'
             f'<text x="{rx}" y="{y + h + 22}" text-anchor="middle" {MONO} font-size="10" fill="{GREEN}">v2 ✓</text></g>')
    b.append(f'<text x="16" y="240" {MONO} font-size="10" fill="{MUTE}">tracked in MLflow · deployed with CI/CD · monitored for drift</text>')
    return svg("0 0 460 250", "".join(b), "Animated ML pipeline from data to monitoring, with a drift alarm that triggers retraining", poster=0.88 * dur)


SCENES = [
    ("Data science", "Inference with honest uncertainty", scene_stats),
    ("Machine learning", "Models trained, validated and calibrated", scene_ml),
    ("Generative AI", "Answers grounded in retrieved, cited sources", scene_rag),
    ("MLOps", "Monitored in production, retrained on drift", scene_mlops),
]


def showcase():
    scenes, dots = [], []
    for k, (kicker, title, fn) in enumerate(SCENES):
        s = fn().replace("<svg ", f'<svg class="hs-scene{" on" if k == 0 else ""}" data-k="{k}" ', 1)
        scenes.append(s)
        dots.append(f'<button class="hs-dot{" on" if k == 0 else ""}" data-k="{k}" aria-label="Show {kicker}"><i></i></button>')
    caps = "".join(f'<div class="hs-cap{" on" if k == 0 else ""}" data-k="{k}"><span>0{k + 1} / {kicker}</span><b>{title}</b></div>'
                   for k, (kicker, title, _) in enumerate(SCENES))
    return ('<div class="showcase rv" aria-label="What I work on: data science, machine learning, generative AI and MLOps">'
            f'<div class="hs-stage">{"".join(scenes)}</div>'
            f'<div class="hs-dots">{"".join(dots)}</div><div class="hs-foot"><div class="hs-caps">{caps}</div></div></div>')


CARDS = {
    "agentic-data-quality": card_agents, "llm-eval-harness": card_judge, "mlops-churn": card_mlops,
    "sequential-recsys": card_recsys, "analytics-copilot": card_sql, "graph-fraud-drift": card_graph,
    "readmission-risk-audit": card_readmit, "demand-forecasting-uplift": card_forecast,
    "turbofan-rul-conformal": card_turbofan, "Multi-Agent Research": card_multiagent,
}

CSS = r"""
/* ── animated project art ── */
.art { display: block; line-height: 0; }
.art svg { width: 100%; height: 100%; display: block; overflow: visible; }
.card .art { margin: -24px -24px 18px; height: 76px; padding: 4px 8px; border-bottom: 1px solid var(--line);
  background: radial-gradient(120% 140% at 85% 0%, rgba(255,107,53,.07), transparent 55%), linear-gradient(180deg, #151515, #111);
  border-radius: var(--radius) var(--radius) 0 0; overflow: hidden; }
.feat-metric .art-feat { height: 128px; margin: 4px -6px 0; position: relative; z-index: 1; }
.feat-metric::after { opacity: .45; }
.feat-metric > div:last-child { position: relative; z-index: 1; }
.hero-net { position: absolute; inset: 0; width: 100%; height: 100%; pointer-events: none; z-index: 0; opacity: .9;
  -webkit-mask-image: radial-gradient(120% 90% at 70% 45%, #000 35%, transparent 80%);
          mask-image: radial-gradient(120% 90% at 70% 45%, #000 35%, transparent 80%); }
.hero .hero-grid { z-index: 1; }
@media (max-width: 760px) { .card .art { height: 64px; } .feat-metric .art-feat { height: 110px; } }

/* hero showcase: rotating animated scenes above the At-a-glance card */
.hero-right { display: flex; flex-direction: column; gap: 18px; min-width: 0; }
.showcase { background: linear-gradient(180deg, #141414, #0f0f0f); border: 1px solid var(--line-2); border-radius: 20px;
  box-shadow: var(--shadow-lg); padding: 16px 16px 14px; position: relative; overflow: hidden; }
.showcase::before { content: ''; position: absolute; inset: 0; pointer-events: none;
  background: radial-gradient(90% 70% at 85% 0%, rgba(255,107,53,.08), transparent 60%); }
.hs-stage { position: relative; aspect-ratio: 460 / 250; }
.hs-scene { position: absolute; inset: 0; width: 100%; height: 100%; opacity: 0; transform: scale(.985);
  transition: opacity .7s ease, transform .9s ease; }
.hs-scene.on { opacity: 1; transform: none; }
.hs-foot { display: flex; align-items: flex-end; justify-content: space-between; gap: 14px; margin-top: 8px; position: relative; }
.hs-caps { position: relative; flex: 1; display: grid; }
.hs-cap { grid-area: 1 / 1; opacity: 0; transform: translateY(6px); transition: opacity .5s ease, transform .5s ease; }
.hs-cap.on { opacity: 1; transform: none; }
.hs-cap span { display: block; font-family: var(--mono); font-size: 11px; letter-spacing: .14em; text-transform: uppercase; color: var(--accent); }
.hs-cap b { display: block; font-family: var(--serif); font-weight: 500; font-size: 17px; letter-spacing: -.01em; color: var(--ink); margin-top: 3px; }
.hs-dots { display: flex; gap: 6px; position: absolute; top: 14px; right: 16px; z-index: 2; }
.hs-dot { width: 26px; height: 4px; padding: 0; border: 0; border-radius: 2px; background: #2a2a2a; cursor: pointer; overflow: hidden; position: relative; }
.hs-dot i { position: absolute; inset: 0; background: var(--accent); transform-origin: 0 50%; transform: scaleX(0); }
.hs-dot.on i { animation: hsfill var(--hs-ms, 6500ms) linear forwards; }
.hs-dot.done i { transform: scaleX(1); opacity: .35; }
.showcase.paused .hs-dot.on i { animation-play-state: paused; }
@keyframes hsfill { to { transform: scaleX(1); } }
.hero-right .hero-card { padding: 20px 22px; }
.hero-right .hero-card-head { margin-bottom: 12px; }
.hero-right .kpis { grid-template-columns: repeat(3, 1fr); }
.hero-right .kpi { padding: 14px 12px; }
.hero-right .kpi-num { font-size: 34px; }
.hero-right .kpi-num small { font-size: 20px; }
.hero-right .kpi-lbl { font-size: 10.5px; letter-spacing: .06em; }
.hero-right .hero-card-foot { margin-top: 12px; }
@media (max-width: 1000px) { .hero-right { max-width: 620px; } }
@media (max-width: 520px) { .hero-right .kpis { grid-template-columns: 1fr 1fr; } .hs-cap b { font-size: 15.5px; } }
@media (prefers-reduced-motion: reduce) { .hs-scene, .hs-cap { transition: none; } .hs-dot.on i { animation: none; transform: scaleX(1); } }
"""

JS = r"""
<script>
/* Animated art: hero network on canvas, SVG art paused while off screen */
(function () {
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var arts = Array.prototype.slice.call(document.querySelectorAll('.art svg'));
  arts.forEach(function (s) { if (s.pauseAnimations) s.pauseAnimations(); });
  if (reduce) { arts.forEach(function (s) { if (s.setCurrentTime) s.setCurrentTime(+s.getAttribute('data-poster') || 4); }); }
  else if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) { var s = e.target; if (!s.unpauseAnimations) return;
        if (e.isIntersecting) s.unpauseAnimations(); else s.pauseAnimations(); });
    }, { rootMargin: '80px' });
    arts.forEach(function (s) { io.observe(s); });
  } else { arts.forEach(function (s) { if (s.unpauseAnimations) s.unpauseAnimations(); }); }

  /* hero showcase: cycle the scenes, restart each scene's timeline when it comes on */
  (function () {
    var box = document.querySelector('.showcase'); if (!box) return;
    var scenes = box.querySelectorAll('.hs-scene'), caps = box.querySelectorAll('.hs-cap'), dots = box.querySelectorAll('.hs-dot');
    var MS = 6800, k = 0, timer = null, visible = true;
    box.style.setProperty('--hs-ms', MS + 'ms');
    scenes.forEach(function (s) { if (s.pauseAnimations) s.pauseAnimations(); });
    function show(i) {
      k = (i + scenes.length) % scenes.length;
      scenes.forEach(function (s, j) { var on = j === k; s.classList.toggle('on', on);
        if (!s.pauseAnimations) return;
        if (on) { s.setCurrentTime(reduce ? (+s.getAttribute('data-poster') || 4) : 0); if (!reduce) s.unpauseAnimations(); }
        else s.pauseAnimations(); });
      caps.forEach(function (c, j) { c.classList.toggle('on', j === k); });
      dots.forEach(function (d, j) { d.classList.remove('on'); d.classList.toggle('done', j < k); });
      void dots[k].offsetWidth; dots[k].classList.add('on');
    }
    function play() { clearInterval(timer); if (reduce || !visible || document.hidden) return; timer = setInterval(function () { show(k + 1); }, MS); }
    dots.forEach(function (d) { d.addEventListener('click', function () { show(+d.getAttribute('data-k')); play(); }); });
    if ('IntersectionObserver' in window) new IntersectionObserver(function (es) {
      visible = es[0].isIntersecting; box.classList.toggle('paused', !visible);
      var s = scenes[k]; if (s.pauseAnimations && !reduce) { visible ? s.unpauseAnimations() : s.pauseAnimations(); }
      play(); }).observe(box);
    document.addEventListener('visibilitychange', play);
    show(0); play();
  })();

  var hero = document.querySelector('.hero'); if (!hero) return;
  var cv = document.createElement('canvas'); cv.className = 'hero-net'; cv.setAttribute('aria-hidden', 'true');
  hero.insertBefore(cv, hero.firstChild);
  var ctx = cv.getContext('2d'), W = 0, H = 0, dpr = 1, nodes = [], pulses = [], running = false, last = 0, mouse = null;
  var ACC = [255, 107, 53], BLUE = [96, 165, 250], LINK = 132;
  function rgba(c, a) { return 'rgba(' + c[0] + ',' + c[1] + ',' + c[2] + ',' + a + ')'; }
  function size() {
    var r = hero.getBoundingClientRect(); dpr = Math.min(window.devicePixelRatio || 1, 2);
    W = r.width; H = r.height; cv.width = W * dpr; cv.height = H * dpr; ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    var n = Math.max(28, Math.min(95, Math.round(W * H / 15000)));
    nodes = [];
    for (var i = 0; i < n; i++) {
      var roll = Math.random();
      nodes.push({ x: Math.random() * W, y: Math.random() * H, vx: (Math.random() - .5) * .14, vy: (Math.random() - .5) * .14,
        r: roll < .12 ? 2.2 : 1.4, c: roll < .12 ? ACC : (roll < .18 ? BLUE : null) });
    }
  }
  function spawn() {
    var a = nodes[(Math.random() * nodes.length) | 0], best = null, bd = 1e9;
    for (var i = 0; i < nodes.length; i++) { var b = nodes[i]; if (b === a) continue;
      var d = Math.hypot(a.x - b.x, a.y - b.y); if (d < LINK && d < bd && Math.random() < .6) { bd = d; best = b; } }
    if (best) pulses.push({ a: a, b: best, t: 0, sp: .006 + Math.random() * .006 });
  }
  function frame(t) {
    if (!running) return;
    var dt = Math.min(48, t - (last || t)); last = t;
    ctx.clearRect(0, 0, W, H);
    for (var i = 0; i < nodes.length; i++) { var p = nodes[i];
      p.x += p.vx * dt * .06 * 16 / 16; p.y += p.vy * dt * .06;
      if (p.x < -20) p.x = W + 20; if (p.x > W + 20) p.x = -20; if (p.y < -20) p.y = H + 20; if (p.y > H + 20) p.y = -20; }
    ctx.lineWidth = 1;
    for (i = 0; i < nodes.length; i++) for (var j = i + 1; j < nodes.length; j++) {
      var a = nodes[i], b = nodes[j], dx = a.x - b.x, dy = a.y - b.y, d2 = dx * dx + dy * dy;
      if (d2 < LINK * LINK) { var al = (1 - Math.sqrt(d2) / LINK) * .16;
        if (mouse) { var mx = (a.x + b.x) / 2 - mouse.x, my = (a.y + b.y) / 2 - mouse.y; if (mx * mx + my * my < 26000) al *= 2.4; }
        ctx.strokeStyle = 'rgba(245,245,245,' + al.toFixed(3) + ')'; ctx.beginPath(); ctx.moveTo(a.x, a.y); ctx.lineTo(b.x, b.y); ctx.stroke(); }
    }
    for (i = 0; i < nodes.length; i++) { p = nodes[i];
      ctx.fillStyle = p.c ? rgba(p.c, .85) : 'rgba(245,245,245,.35)'; ctx.beginPath(); ctx.arc(p.x, p.y, p.r, 0, 6.283); ctx.fill(); }
    if (Math.random() < dt / 420) spawn();
    for (i = pulses.length - 1; i >= 0; i--) { var q = pulses[i]; q.t += q.sp * dt / 16;
      if (q.t >= 1) { pulses.splice(i, 1); continue; }
      var x = q.a.x + (q.b.x - q.a.x) * q.t, y = q.a.y + (q.b.y - q.a.y) * q.t;
      var g = ctx.createRadialGradient(x, y, 0, x, y, 9); g.addColorStop(0, rgba(ACC, .9)); g.addColorStop(1, rgba(ACC, 0));
      ctx.fillStyle = g; ctx.beginPath(); ctx.arc(x, y, 9, 0, 6.283); ctx.fill(); }
    requestAnimationFrame(frame);
  }
  function start() { if (running || reduce) return; running = true; last = 0; requestAnimationFrame(frame); }
  function stop() { running = false; }
  size();
  if (reduce) { running = true; frame(16); running = false; }
  window.addEventListener('resize', function () { size(); if (reduce) { running = true; frame(16); running = false; } });
  hero.addEventListener('pointermove', function (e) { var r = hero.getBoundingClientRect(); mouse = { x: e.clientX - r.left, y: e.clientY - r.top }; });
  hero.addEventListener('pointerleave', function () { mouse = null; });
  if ('IntersectionObserver' in window) new IntersectionObserver(function (es) { es[0].isIntersecting ? start() : stop(); }).observe(hero); else start();
  document.addEventListener('visibilitychange', function () { document.hidden ? stop() : start(); });
})();
</script>
"""


def strip_old(html):
    # every block was inserted as "\n" + indent + block (cards, feats) or block + "\n" (css, js)
    html = re.sub(r"\n[ \t]*<!--art:(?:card|feat)-->.*?<!--/art-->", "", html, flags=re.S)
    html = re.sub(r"<!--art:(?:css|js)-->.*?<!--/art-->\n", "", html, flags=re.S)
    html = re.sub(r"<!--art:(?:hero|heroend)-->.*?<!--/art-->", "", html, flags=re.S)
    return html


def main():
    html = strip_old(INDEX.read_text(encoding="utf-8"))
    # featured panels in page order
    seq_svg, n_false = feat_sequential()
    feats = [feat_lora(), feat_retrieval(), seq_svg]
    parts = html.split('<div class="feat-rank">')
    assert len(parts) == 4, len(parts)
    out = parts[0]
    for k in range(3):
        rank_line, rest = parts[k + 1].split("</div>", 1)
        out += ('<div class="feat-rank">' + rank_line + "</div>\n          <!--art:feat-->"
                f'<div class="art art-feat" aria-hidden="true">{feats[k]}</div><!--/art-->' + rest)
    html = out
    # cards: match the article that contains each repo link
    for key, fn in CARDS.items():
        idx = html.find(key)
        assert idx > 0, key
        a = html.rfind('<article class="card rv">', 0, idx)
        assert a > 0, key
        ins = a + len('<article class="card rv">')
        html = html[:ins] + f'\n        <!--art:card--><div class="art" aria-hidden="true">{fn()}</div><!--/art-->' + html[ins:]
    # hero: wrap the At-a-glance card in a column with the rotating showcase above it
    a = html.index('<aside class="hero-card rv"')
    e = html.index("</aside>", a) + len("</aside>")
    html = (html[:a] + f'<!--art:hero--><div class="hero-right">{showcase()}<!--/art-->' + html[a:e]
            + "<!--art:heroend--></div><!--/art-->" + html[e:])
    html = html.replace("</style>", "<!--art:css-->" + CSS + "<!--/art-->\n</style>", 1)
    html = html.replace("</body>", "<!--art:js-->" + JS + "<!--/art-->\n</body>", 1)
    INDEX.write_text(html, encoding="utf-8")
    print("ok; false-win markers on sequential chart:", n_false)


if __name__ == "__main__":
    main()
