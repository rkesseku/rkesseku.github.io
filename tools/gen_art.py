"""Generate animated SVG art and insert it into the portfolio site's index.html.

Idempotent: every inserted block sits between <!--art:...--> markers and is replaced on rerun.
"""
import math
import random
import re
import sys
from pathlib import Path

INDEX = Path(sys.argv[1] if len(sys.argv) > 1 else r"C:\Users\rkesseku\GitHub\rkesseku.github.io\index.html")

ACC, ACC2, GREEN, BLUE, RED = "#FF6B35", "#FF8A5C", "#059669", "#0891B2", "#DC2626"
LINE, DIM, MUTE = "#E2E8F0", "#CBD5E1", "#64748B"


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
    b.append(draw(path, "#0F172A", dur, 0.04, 0.78, width=1.5))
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
    b.append(f'<rect x="162" y="16" width="38" height="40" rx="5" fill="#F1F5F9" stroke="{DIM}"/>')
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
        b.append(f'<rect x="{x:.1f}" y="30" width="15" height="15" rx="3" fill="#F1F5F9" stroke="{DIM}"/>')
        if missed:
            b.append(f'<rect x="{x:.1f}" y="30" width="15" height="15" rx="3" fill="none" stroke="{ACC}" '
                     f'stroke-dasharray="2 2" opacity="0">{appear(t, dur)}</rect>')
        else:
            b.append(f'<rect x="{x:.1f}" y="30" width="15" height="15" rx="3" fill="{ACC}" opacity="0">{appear(t, dur)}</rect>')
            b.append(f'<path d="M{x + 3.5:.1f} 20 l3 3 l5 -6" fill="none" stroke="{GREEN}" stroke-width="1.6" '
                     f'stroke-linecap="round" stroke-linejoin="round" opacity="0">{appear(t + 0.03, dur)}</path>')
    b.append(f'<rect y="12" width="2" height="48" rx="1" fill="#0F172A" opacity=".5">'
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
        b.append(f'<rect x="{x}" y="{y}" width="20" height="24" rx="3" fill="#F1F5F9" stroke="{DIM}"/>'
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
    b.append(f'<text x="18" y="26" {mono} fill="#334155" clip-path="url(#sqlc1)"><tspan fill="{ACC}">SELECT</tspan> region, SUM(sales)</text>')
    b.append(f'<text x="18" y="44" {mono} fill="#334155" clip-path="url(#sqlc2)"><tspan fill="{ACC}">FROM</tspan> orders <tspan fill="{ACC}">GROUP BY</tspan> 1</text>')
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
        b.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.6" fill="#94A3B8"/>')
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
        col = ACC if k < 4 else "#94A3B8"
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
         draw(hist, "#334155", dur, 0.04, 0.5, width=1.5),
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
         draw(curve, "#334155", dur, 0.04, 0.55, width=1.6),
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
    b.append(f'<rect x="210" y="12" width="56" height="48" rx="5" fill="#F1F5F9" stroke="{DIM}"/>')
    for k, w in enumerate((40, 34, 42, 26)):
        t0 = 0.1 + k * 0.15
        b.append(f'<rect x="218" y="{21 + k * 9}" height="3.5" rx="1.75" fill="{MUTE if k else ACC}" width="0">'
                 + anim("width", [0, 0, w, w, 0], [0, t0, t0 + 0.12, 0.9, 0.95], 6) + "</rect>")
    b.append(f'<text x="276" y="40" font-family="JetBrains Mono, monospace" font-size="8" fill="{MUTE}">brief</text>')
    return svg("0 0 320 72", "".join(b), "Specialized agents orbiting an orchestrator and writing a cited brief")


def feat_agents():
    """Planner fans out to four specialists; their evidence flows into a cited report that a checker approves."""
    dur = POSTER['d'] = 7.0
    b = []
    px, py = 20, 60
    spec = [(84, 18, BLUE), (84, 46, GREEN), (84, 74, ACC2), (84, 102, MUTE)]
    for k, (x, y, col) in enumerate(spec):
        t0 = 0.06 + k * 0.05
        b.append(draw(f"M{px + 8} {py} C52 {py} 56 {y} {x - 7} {y}", DIM, dur, t0, t0 + 0.1, width=1.2))
        b.append(f'<circle cx="{x}" cy="{y}" r="6.5" fill="{col}" opacity="0">{appear(t0 + 0.1, dur)}</circle>')
        t1 = 0.3 + k * 0.05
        b.append(draw(f"M{x + 7} {y} C130 {y} 128 60 150 60", DIM, dur, t1, t1 + 0.1, width=1.2))
        b.append(f'<text x="{x + 12}" y="{y - 6}" font-family="JetBrains Mono, monospace" font-size="7.5" '
                 f'fill="{MUTE}" opacity="0">T{k + 1}{appear(t1, dur)}</text>')
    b.append(f'<circle cx="{px}" cy="{py}" r="8" fill="{ACC}"/><circle cx="{px}" cy="{py}" r="8" fill="none" '
             f'stroke="{ACC}">' + anim("r", [8, 20], [0, 1], 2.4) + anim("opacity", [.7, 0], [0, 1], 2.4) + "</circle>")
    b.append(f'<rect x="152" y="30" width="58" height="60" rx="5" fill="#F1F5F9" stroke="{DIM}"/>')
    for k, w in enumerate((40, 32, 42, 28)):
        t0 = 0.5 + k * 0.05
        y = 40 + k * 11
        b.append(f'<rect x="160" y="{y}" height="3.5" rx="1.75" fill="{MUTE}" width="0">'
                 + anim("width", [0, 0, w, w, 0], [0, t0, t0 + 0.06, 0.92, 0.96], dur) + "</rect>")
        b.append(f'<rect x="{162 + w}" y="{y - 1}" width="7" height="5.5" rx="1.5" fill="{ACC}" opacity="0">'
                 f'{appear(t0 + 0.06, dur)}</rect>')
    b.append(f'<circle cx="222" cy="30" r="9" fill="#fff" stroke="{GREEN}" stroke-width="1.4" opacity="0">'
             f'{appear(0.76, dur)}</circle>')
    b.append(f'<path d="M217.5 30 l3.2 3.2 l5.6 -6.4" fill="none" stroke="{GREEN}" stroke-width="1.8" '
             f'stroke-linecap="round" stroke-linejoin="round" opacity="0">{appear(0.78, dur)}</path>')
    b.append(f'<text x="152" y="108" font-family="JetBrains Mono, monospace" font-size="8.5" fill="{GREEN}" '
             f'opacity="0">every number traced{appear(0.8, dur)}</text>')
    return svg("0 0 240 120", "".join(b),
               "Animated diagram of a planner dispatching specialist agents whose cited evidence passes a checker")


def feat_judge():
    """An LLM judge scans summaries; its flags line up with the ones experts rated unfaithful."""
    dur = POSTER['d'] = 7.0
    widths = [118, 96, 130, 104, 122, 88]
    expert = {1, 3, 4}
    judge = {1, 3, 4, 5}
    b = [f'<text x="168" y="12" font-family="JetBrains Mono, monospace" font-size="7.5" fill="{MUTE}" '
         f'letter-spacing=".06em">EXPERT</text>',
         f'<text x="204" y="12" font-family="JetBrains Mono, monospace" font-size="7.5" fill="{MUTE}" '
         f'letter-spacing=".06em">JUDGE</text>']
    for r, w in enumerate(widths):
        y = 22 + r * 14
        b.append(f'<rect x="10" y="{y}" width="{w}" height="7" rx="3.5" fill="{DIM}"/>')
        if r in expert:
            b.append(f'<circle cx="183" cy="{y + 3.5}" r="3.5" fill="{MUTE}"/>')
        t0 = 0.08 + r * 0.1
        if r in judge:
            col = RED if r in expert else ACC2
            b.append(f'<g opacity="0" stroke="{col}" stroke-width="1.7" stroke-linecap="round">'
                     f'<path d="M{213} {y} l7 7 M{220} {y} l-7 7"/>{appear(t0 + 0.06, dur)}</g>')
        else:
            b.append(f'<path d="M{212} {y + 3.5} l3 3 l5 -6" fill="none" stroke="{GREEN}" stroke-width="1.5" '
                     f'stroke-linecap="round" opacity="0">{appear(t0 + 0.06, dur)}</path>')
    b.append(f'<rect x="6" width="150" height="12" rx="3" fill="{ACC}" fill-opacity=".1" stroke="{ACC}" '
             f'stroke-opacity=".5">' + anim("y", [20, 20, 90, 90], [0, 0.08, 0.68, 1], dur)
             + anim("opacity", [0, 1, 1, 0, 0], [0, 0.06, 0.7, 0.74, 1], dur) + "</rect>")
    b.append(f'<text x="10" y="114" font-family="JetBrains Mono, monospace" font-size="8.5" fill="{GREEN}" '
             f'opacity="0">12 of 13 unfaithful caught{appear(0.76, dur)}</text>')
    return svg("0 0 240 120", "".join(b),
               "Animated diagram of an LLM judge flagging the same summaries that expert reviewers rated unfaithful")


def feat_mlops():
    dur = POSTER['d'] = 7.0
    b = [f'<line x1="14" y1="104" x2="226" y2="104" stroke="{LINE}"/>']
    for x in range(14, 227, 21):
        b.append(f'<line x1="{x}" y1="101" x2="{x}" y2="107" stroke="{LINE}"/>')
    b.append(draw("M14 24 C70 30 140 52 226 88", MUTE, dur, 0.05, 0.7, width=1.4))
    b.append(draw("M14 24 L84 50 L84 28 L154 54 L154 31 L226 56", GREEN, dur, 0.05, 0.7, width=2))
    for x, y, f in ((84, 28, 0.33), (154, 31, 0.66)):
        t0 = 0.05 + 0.65 * f
        b.append(f'<circle cx="{x}" cy="{y}" r="4" fill="{ACC}" opacity="0">{appear(t0, dur)}</circle>')
        b.append(f'<circle cx="{x}" cy="{y}" r="4" fill="none" stroke="{ACC}" opacity="0">'
                 + anim("r", [4, 4, 16, 16], [0, t0, t0 + 0.12, 1], dur)
                 + anim("opacity", [0, 0, .8, 0, 0], [0, t0, t0 + 0.01, t0 + 0.12, 1], dur) + "</circle>")
    b.append(f'<text x="170" y="48" font-family="JetBrains Mono, monospace" font-size="9" fill="{GREEN}" opacity="0">retrained{appear(0.72, dur)}</text>'
             f'<text x="186" y="98" font-family="JetBrains Mono, monospace" font-size="9" fill="{MUTE}" opacity="0">frozen{appear(0.72, dur)}</text>'
             f'<text x="14" y="14" font-family="JetBrains Mono, monospace" font-size="8.5" fill="{MUTE}" letter-spacing=".06em">DEFAULTS CAUGHT</text>')
    return svg("0 0 240 120", "".join(b), "Animated chart of a frozen model decaying while retrained models recover")


def feat_readmit():
    dur = POSTER['d'] = 7.0
    b = [f'<line x1="12" y1="108" x2="150" y2="108" stroke="{LINE}"/>']
    hs = [74, 66, 59, 54, 48, 43, 40, 37, 34, 30, 27, 25, 22, 21, 19, 17, 16, 14, 13, 11]
    for k, h in enumerate(hs):
        t0 = 0.04 + k * 0.018
        x = 14 + k * 6.8
        col = ACC if k < 4 else "#94A3B8"
        b.append(f'<rect x="{x:.1f}" width="4.6" rx="1.2" fill="{col}" y="108" height="0">'
                 + anim("height", [0, 0, h, h, 0], [0, t0, t0 + 0.06, 0.92, 0.96], dur)
                 + anim("y", [108, 108, 108 - h, 108 - h, 108], [0, t0, t0 + 0.06, 0.92, 0.96], dur) + "</rect>")
    bx0, bx1, by0, by1 = 164, 228, 108, 24
    b.append(f'<path d="M{bx0} {by1} V{by0} H{bx1}" fill="none" stroke="{LINE}"/>')
    b.append(f'<path d="M{bx0} {by0} L{bx1} {by1}" stroke="{DIM}" stroke-dasharray="2 3"/>')
    b.append(draw(f"M{bx0} {by0} C172 64 190 44 {bx1} {by1}", ACC, dur, 0.45, 0.7, width=2))
    gx, gy = bx0 + 0.2 * (bx1 - bx0), by0 - 0.42 * (by0 - by1)
    b.append(f'<g opacity="0"><path d="M{gx:.1f} {by0} V{gy:.1f} H{bx0}" fill="none" stroke="{ACC}" stroke-opacity=".5" stroke-dasharray="2 2"/>'
             f'<circle cx="{gx:.1f}" cy="{gy:.1f}" r="3.5" fill="{ACC}"/>{appear(0.62, dur)}</g>')
    b.append(f'<text x="182" y="18" font-family="JetBrains Mono, monospace" font-size="9" fill="{ACC}" opacity="0">20% → 42%{appear(0.66, dur)}</text>'
             f'<text x="12" y="14" font-family="JetBrains Mono, monospace" font-size="8.5" fill="{MUTE}" letter-spacing=".06em">RISK RANK</text>')
    return svg("0 0 240 120", "".join(b), "Animated chart of patients ranked by readmission risk, the top fifth reaching 42 percent of readmissions")


def feat_fraud():
    dur = POSTER['d'] = 7.0
    x0, x1, y0, y1 = 18, 226, 100, 22
    steps = list(range(35, 50))
    X = lambda st: x0 + (st - 35) * (x1 - x0) / 14
    Y = lambda v: y0 - v * (y0 - y1)
    frozen = [.86, .9, .88, .92, .87, .91, .89, .9, .04, .02, .03, .01, .02, .03, .02]
    retrain = [.86, .9, .88, .92, .87, .91, .89, .9, .06, .22, .41, .55, .58, .52, .6]
    path = lambda vals: "M" + " L".join(f"{X(st):.1f} {Y(v):.1f}" for st, v in zip(steps, vals))
    b = [f'<line x1="{x0}" y1="{y0}" x2="{x1}" y2="{y0}" stroke="{LINE}"/>']
    xm = (X(42) + X(43)) / 2
    b.append(f'<g opacity="0"><line x1="{xm:.1f}" y1="{y1 - 8}" x2="{xm:.1f}" y2="{y0}" stroke="{RED}" stroke-dasharray="3 3"/>'
             f'<text x="{xm + 4:.1f}" y="{y1 - 2}" font-family="JetBrains Mono, monospace" font-size="8" fill="{RED}">dark market shut</text>'
             f'{appear(0.36, dur)}</g>')
    b.append(draw(path(frozen), MUTE, dur, 0.05, 0.55, width=1.6))
    b.append(draw(path(retrain), ACC, dur, 0.05, 0.62, width=2.2))
    b.append(f'<text x="{X(46):.1f}" y="{Y(.62) - 6:.1f}" font-family="JetBrains Mono, monospace" font-size="9" fill="{ACC}" opacity="0">retrained weekly{appear(0.64, dur)}</text>'
             f'<text x="{X(46):.1f}" y="{Y(0) - 5:.1f}" font-family="JetBrains Mono, monospace" font-size="9" fill="{MUTE}" opacity="0">frozen{appear(0.6, dur)}</text>'
             f'<text x="{x0}" y="12" font-family="JetBrains Mono, monospace" font-size="8.5" fill="{MUTE}" letter-spacing=".06em">ILLICIT CAUGHT, BY WEEK</text>')
    return svg("0 0 240 120", "".join(b), "Animated chart: detection collapses after a dark-market shutdown, and weekly retraining wins part of it back")


def card_lora():
    """Tokens in a sentence get tagged as chemicals or diseases and are returned as valid JSON."""
    dur = POSTER['d'] = 6.0
    rows = [[30, 18, 40, 24, 34, 20], [22, 44, 26, 36, 18, 28]]
    ents = {(0, 2): ACC, (0, 4): BLUE, (1, 1): BLUE, (1, 3): ACC}
    b = []
    order = sorted(ents)
    for r, widths in enumerate(rows):
        x, y = 12, 20 + r * 22
        for c, w in enumerate(widths):
            b.append(f'<rect x="{x}" y="{y}" width="{w}" height="8" rx="4" fill="{DIM}"/>')
            if (r, c) in ents:
                t0 = 0.12 + order.index((r, c)) * 0.12
                col = ents[(r, c)]
                b.append(f'<rect x="{x}" y="{y}" width="{w}" height="8" rx="4" fill="{col}" opacity="0">'
                         f'{appear(t0, dur)}</rect>')
            x += w + 5
    b.append(f'<path d="M222 34 L244 34" stroke="{DIM}" stroke-width="1.2"/>')
    b.append(f'<text x="250" y="38" font-family="JetBrains Mono, monospace" font-size="10" fill="{MUTE}">'
             f'{{ }}</text>')
    b.append(f'<path d="M276 34 l4 4 l8 -9" fill="none" stroke="{GREEN}" stroke-width="2" stroke-linecap="round" '
             f'stroke-linejoin="round" opacity="0">{appear(0.66, dur)}</path>')
    b.append(f'<text x="250" y="58" font-family="JetBrains Mono, monospace" font-size="8" fill="{GREEN}" '
             f'opacity="0">valid JSON{appear(0.7, dur)}</text>')
    return svg("0 0 320 72", "".join(b), "Words in a sentence tagged as chemicals or diseases and returned as JSON")


def card_ab():
    """An A/B estimate wanders: it crosses the naive peeking bounds but stays inside the anytime-valid band."""
    dur = POSTER['d'] = 6.5
    x0, x1, yc, s = 14, 300, 36, 0.52
    n = 60
    xs = [x0 + (x1 - x0) * i / (n - 1) for i in range(n)]

    def naive(i):
        return s * 40 / math.sqrt(1 + i * 0.55)

    def avalid(i):
        return s * 52 / math.sqrt(1 + i * 0.12)

    for seed in range(500):
        rnd = random.Random(seed)
        acc, est = 0.0, []
        for i in range(n):
            acc += rnd.gauss(0, 1)
            est.append(s * acc / (i + 1) * 30)
        cr = [i for i in range(3, n) if abs(est[i]) > naive(i) and abs(est[i - 1]) <= naive(i - 1)]
        if (2 <= len(cr) <= 3 and all(q - p >= 10 for p, q in zip(cr, cr[1:]))
                and all(abs(e) < 0.8 * avalid(i) for i, e in enumerate(est))):
            break
    band = (" ".join(f"{x:.1f},{yc - avalid(i):.1f}" for i, x in enumerate(xs)) + " "
            + " ".join(f"{x:.1f},{yc + avalid(i):.1f}" for i, x in reversed(list(enumerate(xs)))))
    b = [f'<line x1="{x0}" y1="{yc}" x2="{x1}" y2="{yc}" stroke="{DIM}" stroke-dasharray="2 3"/>',
         f'<polygon points="{band}" fill="{ACC}" fill-opacity=".08" stroke="none"/>']
    for f, col, extra in ((avalid, ACC, 'stroke-width="1.2"'), (naive, MUTE, 'stroke-dasharray="3 3"')):
        for sign in (1, -1):
            d = "M" + " L".join(f"{x:.1f} {yc - sign * f(i):.1f}" for i, x in enumerate(xs))
            b.append(f'<path d="{d}" fill="none" stroke="{col}" {extra}/>')
    b.append(draw("M" + " L".join(f"{x:.1f} {yc - e:.1f}" for x, e in zip(xs, est)), "#0F172A", dur, 0.04, 0.78,
                  width=1.4))
    for i in range(3, n):
        if abs(est[i]) > naive(i) and abs(est[i - 1]) <= naive(i - 1):
            x, y = xs[i], yc - est[i]
            b.append(f'<g opacity="0" stroke="{RED}" stroke-width="1.5" stroke-linecap="round">'
                     f'<path d="M{x - 3:.1f} {y - 3:.1f} l6 6 M{x + 3:.1f} {y - 3:.1f} l-6 6"/>'
                     f'{appear(0.04 + 0.74 * i / (n - 1), dur)}</g>')
    return svg("0 0 320 72", "".join(b),
               "An A/B test estimate crossing naive peeking bounds while staying inside anytime-valid bounds")


def card_privacy():
    """Real rows pass through a privacy shield and come out as a synthetic table, which a release gate then checks."""
    dur = 6.5
    POSTER['d'] = 0.9 * dur
    real = [[0, 1, 0, 2, 1], [1, 0, 2, 0, 0], [2, 1, 1, 0, 2], [0, 2, 0, 1, 1], [1, 0, 2, 2, 0]]
    fake = [[1, 1, 0, 2, 0], [0, 0, 2, 1, 0], [2, 1, 0, 0, 2], [0, 2, 1, 1, 1], [1, 0, 2, 0, 0]]
    pal = (DIM, BLUE, ACC)
    b = []
    for r, row in enumerate(real):
        for c, v in enumerate(row):
            b.append(f'<rect x="{14 + c * 13}" y="{8 + r * 11.5:.1f}" width="10" height="8" rx="1.5" fill="{pal[v]}" '
                     f'fill-opacity=".85"/>')
    b.append(f'<path d="M86 36 L120 36" stroke="{DIM}" stroke-width="1.2"/>')
    b.append(f'<path d="M184 36 L218 36" stroke="{DIM}" stroke-width="1.2"/>')
    shield = "M152 10 L172 17 L172 35 C172 49 163 57 152 62 C141 57 132 49 132 35 L132 17 Z"
    b.append(f'<path d="{shield}" fill="{ACC}" fill-opacity=".08" stroke="{ACC}" stroke-width="1.4"/>')
    b.append(f'<path d="{shield}" fill="none" stroke="{ACC}" opacity="0">'
             + anim("opacity", [0, 0, .8, 0, 0], [0, 0.18, 0.24, 0.4, 1], dur) + "</path>")
    b.append(f'<text x="152" y="41" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="15" '
             f'fill="{ACC}">ε</text>')
    for k in range(3):  # noise particles drifting through the shield
        y = 26 + k * 10
        b.append(f'<circle cx="92" cy="{y}" r="1.8" fill="{MUTE}" opacity="0">'
                 + anim("cx", [92, 92, 212, 212], [0, 0.08 + k * 0.05, 0.38 + k * 0.05, 1], dur)
                 + anim("opacity", [0, 0, 1, 1, 0, 0], [0, 0.08 + k * 0.05, 0.12 + k * 0.05, 0.34 + k * 0.05,
                                                         0.38 + k * 0.05, 1], dur) + "</circle>")
    for r, row in enumerate(fake):
        t0 = 0.4 + r * 0.05
        for c, v in enumerate(row):
            b.append(f'<rect x="{224 + c * 13}" y="{8 + r * 11.5:.1f}" width="10" height="8" rx="1.5" fill="{pal[v]}" '
                     f'fill-opacity=".85" opacity="0">{appear(t0, dur)}</rect>')
    b.append(f'<text x="306" y="40" font-family="JetBrains Mono, monospace" font-size="8" fill="{MUTE}" '
             f'opacity="0">gate{appear(0.7, dur)}</text>')
    return svg("0 0 320 72", "".join(b),
               "Real patient rows pass through a privacy shield and become a synthetic table checked by a release gate")


# ───────────────────────────── hero showcase scenes (460 x 250, light card) ─────────────────────────────
MONO = 'font-family="JetBrains Mono, monospace"'
INK, SUB, FAINT, GRIDL, PANEL, PB = "#0F172A", "#475569", "#94A3B8", "#E2E8F0", "#F8FAFC", "#E2E8F0"
INDIGO, VIOLET, PINK, TEAL, CYAN, AMBER, EMER, ROSE, ORANGE = (
    "#4F46E5", "#7C3AED", "#EC4899", "#0D9488", "#06B6D4", "#F59E0B", "#10B981", "#E11D48", "#FF6B35")
HT = 7.4  # scene timeline (s); the showcase moves on at 6.8 s, so a scene is always seen finished, never restarting
EASE = ".45 0 .2 1"
DASH34, B600, B700 = 'stroke-dasharray="3 4"', 'font-weight="600"', 'font-weight="700"'
MID600, MID700, END600 = 'text-anchor="middle" ' + B600, 'text-anchor="middle" ' + B700, 'text-anchor="end" ' + B600
END700 = 'text-anchor="end" ' + B700


def kf(attr, frames, mode="spline", tag="animate", extra=""):
    """SMIL animation from (seconds, value) keyframes, held before the first and after the last frame."""
    fr = [(float(t), v) for t, v in frames]
    if fr[0][0] > 0:
        fr.insert(0, (0.0, fr[0][1]))
    if fr[-1][0] < HT:
        fr.append((HT, fr[-1][1]))
    for (a, _), (b, _) in zip(fr, fr[1:]):
        assert b > a, (attr, fr)
    last = len(fr) - 1
    kt = ";".join("0" if i == 0 else "1" if i == last else f"{t / HT:.4f}" for i, (t, _) in enumerate(fr))
    vals = ";".join(str(v) for _, v in fr)
    if mode == "spline":
        m = f'calcMode="spline" keySplines="{";".join([EASE] * last)}"'
    else:
        m = f'calcMode="{mode}"'
    return (f'<{tag} attributeName="{attr}" values="{vals}" keyTimes="{kt}" dur="{HT}s" '
            f'repeatCount="indefinite" {m} {extra}/>')


def move(frames, mode="spline"):
    return kf("transform", [(t, f"{x:.1f} {y:.1f}") for t, (x, y) in frames], mode, tag="animateTransform",
              extra='type="translate"')


def fade(t, d=0.35, to=1):
    return kf("opacity", [(t, 0), (t + d, to)])


def win(t0, t1=None):
    """Visible from t0 until t1 (discrete), for counters and status text."""
    fr = ([(0, 0)] if t0 > 0 else []) + [(max(t0, 0), 1)] + ([(t1, 0)] if t1 is not None else [])
    return kf("opacity", fr, mode="discrete")


def dash(d, color, t0, t1, w=1.6, extra=""):
    return (f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" '
            f'stroke-linejoin="round" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1" {extra}>'
            + kf("stroke-dashoffset", [(t0, 1), (t1, 0)], mode="linear") + "</path>")


def ride(d, t0, t1, inner):
    """A group that travels along path d between t0 and t1 (by arc length, in step with dash())."""
    return (f'<g opacity="0">{inner}<animateMotion path="{d}" dur="{HT}s" repeatCount="indefinite" calcMode="linear" '
            f'keyPoints="0;0;1;1" keyTimes="0;{t0 / HT:.4f};{t1 / HT:.4f};1"/>'
            + kf("opacity", [(max(t0 - 0.02, 0.01), 0), (t0 + 0.05, 1)]) + "</g>")


def P(pts, close=False):
    return "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + (" Z" if close else "")


def text(x, y, s, size=9.5, fill=INK, extra=""):
    return f'<text x="{x:.1f}" y="{y:.1f}" {MONO} font-size="{size}" fill="{fill}" {extra}>{s}</text>'


def panel(x, y, w, h, rx=12, fill="#FFFFFF"):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{PB}"/>'


def grad(gid, stops, x2=1, y2=0):
    s = "".join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{a}"/>' for o, c, a in stops)
    return f'<linearGradient id="{gid}" x1="0" y1="0" x2="{x2}" y2="{y2}">{s}</linearGradient>'


def scene_forecast():
    """Classical additive decomposition (2x12 moving-average trend, monthly seasonal means, residual) of a monthly
    demand series, recombined into a 12-month forecast with 80/95% intervals and checked against held-out months."""
    import numpy as np
    rng = np.random.default_rng(12)
    n, h = 60, 12
    N = n + h
    t = np.arange(N)
    y = 100 + 0.9 * t + 6 * np.sin(t / 14) + 12 * np.sin(2 * np.pi * t / 12) + 5 * np.cos(4 * np.pi * t / 12) \
        + rng.normal(0, 3.2, N)
    yo = y[:n]
    wts = np.r_[0.5, np.ones(11), 0.5] / 12
    valid = np.arange(6, n - 6)
    tr = np.full(n, np.nan)
    tr[valid] = [float(np.dot(yo[i - 6:i + 7], wts)) for i in valid]
    det = yo - tr
    seas = np.array([np.nanmean(det[m::12]) for m in range(12)])
    seas -= seas.mean()
    S = seas[t % 12]
    resid = yo - tr - S[:n]
    coef = np.polyfit(valid[-24:], tr[valid[-24:]], 1)
    fc = np.polyval(coef, t[n:]) + S[n:]
    sig = float(np.nanstd(resid[valid]))
    steps = np.arange(1, h + 1)
    half95 = 1.96 * sig * np.sqrt(1 + 0.15 * steps)
    half80 = 1.28 * sig * np.sqrt(1 + 0.15 * steps)
    mape = float(np.mean(np.abs(y[n:] - fc) / y[n:]) * 100)
    cover = int(np.sum(np.abs(y[n:] - fc) <= half95))
    L, R, B, Tp = 26, 292, 206, 40
    w0 = n - 30  # main chart zooms to the last 30 months so the forecast horizon has room
    lo_v, hi_v = min(y[w0:].min(), (fc - half95).min()) - 3, max(y[w0:].max(), (fc + half95).max()) + 3
    sx = lambda i: L + (i - w0) / (N - 1 - w0) * (R - L)
    sy = lambda v: B - (v - lo_v) / (hi_v - lo_v) * (B - Tp)
    b = ["<defs>" + grad("hsfLine", [(0, INDIGO, 1), (1, VIOLET, 1)]) + "</defs>", panel(14, 14, 290, 222)]
    b.append(text(26, 30, "monthly demand", 8.5, SUB))
    for k in range(4):
        yy = Tp + k * (B - Tp) / 3
        b.append(f'<line x1="{L}" x2="{R}" y1="{yy:.1f}" y2="{yy:.1f}" stroke="{GRIDL}" {DASH34 if k < 3 else ""}/>')
    fx = sx(n - 0.5)
    b.append(f'<g opacity="0">{fade(2.7, 0.3)}<line x1="{fx:.1f}" x2="{fx:.1f}" y1="{Tp - 4}" y2="{B}" stroke="{FAINT}" stroke-dasharray="2 3"/>'
             f'{text(fx + 4, Tp + 4, "forecast →", 7.5, SUB)}</g>')
    obs = P([(sx(i), sy(yo[i])) for i in range(w0, n)])
    b.append(dash(obs, "url(#hsfLine)", 0.2, 1.4, w=1.8))
    b.append(dash(P([(sx(i), sy(tr[i])) for i in valid if i >= w0]), VIOLET, 1.5, 2.2, w=1.4, extra='stroke-opacity=".6"'))
    # forecast fan: both bands open out from the point forecast
    fpts = [(sx(n - 1), sy(yo[-1]))] + [(sx(n + j), sy(v)) for j, v in enumerate(fc)]

    def fan(half, scale):
        up = [(sx(n - 1), sy(yo[-1]))] + [(sx(n + j), sy(fc[j] + scale * half[j])) for j in range(h)]
        dn = [(sx(n + j), sy(fc[j] - scale * half[j])) for j in reversed(range(h))]
        return P(up + dn, close=True)
    for half, col, a, t0 in ((half95, PINK, ".14", 3.3), (half80, PINK, ".22", 3.5)):
        b.append(f'<path d="{fan(half, 0)}" fill="{col}" fill-opacity="{a}" opacity="0">'
                 f'{kf("d", [(t0, fan(half, 0)), (t0 + 0.6, fan(half, 1))])}{fade(t0, 0.15)}</path>')
    b.append(dash(P(fpts), PINK, 3.0, 3.6, w=2.2))
    for j in range(h):
        t0 = 4.3 + 0.08 * j
        b.append(f'<circle cx="{sx(n + j):.1f}" cy="{sy(y[n + j]):.1f}" r="0" fill="#FFFFFF" stroke="{INK}" stroke-width="1.5">'
                 + kf("r", [(t0, 0), (t0 + 0.15, 4), (t0 + 0.3, 2.8)]) + "</circle>")
    b.append(f'<g opacity="0">{fade(5.4, 0.3)}{text(26, 226, f"backtest MAPE {mape:.1f}%", 9, EMER, B600)}'
             f'{text(292, 226, f"{cover}/{h} inside 95% band", 8.5, SUB, "text-anchor=" + chr(34) + "end" + chr(34))}</g>')
    # decomposition panels
    comps = [("trend", VIOLET, [(i, tr[i]) for i in valid], 1.5, 2.2),
             ("seasonal", TEAL, [(i, S[i]) for i in range(n)], 1.8, 2.5),
             ("residual", AMBER, [(i, resid[i]) for i in valid], 2.1, 2.6)]
    for k, (name, col, pts, t0, t1) in enumerate(comps):
        py0 = 14 + k * 76
        b.append(panel(312, py0, 134, 70, rx=10))
        b.append(text(320, py0 + 14, name, 8, SUB))
        vs = [v for _, v in pts]
        lo, hi = min(vs), max(vs)
        if name != "trend":
            m = max(abs(lo), abs(hi))
            lo, hi = -m, m
        px = lambda i: 320 + i / (n - 1) * 118
        py = lambda v: py0 + 62 - (v - lo) / (hi - lo + 1e-9) * 40
        if name == "residual":
            zero = py(0)
            b.append(f'<line x1="320" x2="438" y1="{zero:.1f}" y2="{zero:.1f}" stroke="{GRIDL}"/>')
            for j, (i, v) in enumerate(pts):
                tt = t0 + (t1 - t0) * j / len(pts)
                b.append(f'<line x1="{px(i):.1f}" x2="{px(i):.1f}" y1="{zero:.1f}" y2="{py(v):.1f}" stroke="{col}" '
                         f'stroke-width="1.6" stroke-linecap="round" opacity="0">{fade(tt, 0.1)}</line>')
        else:
            b.append(dash(P([(px(i), py(v)) for i, v in pts]), col, t0, t1, w=1.8))
    return svg("0 0 460 250", "".join(b), "Monthly demand decomposed into trend, seasonality and residual, then forecast "
               "12 months ahead with 80 and 95 percent intervals and checked against held-out data", poster=6.6)


def scene_pca():
    """A 3-D view of patient features rotates, then the cloud is flattened onto its first two principal components
    (computed from all five standardised features); the scree plot shows how much variance two components keep."""
    import numpy as np
    rng = np.random.default_rng(5)
    means = [(0, 0, 0, 0, 0), (2.3, 1.1, -1.7, 0.9, 0.2), (-1.3, 2.5, 1.5, -1.1, 0.6)]
    X, lab = [], []
    for g, mu in enumerate(means):
        latent = rng.normal(0, 1, (30, 1))
        X.append(np.array(mu) + 0.55 * latent @ rng.normal(0, 1, (1, 5)) + rng.normal(0, 0.55, (30, 5)))
        lab += [g] * 30
    X = np.vstack(X)
    Z = (X - X.mean(0)) / X.std(0)
    U, Sv, Vt = np.linalg.svd(Z, full_matrices=False)
    evr = Sv ** 2 / (Sv ** 2).sum()
    sc = Z @ Vt[:2].T
    sc = sc / np.abs(sc).max(0) * [118, 82]
    CX, CY, s, phi = 157, 128, 30, 0.38
    K = 16
    TH = [0.25 + 1.6 * math.pi * k / (K - 1) for k in range(K)]
    TT = [0.4 + 3.0 * k / (K - 1) for k in range(K)]
    TF0, TF1 = 3.6, 4.4

    def proj(p, th):
        x, y, z = p
        x2, z2 = x * math.cos(th) + z * math.sin(th), -x * math.sin(th) + z * math.cos(th)
        y2, d = y * math.cos(phi) - z2 * math.sin(phi), y * math.sin(phi) + z2 * math.cos(phi)
        return CX + s * x2, CY - s * y2, d
    cols = [INDIGO, TEAL, PINK]
    b = [panel(14, 14, 290, 222)]
    b.append(text(26, 30, "patient features · 5 dims", 8.5, SUB))
    b.append(f'<g opacity="0">{win(0, TF0)}{text(292, 30, "3-D view of 3 features", 8, VIOLET, END600)}</g>')
    b.append(f'<g opacity="0">{win(TF0)}{text(292, 30, "PCA projection", 8, VIOLET, END600)}</g>')
    # rotating axis triad, replaced by principal axes after flattening
    for k, name in enumerate(("age", "visits", "meds")):
        e = [0, 0, 0]
        e[k] = 2.4
        ends = [proj(e, th) for th in TH]
        ax_fr = [(t, round(p[0], 1)) for t, p in zip(TT, ends)]
        ay_fr = [(t, round(p[1], 1)) for t, p in zip(TT, ends)]
        b.append(f'<g>{kf("opacity", [(TF0 - 0.4, 1), (TF0, 0)])}'
                 f'<line x1="{CX}" y1="{CY}" x2="{ends[0][0]:.1f}" y2="{ends[0][1]:.1f}" stroke="{FAINT}" stroke-width="1.2">'
                 f'{kf("x2", ax_fr, mode="linear")}{kf("y2", ay_fr, mode="linear")}</line>'
                 f'<text x="{ends[0][0]:.1f}" y="{ends[0][1]:.1f}" {MONO} font-size="7.5" fill="{SUB}">{name}'
                 f'{kf("x", ax_fr, mode="linear")}{kf("y", ay_fr, mode="linear")}</text></g>')
    b.append(f'<g opacity="0">{fade(TF1 - 0.2, 0.4)}'
             f'<line x1="{CX - 126}" x2="{CX + 126}" y1="{CY}" y2="{CY}" stroke="{GRIDL}"/>'
             f'<line x1="{CX}" x2="{CX}" y1="{CY - 90}" y2="{CY + 90}" stroke="{GRIDL}"/>'
             f'{text(CX + 126, CY - 4, f"PC1 {evr[0] * 100:.0f}%", 7.5, SUB, "text-anchor=" + chr(34) + "end" + chr(34))}'
             f'{text(CX + 4, CY - 82, f"PC2 {evr[1] * 100:.0f}%", 7.5, SUB)}</g>')
    order = np.argsort([proj(p, TH[0])[2] for p in Z[:, :3]])
    for i in order:
        pts = [proj(Z[i, :3], th) for th in TH]
        px, py = sc[i]
        fx, fy = CX + px, CY - py
        fr_x = [(t, round(p[0], 1)) for t, p in zip(TT, pts)] + [(TF0, round(pts[-1][0], 1)), (TF1, round(fx, 1))]
        fr_y = [(t, round(p[1], 1)) for t, p in zip(TT, pts)] + [(TF0, round(pts[-1][1], 1)), (TF1, round(fy, 1))]
        fr_r = [(t, round(2.3 + 0.45 * (p[2] + 2), 2)) for t, p in zip(TT, pts)] + [(TF0, round(2.3 + 0.45 * (pts[-1][2] + 2), 2)), (TF1, 3.2)]
        b.append(f'<circle cx="{pts[0][0]:.1f}" cy="{pts[0][1]:.1f}" r="3" fill="#94A3B8" fill-opacity=".85" stroke="#FFFFFF" stroke-width=".8" opacity="0">'
                 f'{kf("cx", fr_x, mode="linear")}{kf("cy", fr_y, mode="linear")}{kf("r", fr_r, mode="linear")}'
                 f'{kf("fill", [(TF0, "#94A3B8"), (TF1, cols[lab[i]])])}{fade(0.1 + 0.3 * random.Random(int(i)).random(), 0.25)}</circle>')
    # scree plot
    b.append(panel(312, 14, 134, 222))
    b.append(text(322, 30, "explained variance", 8.5, SUB))
    BL, BB, BH = 326, 176, 120
    for k, v in enumerate(evr):
        x = BL + k * 22
        t0 = TF1 + 0.08 * k
        hgt = round(v / evr[0] * BH, 1)
        col = VIOLET if k < 2 else "#CBD5E1"
        b.append(f'<rect x="{x}" y="{BB}" width="15" height="0" rx="3" fill="{col}">'
                 + kf("y", [(t0, BB), (t0 + 0.45, round(BB - hgt, 1))]) + kf("height", [(t0, 0), (t0 + 0.45, hgt)]) + "</rect>")
        b.append(text(x + 7.5, BB + 12, f"PC{k + 1}", 7, SUB, 'text-anchor="middle"'))
    cum = np.cumsum(evr)
    cpts = [(BL + 7.5 + k * 22, BB - c * BH) for k, c in enumerate(cum)]
    b.append(dash(P(cpts), PINK, TF1 + 0.5, TF1 + 1.0, w=1.8))
    for k, (x, y) in enumerate(cpts):
        b.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.6" fill="#FFFFFF" stroke="{PINK}" stroke-width="1.6" opacity="0">{fade(TF1 + 0.5 + 0.1 * k, 0.12)}</circle>')
    b.append(f'<g opacity="0">{fade(TF1 + 1.1, 0.3)}{text(322, 206, f"PC1+PC2 keep {cum[1] * 100:.0f}%", 8.5, EMER, B600)}'
             f'{text(322, 220, "of the variance", 8, SUB)}</g>')
    for g, (col, nm) in enumerate(zip(cols, ("cohort A", "cohort B", "cohort C"))):
        b.append(f'<g opacity="0">{fade(TF1, 0.3)}<circle cx="{30 + g * 62}" cy="222" r="3.2" fill="{col}"/>{text(37 + g * 62, 225, nm, 7.5, SUB)}</g>')
    return svg("0 0 460 250", "".join(b), "A rotating 3-D cloud of patient features is flattened onto its first two "
               "principal components, separating three cohorts, with a scree plot of explained variance", poster=6.6)


def _segs(cs):
    try:
        return [s for s in cs.allsegs[0] if len(s) > 2]
    except Exception:
        out = []
        for p in cs.get_paths():
            out += [s for s in p.to_polygons(closed_only=False) if len(s) > 2]
        return out


def _resample(seg, n):
    import numpy as np
    seg = np.asarray(seg)
    if seg[0, 0] > seg[-1, 0]:
        seg = seg[::-1]
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(seg, axis=0).T))]
    s = np.linspace(0, d[-1], n)
    return np.c_[np.interp(s, d, seg[:, 0]), np.interp(s, d, seg[:, 1])]


