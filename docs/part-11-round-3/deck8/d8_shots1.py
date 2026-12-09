import sys, json
from pathlib import Path
ROOT = Path("C:/Users/ramze/Development/mysterious_female-fill-ship")
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image, ImageDraw
import playtest as pt, walk
from build_ship_map import FLOOR_ROW, TILE, exact_x
OUT = Path("C:/Users/ramze/AppData/Local/Temp/deck8")
S = "window.__ship"
fy = FLOOR_ROW[8] * TILE
def X(m): return exact_x(m)
SPOTS = [
    ("52", "The party's conga line: three kids in paper hats, to and fro; they only hold her", 56.8, 64.5, "inside", fy, 60.6),
    ("72", "The carpet fitter's roll on the atrium's gallery; a hop clears it", 96.0, 101.0, "inside", fy, 98.5),
    ("62", "A man with a giant inflatable flamingo fumbles for his key at 155.6 m; he bounces her", 152.0, 157.3, "inside", fy, 154.6),
    ("79", "A washing line on a balcony (deck 8's part of row 79)", 94.0, 96.0, "promenade", 992, 95.0),
]
b = pt.Browser(stepped=True)
try:
    b.open("?reset&play&cards=all&at=gangway", start=None)
    pt.wait(1.5)
    b.eval(f"{S}.scareContact = () => false")
    for n, (row, what, a, z, route, y, mid) in enumerate(SPOTS, 1):
        b.eval(f"{S}.spawnAt({{x: {X(mid)}, y: {y}, route: '{route}'}})")
        b.advance(1.5, draw=False)
        img = walk.snap(b).convert("RGB")
        v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
        big = img.resize((960, 540), Image.NEAREST)
        d = ImageDraw.Draw(big)
        x0, x1 = (X(a) - v[0]) * 2, (X(z) - v[0]) * 2
        yy = (y - v[1]) * 2 + 8
        d.rectangle((x0, yy, x1, yy + 6), fill=(255, 230, 0))
        d.line((x0, yy - 30, x0, yy + 6), fill=(255, 230, 0), width=3)
        d.line((x1, yy - 30, x1, yy + 6), fill=(255, 230, 0), width=3)
        d.rectangle((0, 0, 960, 50), fill=(0, 0, 0))
        d.text((8, 3), f"{n}. Row {row}: deck 8, {a}-{z} m", fill=(255, 230, 0), font_size=20)
        d.text((8, 27), what, fill=(255, 255, 255), font_size=16)
        big.save(OUT / f"d8-{n}.png")
        print(n, v, b.eval(f"{S}.player.x"), X(a), X(z))
    print(b.eval("window.__errors || []"))
finally:
    b.close()
ims = [Image.open(OUT / f"d8-{i}.png") for i in range(1, 5)]
sh = Image.new("RGB", (1928, 1088), (255, 255, 255))
for i, im in enumerate(ims): sh.paste(im, ((i % 2) * 968, (i // 2) * 548))
sh.save(OUT / "deck8-sheet.png")
