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
d.save(H / "map.png")
o = Image.new("RGBA", (d.width * 2 + 6, d.height), (255, 255, 255, 255))
o.alpha_composite(r, (0, 0)); o.alpha_composite(d, (d.width + 6, 0))
o.resize((o.width * 4, o.height * 4), Image.NEAREST).save(H / "compare2-x4.png")
d.resize((d.width * 3, d.height * 3), Image.NEAREST).save(H / "map-x3.png")