def scene_optim():
    """A training dashboard (loss curves, early stopping, confusion matrix), beside a neural network whose decision
    boundary takes shape on two-moons data (regions, boundaries and accuracies come from real training snapshots)."""
    import warnings
    import numpy as np
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from sklearn.datasets import make_moons
    from sklearn.neural_network import MLPClassifier
    warnings.filterwarnings("ignore")
    # left: training dashboard from a real run (per-epoch train/validation loss, early stopping, confusion matrix)
    from sklearn.datasets import make_classification
    from sklearn.metrics import log_loss, confusion_matrix
    Xc, yc = make_classification(n_samples=2400, n_features=14, n_informative=6, n_redundant=2, class_sep=0.9,
                                 flip_y=0.04, weights=[0.62], random_state=7)
    Xt, yt, Xv, yv = Xc[:700], yc[:700], Xc[1200:], yc[1200:]
    net = MLPClassifier((64, 32), activation="relu", solver="adam", learning_rate_init=0.003, alpha=1e-5, random_state=2)
    tl, vl, snaps_ = [], [], []
    for ep in range(90):
        net.partial_fit(Xt, yt, classes=[0, 1])
        tl.append(log_loss(yt, net.predict_proba(Xt)))
        vl.append(log_loss(yv, net.predict_proba(Xv)))
        snaps_.append(net.predict(Xv))
    best = int(np.argmin(vl))
    print('train dashboard: best epoch', best + 1, 'val loss min', round(min(vl), 3), 'end', round(vl[-1], 3))
    cm = confusion_matrix(yv, snaps_[best])
    acc_b = (snaps_[best] == yv).mean()
    prec = cm[1, 1] / max(cm[:, 1].sum(), 1)
    rec = cm[1, 1] / max(cm[1, :].sum(), 1)
    b = [panel(14, 14, 244, 222)]
    b.append(text(26, 30, "training run", 8.5, SUB))
    CL, CR, CT, CB = 30, 246, 42, 122
    top = max(max(tl), max(vl)) * 1.05
    ex = lambda e: CL + e / 89 * (CR - CL)
    ey = lambda v: CB - v / top * (CB - CT)
    for k in range(3):
        yy = CT + k * (CB - CT) / 2
        b.append(f'<line x1="{CL}" x2="{CR}" y1="{yy:.1f}" y2="{yy:.1f}" stroke="{GRIDL}" {DASH34 if k < 2 else ""}/>')
    for series, col, lab, ly in ((tl, VIOLET, "train loss", 0), (vl, PINK, "validation loss", 1)):
        b.append(dash(P([(ex(e), ey(v)) for e, v in enumerate(series)]), col, 0.4, 3.5, w=2))
    b.append(f'<g {MONO} font-size="7.5"><line x1="150" x2="160" y1="27" y2="27" stroke="{VIOLET}" stroke-width="2"/>'
             f'<text x="163" y="30" fill="{SUB}">train</text><line x1="192" x2="202" y1="27" y2="27" stroke="{PINK}" stroke-width="2"/>'
             f'<text x="205" y="30" fill="{SUB}">validation</text></g>')
    bx_, by_ = ex(best), ey(vl[best])
    b.append(f'<g opacity="0">{fade(3.6, 0.3)}<line x1="{bx_:.1f}" x2="{bx_:.1f}" y1="{CT - 2}" y2="{CB}" stroke="{ORANGE}" stroke-dasharray="3 3" stroke-width="1.3"/>'
             f'<circle cx="{bx_:.1f}" cy="{by_:.1f}" r="4" fill="{ORANGE}" stroke="#FFFFFF" stroke-width="1.5"/>'
             f'{text(bx_ + 5, CT + 8, f"early stop · epoch {best + 1}", 7.5, ORANGE, B600)}</g>')
    b.append(f'<g opacity="0">{fade(3.4, 0.3)}<rect x="{ex(best) + 1:.1f}" y="{CT}" width="{CR - ex(best) - 1:.1f}" height="{CB - CT}" fill="{PINK}" fill-opacity=".06"/>'
             f'{text(CR - 2, CB - 4, "overfitting", 7, PINK, END600)}</g>')
    b.append(text(CL, CB + 10, "epoch 1", 7, FAINT) + text(CR, CB + 10, "90", 7, FAINT, 'text-anchor="end"'))
    # confusion matrix at the best epoch
    MX, MY, MS = 56, 150, 34
    b.append(text(26, 144, "confusion · best epoch", 7.5, SUB))
    b.append(text(MX + MS, MY + 2 * MS + 10, "predicted", 7, FAINT, 'text-anchor="middle"'))
    b.append(f'<text x="44" y="{MY + MS}" {MONO} font-size="7" fill="{FAINT}" text-anchor="middle" transform="rotate(-90 44 {MY + MS})">actual</text>')
    vmax = cm.max()
    for i in range(2):
        for j in range(2):
            t0 = 3.95 + 0.15 * (2 * i + j)
            col = TEAL if i == j else ROSE
            a = 0.18 + 0.62 * cm[i, j] / vmax
            b.append(f'<rect x="{MX + j * MS}" y="{MY + i * MS}" width="{MS - 2}" height="{MS - 2}" rx="5" fill="{col}" fill-opacity="{a:.2f}" opacity="0">{fade(t0, 0.25)}</rect>')
            b.append(f'<g opacity="0">{fade(t0 + 0.1, 0.25)}{text(MX + j * MS + MS / 2 - 1, MY + i * MS + MS / 2 + 3, str(cm[i, j]), 9, INK, "text-anchor=" + chr(34) + "middle" + chr(34) + " " + B700)}</g>')
    for k, (lab, v) in enumerate((("val accuracy", acc_b), ("precision", prec), ("recall", rec))):
        t0 = 4.7 + 0.2 * k
        y = 160 + k * 22
        b.append(f'<g opacity="0">{fade(t0, 0.3)}{text(140, y, lab, 7.5, SUB)}'
                 f'<rect x="140" y="{y + 4}" width="104" height="5" rx="2.5" fill="{GRIDL}"/>'
                 f'<rect x="140" y="{y + 4}" width="0" height="5" rx="2.5" fill="{EMER if k == 0 else VIOLET}">'
                 + kf("width", [(t0, 0), (t0 + 0.5, round(104 * v, 1))]) + "</rect>"
                 f'{text(244, y, f"{v:.2f}", 8, EMER if k == 0 else INK, END700)}</g>')
    # right: two-moons classifier, boundary snapshots from real training
    Xm, ym = make_moons(n_samples=72, noise=0.12, random_state=3)
    mx0, mx1, my0, my1 = -1.35, 2.35, -0.85, 1.35
    PL, PR, PB_, PT = 276, 444, 222, 30
    mxs = lambda x: PL + (x - mx0) / (mx1 - mx0) * (PR - PL)
    mys = lambda y: PB_ + (y - my0) / (my1 - my0) * (PT - PB_)
    clf = MLPClassifier((16, 16), activation="tanh", solver="adam", learning_rate_init=0.02, random_state=1)
    hx, hy = np.meshgrid(np.linspace(mx0, mx1, 160), np.linspace(my0, my1, 120))
    grid = np.c_[hx.ravel(), hy.ravel()]
    snaps, epoch = [], 0
    fig, ax = plt.subplots()
    for target in (3, 25, 90, 400):
        while epoch < target:
            clf.partial_fit(Xm, ym, classes=[0, 1])
            epoch += 1
        prob = clf.predict_proba(grid)[:, 1].reshape(hx.shape)
        segs = _segs(ax.contour(hx, hy, prob, levels=[0.5]))
        seg = max(segs, key=len)
        snaps.append((target, _resample(seg, 56), clf.predict(Xm), (clf.predict(Xm) == ym).mean()))
    plt.close(fig)
    b.append(panel(268, 14, 182, 222))
    b.append(text(280, 28, "neural net · two moons", 8.5, SUB))
    for (x, y), lab in zip(Xm, ym):
        b.append(f'<circle cx="{mxs(x):.1f}" cy="{mys(y):.1f}" r="3" fill="{INDIGO if lab == 0 else PINK}" fill-opacity=".85"/>')
    TB = [0.9, 2.1, 3.3, 4.5]
    bd = [P([(mxs(x), mys(y)) for x, y in s[1]]) for s in snaps]
    fr = [(0, bd[0])]
    for k in range(1, 4):
        fr += [(TB[k] - 0.15, bd[k - 1]), (TB[k] + 0.35, bd[k])]
    b.append(f'<path d="{bd[0]}" fill="none" stroke="#FFFFFF" stroke-width="5" stroke-opacity=".9" opacity="0">{kf("d", fr)}{fade(TB[0] - 0.4)}</path>')
    b.append(f'<path d="{bd[0]}" fill="none" stroke="{VIOLET}" stroke-width="2.2" stroke-linecap="round" opacity="0">{kf("d", fr)}{fade(TB[0] - 0.4)}</path>')
    for k, (ep, _, pred, acc) in enumerate(snaps):
        t0, t1 = TB[k] + 0.2, (TB[k + 1] + 0.2 if k < 3 else None)
        wrong = "".join(f'<circle cx="{mxs(x):.1f}" cy="{mys(y):.1f}" r="5.6" fill="none" stroke="{ROSE}" stroke-width="1.3"/>'
                        for (x, y), p_, lab in zip(Xm, pred, ym) if p_ != lab)
        b.append(f'<g opacity="0">{win(t0, t1)}{wrong}'
                 f'{text(280, 228, f"epoch {ep}", 9, SUB)}'
                 f'{text(440, 228, f"acc {acc:.2f}", 9.5, EMER if acc > 0.95 else INK, END600)}</g>')
    return svg("0 0 460 250", "".join(b), "A training dashboard with loss curves, early stopping and a confusion matrix, beside a neural network "
               "decision boundary forming on two-moons data", poster=6.6)


