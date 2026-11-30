"""The map's redraw (redraw-2.png) with its label stamped back from the rough's own letters (a redraw smears
letters a few px high: "DEÇK", "LIBRΛRY"): each label's box cleared to the paper just above it, column by column, then
the rough's ink laid in. -> map.png"""
from pathlib import Path
from PIL import Image
H = Path(__file__).parent
r = Image.open(H / "rough2.png").convert("RGBA")
d = Image.open(H / "redraw-2.png").convert("RGBA")
rp, dp = r.load(), d.load()
INK = (52, 84, 140, 255)
for (x0, y0, x1, y1) in ((5, 6, 37, 14),):
    for x in range(x0, x1 + 1):
        paper = dp[x, y0 - 2]
        for y in range(y0, y1 + 1):
            dp[x, y] = rp[x, y] if rp[x, y] == INK else paper
# No LIBRARY under the bookcase, and the bookcase in the middle of its panel's height (the user, 2026-11-30): its
# picture (x 88 to 126, rows 8 to 75 in the redraw) and the paper round it moved 4 px down, the paper's own rows (row 4
# over it, row 89 under it, column by column) filling what is left over and where the word was.
src = d.copy()
sp2 = src.load()
for x in range(86, 128):
    for y in range(6, 79):
        dp[x, y + 4] = sp2[x, y]
    for y in range(6, 10):
        dp[x, y] = sp2[x, 4]
    for y in range(83, 90):
        dp[x, y] = sp2[x, 89]
# The middle panel's rooms at their true places along deck 6 (the user, 2026-11-30: "verify that the central section of
# the map is approximately accurate; maybe the yellow rectangle should be the one before the end?"; tools/ship_layout.py:
# the deck from 20 m, cabins to 64, the Internet Cafe 64 to 74, the atrium's well 82 to 102, Bliss 110 to 124, the shops
# 124 to 136, the Windjammer 136 to 150, the Photo Gallery 150 to 160, the Library 160 to 194, the Stardust theatre 202
# to the stern, its stage at 244). The ship's outline as drawn (bow up, row 10 the bow's tip, row 84 the stern: 258 m),
# its inside cleared to its own white and the rooms drawn again in its ink, the Library yellow in its red ring.
from PIL import ImageDraw
INSIDE, INK2, YEL, RED = (245, 242, 234, 255), (45, 86, 144, 255), (232, 196, 96, 255), (206, 40, 44, 255)
row = lambda m: round(10 + m * 74 / 258)
L, R = 53, 73                                   # the inside's columns over the straight part
ink = lambda c: abs(c[0] - 45) + abs(c[1] - 86) + abs(c[2] - 144) < 90
for y in range(12, 84):                         # between the outline's two edges, row by row
    xs = [x for x in range(48, 79) if ink(dp[x, y])]
    if len(xs) >= 2:
        left = min(xs)
        while ink(dp[left + 1, y]):
            left += 1
        right = max(xs)
        while ink(dp[right - 1, y]):
            right -= 1
        for x in range(left + 1, right):
            dp[x, y] = INSIDE
g = ImageDraw.Draw(d)
def room(m0, m1, fill=None):
    a, b = row(m0), row(m1)
    g.rectangle((L, a, R, b), outline=INK2, fill=fill)
# the cabins forward: a corridor down the middle, a cabin every couple of rows each side
y0, y1 = row(26), row(64)
g.line((63, y0, 63, y1), fill=INK2)
for y in range(y0, y1 + 1, 2):
    w = 3 if y < row(56) else 9
    g.line((63 - w, y, 63 + w, y), fill=INK2)
g.line((L, y1, R, y1), fill=INK2)
room(64, 74)
g.ellipse((59, row(84), 67, row(100)), outline=INK2)          # the atrium's well
for m0, m1 in ((110, 124), (124, 136), (136, 150), (150, 160)):
    room(m0, m1)
room(160, 194, YEL)
room(202, 254)
g.rectangle((L + 3, row(242), R - 3, row(248)), fill=INK2)     # the theatre's stage
for m in (210, 218, 226, 234):                                 # its rows of seats
    g.line((L + 3, row(m), R - 3, row(m)), fill=(150, 170, 200, 255))
mx, my = 63, (row(160) + row(194)) // 2
g.ellipse((mx - 7, my - 6, mx + 7, my + 6), outline=RED)
d.save(H / "map.png")
o = Image.new("RGBA", (d.width * 2 + 6, d.height), (255, 255, 255, 255))
o.alpha_composite(r, (0, 0)); o.alpha_composite(d, (d.width + 6, 0))
o.resize((o.width * 4, o.height * 4), Image.NEAREST).save(H / "compare2-x4.png")
d.resize((d.width * 3, d.height * 3), Image.NEAREST).save(H / "map-x3.png")
