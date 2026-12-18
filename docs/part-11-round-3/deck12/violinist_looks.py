"""Le Bistro's violinist, two looks in the game's picture, walking and stopped at the couple's table with her back to us: violinist-looks.png"""
import sys
from pathlib import Path
R = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(R / "tools"))
import playtest as pt, walk
from build_atrium import washed
from playtest import exact_x, wait
from PIL import Image, ImageDraw, ImageFont
S = "window.__ship"; OUT = Path(__file__).resolve().parent; F = ImageFont.truetype("arialbd.ttf", 20); T = R / "assets/source/people/violinist-raw/tries"
b = pt.Browser(stepped=True)
try:
    b.open("?reset&play&at=bistro&cards=all", start=None); b.teleport(exact_x(203.1), pt.D12); wait(1.2); bg = walk.snap(b).convert("RGBA"); v = b.eval(f"[{S}.cameras.main.worldView.x, {S}.cameras.main.worldView.y]")
finally: b.close()
def put(im, n, d, m, wash=0):
    p = Image.open(T / n / f"{d}.png"); bb = p.getbbox(); p = p.crop(bb)
    if wash: p = washed(p, wash)
    im.alpha_composite(p, (round(exact_x(m) - v[0] - p.width / 2), round(417 - v[1] - p.height)))
o = Image.new("RGB", (2 * 970, 2 * 570), "white"); dr = ImageDraw.Draw(o)
for j, (n, name) in enumerate((("A", "12AL"), ("B", "12AM"))):
    for i, (d, m, w, t) in enumerate((("east", 204.6, 0, "walking, in her way"), ("north", 206.3, 0.2, "stopped at their table, out of her way"))):
        im = bg.copy(); put(im, n, d, m, w); x, y = i * 970, j * 570
        dr.text((x + 6, y + 2), f"{name}  {t}", "black", F); c = im.convert("RGB").crop((110, 40, 430, 220)).resize((960, 540), 0); o.paste(c, (x, y + 28))
o.save(OUT / "violinist-looks.png")