def scene_explain():
    """Model explanation for a readmission-style logistic model: global importance (mean |SHAP|) bars grow and
    re-sort, then one patient's prediction is built up feature by feature in a SHAP waterfall. For a linear model
    with independent features, SHAP values are exact: coef * (x - mean) on the log-odds scale."""
    import numpy as np
    from sklearn.linear_model import LogisticRegression
    rng = np.random.default_rng(8)
    names = ["prior admits", "Charlson index", "ED visits", "age", "med count", "lives alone", "follow-up booked"]
    beta = np.array([0.9, 0.6, 0.45, 0.3, 0.25, 0.2, -0.55])
    Xr = rng.normal(0, 1, (4000, 7))
    yv = rng.uniform(size=4000) < 1 / (1 + np.exp(-(-1.9 + Xr @ beta)))
    lr = LogisticRegression().fit(Xr, yv)
    coef, mu = lr.coef_[0], Xr.mean(0)
    imp = np.abs((Xr - mu) * coef).mean(0)
    base = float(lr.intercept_[0] + mu @ coef)
    xp = np.array([1.9, 1.3, 1.0, 0.7, -0.5, 1.0, 1.2])
    phi = (xp - mu) * coef
    final = base + phi.sum()
    sig = lambda z: 1 / (1 + math.exp(-z))
    b = ["<defs>" + grad("hseBar", [(0, INDIGO, 1), (1, VIOLET, 1)]) + "</defs>"]
    # global importance, first in data order, then sorted
    b.append(panel(14, 14, 200, 222))
    b.append(text(26, 30, "global importance · mean |SHAP|", 8, SUB))
    start = [3, 5, 0, 6, 1, 4, 2]
    final_order = list(np.argsort(-imp))
    for f in range(7):
        y0, y1 = 44 + start.index(f) * 25, 44 + final_order.index(f) * 25
        t0 = 0.35 + 0.12 * start.index(f)
        w = round(150 * imp[f] / imp.max(), 1)
        body = (text(0, 0, names[f], 7.5, INK)
                + f'<rect x="0" y="4" width="150" height="7" rx="3.5" fill="{GRIDL}"/>'
                + f'<rect x="0" y="4" width="0" height="7" rx="3.5" fill="url(#hseBar)">{kf("width", [(t0, 0), (t0 + 0.6, w)])}</rect>'
                + text(176, 10.5, f"{imp[f]:.2f}", 7.5, SUB, 'text-anchor="end"'))
        b.append(f'<g>{move([(1.9, (28, y0 + 10)), (2.5, (28, y1 + 10))])}{body}</g>')
    b.append(f'<g opacity="0">{fade(2.5)}{text(26, 228, "sorted by impact", 8, VIOLET, B600)}</g>')
    # one patient's waterfall
    b.append(panel(222, 14, 224, 222))
    b.append(text(232, 30, "patient #1042 · why this risk?", 8, SUB))
    rows = list(np.argsort(-np.abs(phi)))
    cum = [base]
    for f in rows:
        cum.append(cum[-1] + phi[f])
    lo, hi = min(cum) - 0.15, max(cum) + 0.15
    WX0, WX1 = 300, 404
    wx = lambda z: WX0 + (z - lo) / (hi - lo) * (WX1 - WX0)
    bx = wx(base)
    b.append(f'<line x1="{bx:.1f}" x2="{bx:.1f}" y1="40" y2="208" stroke="{FAINT}" stroke-dasharray="2 3"/>')
    b.append(text(bx, 216, f"avg {sig(base):.2f}", 7, SUB, 'text-anchor="middle"'))
    TW = 2.7
    for r, f in enumerate(rows):
        y = 44 + r * 22
        t0 = TW + 0.3 * r
        a_, c_ = wx(cum[r]), wx(cum[r + 1])
        col = PINK if phi[f] > 0 else TEAL
        w = abs(c_ - a_)
        grow_x = [(t0, round(a_, 1)), (t0 + 0.3, round(min(a_, c_), 1))]
        b.append(f'<g opacity="0">{fade(t0 - 0.05, 0.15)}'
                 + text(232, y + 9, {"Charlson index": "Charlson", "follow-up booked": "follow-up"}.get(names[f], names[f]), 7.5, INK)
                 + f'<rect x="{a_:.1f}" y="{y + 2}" width="0" height="10" rx="2.5" fill="{col}">'
                 + kf("x", grow_x) + kf("width", [(t0, 0), (t0 + 0.3, round(w, 1))]) + "</rect>"
                 + text(440, y + 10, f"{phi[f]:+.2f}", 7.5, col, END600) + "</g>")
        if r < 6:
            b.append(f'<line x1="{c_:.1f}" x2="{c_:.1f}" y1="{y + 12}" y2="{y + 24}" stroke="{FAINT}" stroke-width=".8" opacity="0">{fade(t0 + 0.3, 0.1)}</line>')
    fx = wx(final)
    tf = TW + 0.3 * 7 + 0.2
    b.append(f'<g opacity="0">{fade(tf, 0.3)}<circle cx="{fx:.1f}" cy="200" r="4.5" fill="{PINK}" stroke="#FFFFFF" stroke-width="1.5"/>'
             f'{text(232, 229, f"predicted risk {sig(final):.2f}", 9, ROSE, B600)}'
             f'{text(440, 229, f"vs avg {sig(base):.2f}", 8, SUB, "text-anchor=" + chr(34) + "end" + chr(34))}</g>')
    return svg("0 0 460 250", "".join(b), "Feature importance for a readmission model, then one patient's risk built up "
               "feature by feature in a SHAP waterfall", poster=6.6)


