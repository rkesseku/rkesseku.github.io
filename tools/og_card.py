"""Render the 1200x630 social share card in the site's white theme."""
import sys
from PIL import Image, ImageDraw, ImageFont

OUT = sys.argv[1]
W, H = 1200, 630
NAVY, INK2, MUTED, LINE, ACC = "#0F172A", "#334155", "#64748B", "#E5E7EB", "#FF6B35"
F = "C:/Windows/Fonts/"
serif_b = ImageFont.truetype(F + "georgiab.ttf", 74)
serif_i = ImageFont.truetype(F + "georgiai.ttf", 40)
sans = ImageFont.truetype(F + "segoeui.ttf", 28)
mono = ImageFont.truetype(F + "consola.ttf", 22)
mono_s = ImageFont.truetype(F + "consola.ttf", 20)
num = ImageFont.truetype(F + "georgia.ttf", 54)

S = 2  # supersample for clean edges
img = Image.new("RGB", (W * S, H * S), "white")
d = ImageDraw.Draw(img)


def t(xy, text, font, fill):
    f = font.font_variant(size=font.size * S)
    d.text((xy[0] * S, xy[1] * S), text, font=f, fill=fill)
    return d.textlength(text, font=f) / S


# soft orange glow top right and accent bar
glow = Image.new("RGB", (W * S, H * S), "white")
gd = ImageDraw.Draw(glow)
for r in range(420, 0, -6):
    a = int(255 - (1 - r / 420) * 20)
    gd.ellipse([(1080 - r) * S, (-60 - r) * S, (1080 + r) * S, (-60 + r) * S], fill=(255, a, a - 6 if a > 6 else 0))
img = Image.blend(img, glow, 0.55)
d = ImageDraw.Draw(img)
d.rectangle([0, 0, W * S, 8 * S], fill=ACC)

d.rectangle([84 * S, 92 * S, 96 * S, 104 * S], fill=ACC)
t((110, 86), "rkesseku.github.io", mono, MUTED)

t((84, 150), "Reagan Kesseku, Ph.D.", serif_b, NAVY)
x = 84 + t((84, 252), "Senior Data Scientist", serif_i, ACC)
x += t((x, 252), "  ·  ", serif_i, MUTED)
t((x, 252), "Machine Learning & AI", serif_i, ACC)
t((84, 322), "Statistically sound machine learning and AI, built to be used.", sans, INK2)

# KPI strip
d.line([84 * S, 410 * S, 1116 * S, 410 * S], fill=LINE, width=2 * S)
kpis = [("12", "open-source projects", "with CI and briefs"),
        ("550+", "automated tests", "across projects"),
        ("9+", "years in data science,", "statistics and ML"),
        ("DoD", "Secret clearance", "active")]
cx = 84
for big, l1, l2 in kpis:
    t((cx, 432), big, num, ACC if big != "DoD" else NAVY)
    t((cx, 506), l1.upper(), mono_s, INK2)
    t((cx, 532), l2.upper(), mono_s, MUTED)
    cx += 264

img = img.resize((W, H), Image.LANCZOS)
img.save(OUT, optimize=True)
print("saved", OUT)