def scene_rag():
    """Retrieval-augmented generation: the query is embedded, nearest chunks are retrieved, a reranker reorders
    them, and the answer streams in with citations to the chunks it used."""
    rnd = random.Random(9)
    b = ['<defs><clipPath id="hsrq"><rect x="40" y="14" height="26" width="0">'
         + kf("width", [(0.15, 0), (1.25, 300)], mode="linear") + "</rect></clipPath>"]
    ans = ["Prior admissions [1] and discharge", "to a facility [2] raise the risk,", "most with high comorbidity [3]."]
    for k in range(3):
        t0 = 4.15 + k * 0.5
        b.append(f'<clipPath id="hsra{k}"><rect x="238" y="{171 + k * 17}" height="17" width="0">'
                 + kf("width", [(t0, 0), (t0 + 0.5, 210)], mode="linear") + "</rect></clipPath>")
    b.append(grad("hsrBar", [(0, INDIGO, 1), (1, PINK, 1)]) + "</defs>")
    b.append(f'<rect x="14" y="12" width="432" height="30" rx="15" fill="#FFFFFF" stroke="{INDIGO}" stroke-opacity=".45" stroke-width="1.4"/>')
    b.append(f'<circle cx="30" cy="26" r="5" fill="none" stroke="{INDIGO}" stroke-width="1.6"/><path d="M33.6 29.6 l3.4 3.4" stroke="{INDIGO}" stroke-width="1.6" stroke-linecap="round"/>')
    b.append(text(44, 31, "What raises 30-day readmission risk?", 11, INK, 'clip-path="url(#hsrq)"'))
    # embedding space
    b.append(panel(14, 52, 202, 186))
    b.append(text(24, 66, "embedding space", 8.5, SUB))
    clusters = [("admissions", INDIGO, (78, 112)), ("comorbidity", TEAL, (160, 128)),
                ("billing", AMBER, (66, 196)), ("staffing", PINK, (166, 204))]
    pts = []
    for name, col, (cx, cy) in clusters:
        for _ in range(13):
            pts.append((cx + rnd.gauss(0, 13), cy + rnd.gauss(0, 10), col, name))
        b.append(text(cx, cy - 26 if cy < 160 else cy + 30, name, 7.5, col, 'text-anchor="middle" font-weight="600"'))
    for x, y, col, _ in pts:
        b.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.8" fill="{col}" fill-opacity=".75"/>')
    q = (118, 122)
    near = sorted([p for p in pts if p[3] == "admissions"], key=lambda p: math.dist(p[:2], q))[:2] \
        + sorted([p for p in pts if p[3] == "comorbidity"], key=lambda p: math.dist(p[:2], q))[:1]
    for k in range(2):
        t0 = 1.75 + k * 0.35
        b.append(f'<circle cx="{q[0]}" cy="{q[1]}" r="0" fill="{ORANGE}" fill-opacity=".08" stroke="{ORANGE}" stroke-opacity=".6" opacity="0">'
                 + kf("r", [(t0, 4), (t0 + 0.7, 44)]) + kf("opacity", [(t0 - .01, 0), (t0, 1), (t0 + 0.7, 0)]) + "</circle>")
    for k, (x, y, col, _) in enumerate(near):
        t0 = 2.05 + 0.08 * k
        b.append(dash(f"M{q[0]} {q[1]} L{x:.1f} {y:.1f}", ORANGE, t0, t0 + 0.25, w=1.3))
        b.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.8" fill="{col}" stroke="#FFFFFF" stroke-width="1.4">'
                 + kf("r", [(t0 + 0.2, 2.8), (t0 + 0.4, 6.5), (t0 + 0.6, 5)]) + "</circle>")
    star = [(6 * math.cos(math.pi / 2 + k * math.pi / 5) * (1 if k % 2 == 0 else .45),
             -6 * math.sin(math.pi / 2 + k * math.pi / 5) * (1 if k % 2 == 0 else .45)) for k in range(10)]
    b.append(f'<g opacity="0">{fade(1.3, 0.1)}<g>{move([(1.3, (300, 27)), (1.8, q)])}'
             f'<path d="{P(star, True)}" fill="{ORANGE}" stroke="#FFFFFF" stroke-width="1.2" transform="scale(1.5)"/></g></g>')
    # retrieved chunks: ordered by vector similarity, then reordered by the reranker
    chunks = [("Prior admits, last 6 months", INDIGO, 0.79, 0.94),
              ("Discharged to nursing home", INDIGO, 0.77, 0.88),
              ("Charlson comorbidity ≥ 3", TEAL, 0.82, 0.71)]
    vec = sorted(range(3), key=lambda i: -chunks[i][2])
    slot_y = [62, 93, 124]
    b.append(text(228, 58, "top-k → reranked", 8, FAINT))
    for i, (title, col, vs, rs) in enumerate(chunks):
        y0, y1 = slot_y[vec.index(i)], slot_y[i]
        t_in = 2.45 + 0.12 * vec.index(i)
        body = (f'<rect x="0" y="0" width="218" height="26" rx="8" fill="#FFFFFF" stroke="{PB}"/>'
                f'<rect x="0" y="0" width="4" height="26" rx="2" fill="{col}"/>'
                f'{text(12, 16.5, f"[{i + 1}]", 8.5, col, B700)}'
                f'{text(32, 16.5, title, 8.5, INK)}'
                f'<rect x="178" y="11" width="32" height="4" rx="2" fill="{GRIDL}"/>'
                f'<rect x="178" y="11" width="0" height="4" rx="2" fill="url(#hsrBar)">'
                + kf("width", [(t_in + 0.2, 0), (t_in + 0.6, round(32 * vs, 1)), (3.55, round(32 * vs, 1)), (4.0, round(32 * rs, 1))])
                + "</rect>"
                f'<text x="194" y="24" {MONO} font-size="6.5" fill="{SUB}" text-anchor="middle">'
                f'<tspan>{vs:.2f}{win(t_in + 0.3, 3.75)}</tspan></text>'
                f'<text x="194" y="24" {MONO} font-size="6.5" fill="{VIOLET}" text-anchor="middle" opacity="0">{rs:.2f}{win(3.75)}</text>')
        b.append(f'<g opacity="0">{fade(t_in, 0.3)}<g>{move([(t_in, (204, y0)), (t_in + 0.35, (228, y0)), (3.55, (228, y0)), (4.0, (228, y1))])}{body}</g></g>')
    b.append(panel(228, 156, 218, 82))
    b.append(f'<g opacity="0">{fade(4.0, 0.25)}<circle cx="242" cy="168" r="6" fill="url(#hsrBar)"/>'
             f'<path d="M242 163.6 l1.3 3.1 3.1 1.3 -3.1 1.3 -1.3 3.1 -1.3 -3.1 -3.1 -1.3 3.1 -1.3z" fill="#FFFFFF"/>'
             f'{text(252, 171, "answer", 8.5, SUB)}</g>')
    ccol = {"[1]": INDIGO, "[2]": INDIGO, "[3]": TEAL}
    for k, ln in enumerate(ans):
        for c, col in ccol.items():
            ln = ln.replace(c, f'<tspan fill="{col}" font-weight="700">{c}</tspan>')
        b.append(text(238, 184 + k * 17, ln, 9, INK, f'clip-path="url(#hsra{k})"'))
    b.append(f'<g opacity="0">{fade(5.75, 0.3)}{text(436, 232, "✓ grounded in 3 sources", 8, EMER, END600)}</g>')
    return svg("0 0 460 250", "".join(b), "Retrieval-augmented generation: a query embedded among document clusters, nearest "
               "chunks retrieved and reranked, and a cited answer", poster=6.6)


def scene_mlops():
    """A pipeline run, then a live feature drifts away from its training distribution; the PSI gauge crosses its
    alert line, which triggers retraining and a canary rollout of the new model."""
    import numpy as np
    names = ["ingest", "validate", "train", "evaluate", "registry", "serve"]
    w, gap, y0, h = 63, 10.8, 18, 28
    xs = [14 + k * (w + gap) for k in range(6)]
    b = ["<defs>" + grad("hsmFlow", [(0, INDIGO, 1), (1, PINK, 1)]) + "</defs>"]
    track = f"M{xs[0] + w / 2} {y0 + h / 2} L{xs[-1] + w / 2} {y0 + h / 2}"
    b.append(f'<path d="{track}" stroke="{GRIDL}" stroke-width="2"/>')
    for k in range(4):
        b.append(f'<circle r="3" fill="url(#hsmFlow)"><animateMotion path="{track}" dur="2.8s" begin="{-k * 0.7:.1f}s" repeatCount="indefinite"/></circle>')
    for k, (nm, x) in enumerate(zip(names, xs)):
        t0 = 0.25 + 0.22 * k
        b.append(f'<rect x="{x:.1f}" y="{y0}" width="{w}" height="{h}" rx="14" fill="#FFFFFF" stroke="{PB}" stroke-width="1.2"/>')
        b.append(f'<rect x="{x:.1f}" y="{y0}" width="{w}" height="{h}" rx="14" fill="#ECFDF5" stroke="{EMER}" stroke-width="1.4" opacity="0">{fade(t0, 0.25)}</rect>')
        if nm in ("train", "evaluate", "registry"):
            t1 = {"train": 3.95, "evaluate": 4.15, "registry": 4.3}[nm]
            b.append(f'<rect x="{x:.1f}" y="{y0}" width="{w}" height="{h}" rx="14" fill="#FFF7ED" stroke="{ORANGE}" stroke-width="1.6" opacity="0">'
                     + kf("opacity", [(t1, 0), (t1 + 0.15, 1), (t1 + 0.5, 1), (t1 + 0.8, 0)]) + "</rect>")
        b.append(text(x + w / 2, y0 + 17.5, nm, 8.5, INK, 'text-anchor="middle"'))
    # feature drift: live distribution slides away from the training reference
    from math import erf, sqrt
    cdf = lambda x, m, s: 0.5 * (1 + erf((x - m) / (s * sqrt(2))))
    edges = [-np.inf] + [float(v) for v in np.quantile(np.random.default_rng(0).standard_normal(200000), np.linspace(.1, .9, 9))] + [np.inf]

    def psi(m, s):
        tot = 0.0
        for a, c in zip(edges, edges[1:]):
            e = cdf(c, 0, 1) - cdf(a, 0, 1)
            o = cdf(c, m, s) - cdf(a, m, s)
            tot += (o - e) * math.log(o / e)
        return tot

    stages = [(0.0, 1.0), (0.22, 1.03), (0.42, 1.07), (0.6, 1.12)]
    psis = [psi(m, s) for m, s in stages]
    DL, DR, DB, DT = 24, 186, 222, 104
    gxs = np.linspace(-3.4, 4.2, 70)
    dx = lambda v: DL + (v + 3.4) / 7.6 * (DR - DL)
    dy = lambda p: DB - p / 0.42 * (DB - DT)
    dens = lambda m, s: [(dx(v), dy(math.exp(-0.5 * ((v - m) / s) ** 2) / (s * math.sqrt(2 * math.pi)))) for v in gxs]
    area = lambda m, s: P([(DL, DB)] + dens(m, s) + [(DR, DB)], close=True)
    b.append(panel(14, 62, 182, 174))
    b.append(text(24, 80, "feature drift · age", 8.5, SUB))
    b.append(f'<line x1="{DL}" x2="{DR}" y1="{DB}" y2="{DB}" stroke="{GRIDL}"/>')
    b.append(f'<path d="{area(0, 1)}" fill="{INDIGO}" fill-opacity=".14" stroke="{INDIGO}" stroke-width="1.4"/>')
    TS = [1.3, 2.1, 2.9, 3.6]
    lv = [area(m, s) for m, s in stages]
    fr = [(0, lv[0])]
    for k in range(1, 4):
        fr += [(TS[k] - 0.6, lv[k - 1]), (TS[k], lv[k])]
    b.append(f'<path d="{lv[0]}" fill="{PINK}" fill-opacity=".14" stroke="{PINK}" stroke-width="2" opacity="0">{kf("d", fr)}{fade(1.0, 0.3)}</path>')
    b.append(f'<g {MONO} font-size="7.5"><rect x="128" y="88" width="8" height="8" rx="2" fill="{INDIGO}" fill-opacity=".5"/>'
             f'<text x="140" y="95" fill="{SUB}">train</text><rect x="128" y="100" width="8" height="8" rx="2" fill="{PINK}" fill-opacity=".6"/>'
             f'<text x="140" y="107" fill="{SUB}">live</text></g>')
    # PSI gauge
    cx, cy, r, vmax = 262, 196, 42, 0.4
    pt = lambda v, rr: (cx - rr * math.cos(v / vmax * math.pi), cy - rr * math.sin(v / vmax * math.pi))
    b.append(panel(206, 62, 112, 174))
    b.append(text(216, 80, "PSI monitor", 8.5, SUB))
    for a, c, col in ((0, 0.1, EMER), (0.1, 0.2, AMBER), (0.2, 0.4, ROSE)):
        (x1, y1), (x2, y2) = pt(a, r), pt(c, r)
        b.append(f'<path d="M{x1:.1f} {y1:.1f} A{r} {r} 0 0 1 {x2:.1f} {y2:.1f}" fill="none" stroke="{col}" stroke-width="8" stroke-linecap="butt" stroke-opacity=".9"/>')
    (tx1, ty1), (tx2, ty2) = pt(0.2, r - 8), pt(0.2, r + 8)
    b.append(f'<line x1="{tx1:.1f}" y1="{ty1:.1f}" x2="{tx2:.1f}" y2="{ty2:.1f}" stroke="{INK}" stroke-width="1.4"/>')
    b.append(text(cx, cy - r - 12, "alert 0.2", 7.5, SUB, 'text-anchor="middle"'))
    ang = [round(min(p, vmax) / vmax * 180, 1) for p in psis]
    fr = [(0, f"{ang[0]} {cx} {cy}")]
    for k in range(1, 4):
        fr += [(TS[k] - 0.6, f"{ang[k - 1]} {cx} {cy}"), (TS[k], f"{ang[k]} {cx} {cy}")]
    b.append(f'<g><line x1="{cx}" y1="{cy}" x2="{cx - r + 6}" y2="{cy}" stroke="{INK}" stroke-width="2.4" stroke-linecap="round"/>'
             + kf("transform", fr, tag="animateTransform", extra='type="rotate"') + "</g>")
    b.append(f'<circle cx="{cx}" cy="{cy}" r="4.5" fill="{INK}"/>')
    for k, p in enumerate(psis):
        b.append(f'<g opacity="0">{win(TS[k] if k else 0, TS[k + 1] if k < 3 else None)}'
                 f'{text(cx, cy + 20, f"{p:.2f}", 13, ROSE if p > 0.2 else INK, MID700)}</g>')
    ta = TS[3]
    b.append(f'<g opacity="0">' + kf("opacity", [(ta, 0), (ta + 0.1, 1), (ta + 0.35, .35), (ta + 0.6, 1), (ta + 0.85, .35), (ta + 1.1, 1)])
             + f'<rect x="226" y="92" width="72" height="18" rx="9" fill="{ROSE}"/>'
             + text(262, 104.5, "DRIFT ALERT", 8, "#FFFFFF", 'text-anchor="middle" font-weight="700"') + "</g>")
    trx = xs[2] + w / 2
    b.append(dash(f"M226 101 C {trx + 10} 101 {trx} 80 {trx} {y0 + h + 2}", ROSE, ta + 0.15, ta + 0.4, w=1.5))
    # canary rollout of the retrained model
    b.append(panel(328, 62, 118, 174))
    b.append(text(338, 80, "canary rollout", 8.5, SUB))
    BX, BW = 338, 98
    b.append(f'<rect x="{BX}" y="96" width="{BW}" height="12" rx="6" fill="{INDIGO}" fill-opacity=".85"/>')
    b.append(f'<clipPath id="hsmBar"><rect x="{BX}" y="96" width="{BW}" height="12" rx="6"/></clipPath>')
    b.append(f'<rect x="{BX + BW}" y="96" width="0" height="12" fill="{TEAL}" clip-path="url(#hsmBar)">'
             + kf("x", [(4.45, BX + BW), (4.75, BX + BW - 10), (5.1, BX + BW - 10), (5.4, BX + BW - 49), (5.75, BX + BW - 49), (6.05, BX)])
             + kf("width", [(4.45, 0), (4.75, 10), (5.1, 10), (5.4, 49), (5.75, 49), (6.05, BW)]) + "</rect>")
    b.append(f'<g {MONO} font-size="7.5" fill="{SUB}"><text x="{BX}" y="121">v1</text><text x="{BX + BW}" y="121" text-anchor="end">v2</text></g>')
    for t0, t1, s, col in ((0, 4.45, "v1 serving", SUB), (4.45, 5.1, "v2 canary 10%", TEAL),
                           (5.1, 5.75, "v2 canary 50%", TEAL), (5.75, None, "v2 promoted ✓", EMER)):
        b.append(f'<g opacity="0">{win(t0, t1)}{text(BX, 140, s, 8.5, col, B600)}</g>')
    for k, (lab, v, col, t0) in enumerate((("v1", 0.81, INDIGO, 0.0), ("v2", 0.87, TEAL, 4.5))):
        yb = 166 + k * 30
        b.append(f'<g opacity="{0 if t0 else 1}">{fade(t0, 0.3) if t0 else ""}{text(BX, yb - 4, f"AUC {lab}", 7.5, SUB)}'
                 f'<rect x="{BX}" y="{yb}" width="{BW}" height="7" rx="3.5" fill="{GRIDL}"/>'
                 f'<rect x="{BX}" y="{yb}" width="{BW * (v - 0.5) / 0.45:.1f}" height="7" rx="3.5" fill="{col}"/>'
                 f'{text(BX + BW, yb - 4, f"{v:.2f}", 8, col, END700)}</g>')
    return svg("0 0 460 250", "".join(b), "MLOps pipeline: a live feature drifts, the PSI gauge crosses its alert line, and "
               "a retrained model is rolled out by canary", poster=6.6)


SCENES = [
    ("Data science", "Demand decomposed, then forecast", scene_forecast),
    ("Data science", "Many features, distilled to what matters", scene_pca),
    ("Machine learning", "Trained, validated, stopped at the right time", scene_optim),
    ("Machine learning", "Every prediction, explained", scene_explain),
    ("Generative AI", "Answers grounded in retrieved, cited sources", scene_rag),
    ("MLOps", "Drift caught in production, models retrained", scene_mlops),
]


# Each scene pairs its discipline colour (main series) with the site's orange (second series), so the two
# series always differ in hue, not just shade. Teal and amber are supporting hues. Green keeps meaning
# success, and a deep crimson marks alerts so it never blurs into the orange.
DISCIPLINE = {
    "Data science": dict(deep="#0F766E", comp="#2563EB"),
    "Machine learning": dict(deep="#4338CA", comp="#0D9488"),
    "Generative AI": dict(deep="#6D28D9", comp="#0891B2"),
    "MLOps": dict(deep="#1D4ED8", comp="#0D9488"),
}
SECOND, WARM, ALERT = "#FF6B35", "#EAB308", "#BE123C"
for _c in DISCIPLINE.values():
    _c["mid"] = SECOND


def _use_palette(kicker):
    """Point the scene colour names at the discipline's palette before drawing its scene."""
    c = DISCIPLINE[kicker]
    globals().update(VIOLET=c["deep"], INDIGO=c["deep"], PINK=SECOND, TEAL=c["comp"], CYAN=c["comp"],
                     AMBER=WARM, ORANGE=SECOND, ROSE=ALERT)


def showcase():
    scenes, dots, caps = [], [], []
    base = {k: globals()[k] for k in ("VIOLET", "INDIGO", "PINK", "TEAL", "CYAN", "AMBER", "ORANGE", "ROSE")}
    for k, (kicker, title, fn) in enumerate(SCENES):
        _use_palette(kicker)
        c = DISCIPLINE[kicker]
        grad = f'background-image: linear-gradient(90deg, {c["deep"]}, {c["mid"]})'
        lab = f'background-image: linear-gradient(90deg, {c["deep"]}, {c["deep"]})'
        s = fn().replace("<svg ", f'<svg class="hs-scene{" on" if k == 0 else ""}" data-k="{k}" ', 1)
        scenes.append(s)
        dots.append(f'<button class="hs-dot{" on" if k == 0 else ""}" data-k="{k}" aria-label="Show {kicker}">'
                    f'<i style="{grad}"></i></button>')
        caps.append(f'<div class="hs-cap{" on" if k == 0 else ""}" data-k="{k}"><span style="{lab}">0{k + 1} / {kicker}</span>'
                    f'<b>{title}</b></div>')
    globals().update(base)
    caps = "".join(caps)
    return ('<div class="showcase rv" aria-label="What I work on: data science, machine learning, generative AI and MLOps">'
            f'<div class="hs-stage">{"".join(scenes)}</div>'
            f'<div class="hs-foot"><div class="hs-caps">{caps}</div><div class="hs-dots">{"".join(dots)}</div></div></div>')


CARDS = {
    "agentic-data-quality": card_agents, "mlops-churn": card_mlops,
    "sequential-recsys": card_recsys, "analytics-copilot": card_sql, "graph-fraud-drift": card_graph,
    "readmission-risk-audit": card_readmit, "demand-forecasting-uplift": card_forecast,
    "turbofan-rul-conformal": card_turbofan, "private-hospital-data": card_privacy,
    "clinical-lora-extractor": card_lora, "experimentation-platform": card_ab,
    "llm-eval-harness": card_judge,
}
# featured panels, keyed by the repo they link to (card_judge and card_multiagent stay for if they return to cards)
FEATS = {"disaster-sitrep-agents": feat_agents, "llm-eval-harness": feat_judge,
         "clinical-evidence-retrieval": feat_retrieval, "clinical-lora-extractor": feat_lora,
         "experimentation-platform": lambda: feat_sequential()[0],
         "mlops-churn": feat_mlops, "readmission-risk-audit": feat_readmit,
         "graph-fraud-drift": feat_fraud}

CSS = r"""
/* ── animated project art ── */
.art { display: block; line-height: 0; }
.art svg { width: 100%; height: 100%; display: block; overflow: visible; }
.card .art { margin: -24px -24px 18px; height: 76px; padding: 4px 8px; border-bottom: 1px solid var(--line);
  background: radial-gradient(120% 140% at 85% 0%, rgba(255,107,53,.08), transparent 55%), linear-gradient(180deg, #F8FAFC, #FFFFFF);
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
.showcase { background: #FFFFFF; border: 1px solid #E5E7EB; border-radius: 20px;
  box-shadow: 0 30px 70px -28px rgba(79,70,229,.35), 0 6px 20px rgba(15,23,42,.06); padding: 16px 16px 14px; position: relative; overflow: hidden; color: #0F172A; }
.showcase::before { content: ''; position: absolute; inset: 0; pointer-events: none;
  background: radial-gradient(55% 45% at 0% 0%, rgba(99,102,241,.10), transparent 70%),
              radial-gradient(50% 45% at 100% 0%, rgba(236,72,153,.09), transparent 70%),
              radial-gradient(60% 50% at 50% 115%, rgba(20,184,166,.10), transparent 70%); }
.showcase::after { content: ''; position: absolute; left: 0; right: 0; top: 0; height: 3px;
  background: linear-gradient(90deg, #4F46E5, #7C3AED, #EC4899, #F59E0B); }
.hs-stage { position: relative; aspect-ratio: 460 / 250; }
.hs-scene { position: absolute; inset: 0; width: 100%; height: 100%; opacity: 0; transform: scale(.985);
  transition: opacity .7s ease, transform .9s ease; }
.hs-scene.on { opacity: 1; transform: none; }
.hs-foot { display: flex; align-items: flex-end; justify-content: space-between; gap: 14px; margin-top: 8px; position: relative; }
.hs-caps { position: relative; flex: 1; display: grid; }
.hs-cap { grid-area: 1 / 1; opacity: 0; transform: translateY(6px); transition: opacity .5s ease, transform .5s ease; }
.hs-cap.on { opacity: 1; transform: none; }
.hs-cap span { display: inline-block; font-family: var(--mono); font-size: 11px; font-weight: 600; letter-spacing: .14em; text-transform: uppercase;
  background: linear-gradient(90deg, #4F46E5, #EC4899); -webkit-background-clip: text; background-clip: text; color: transparent; }
.hs-cap b { display: block; font-family: var(--serif); font-weight: 500; font-size: 17px; letter-spacing: -.01em; color: #0F172A; margin-top: 3px; }
.hs-dots { display: flex; gap: 6px; flex: none; margin-bottom: 7px; }
.hs-dot { width: 26px; height: 4px; padding: 0; border: 0; border-radius: 2px; background: #E2E8F0; cursor: pointer; overflow: hidden; position: relative; }
.hs-dot i { position: absolute; inset: 0; background: linear-gradient(90deg, #4F46E5, #EC4899); transform-origin: 0 50%; transform: scaleX(0); }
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
  var ACC = [255, 107, 53], BLUE = [14, 165, 233], LINK = 132;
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
        ctx.strokeStyle = 'rgba(15,23,42,' + (al * .7).toFixed(3) + ')'; ctx.beginPath(); ctx.moveTo(a.x, a.y); ctx.lineTo(b.x, b.y); ctx.stroke(); }
    }
    for (i = 0; i < nodes.length; i++) { p = nodes[i];
      ctx.fillStyle = p.c ? rgba(p.c, .85) : 'rgba(15,23,42,.22)'; ctx.beginPath(); ctx.arc(p.x, p.y, p.r, 0, 6.283); ctx.fill(); }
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
    parts = html.split('<div class="feat-rank">')
    assert len(parts) >= 2, len(parts)
    out = parts[0]
    for k in range(len(parts) - 1):
        rank_line, rest = parts[k + 1].split("</div>", 1)
        panel = rest.split("</article>", 1)[0]
        key = next(key for key in FEATS if f"github.com/rkesseku/{key}" in panel)
        out += ('<div class="feat-rank">' + rank_line + "</div>\n          <!--art:feat-->"
                f'<div class="art art-feat" aria-hidden="true">{FEATS[key]()}</div><!--/art-->' + rest)
    html = out
    n_false = feat_sequential()[1]
    # cards: match the card article that contains each repo link (featured panels are skipped)
    grid = html.find('<div class="grid">')
    for key, fn in (CARDS.items() if grid >= 0 else ()):
        idx = html.find(f"github.com/rkesseku/{key}", grid, html.find("</section>", grid))
        if idx < 0:  # project is featured, not a card
            continue
        a = html.rfind('<article class="card rv">', 0, idx)
        assert a > 0, key
        ins = a + len('<article class="card rv">')
        html = html[:ins] + f'\n        <!--art:card--><div class="art" aria-hidden="true">{fn()}</div><!--/art-->' + html[ins:]
    # hero: wrap the At-a-glance card in a column with the rotating showcase above it
    a = html.index('<aside class="hero-card rv"')
    e = html.index("</aside>", a) + len("</aside>")
    html = (html[:a] + f'<!--art:hero--><div class="hero-right">{showcase()}<!--/art-->' + html[a:e]
            + "<!--art:heroend--></div><!--/art-->" + html[e:])
    # CSS has no comment syntax for the HTML markers, so they swallow the next rule. A guard rule absorbs that.
    html = html.replace("</style>", "<!--art:css-->\n.art-guard {}" + CSS + "<!--/art-->\n</style>", 1)
    html = html.replace("</body>", "<!--art:js-->" + JS + "<!--/art-->\n</body>", 1)
    INDEX.write_text(html, encoding="utf-8")
    print("ok; false-win markers on sequential chart:", n_false)


if __name__ == "__main__":
    main()
