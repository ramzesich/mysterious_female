"""The two sunbathers as they are (the user: "they do not fit our usual NPC's"): the place in the game's full view, she
beside them; and at 5x, them, deck 12's two and the old lady on her sunbed, she by each. Into docs/part-11-round-3/deck11/."""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image, ImageDraw  # noqa: E402
import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import floor_y, exact_x as X  # noqa: E402
OUT = Path(__file__).resolve().parent
S = "window.__ship"
b = pt.Browser(stepped=True)
crops = {}
try:
    b.open("?reset&play&cards=all", start=None)
    b.wait(1.0)
    b.eval(f"{S}.scareContact = () => false")
    for name, deck, m, span in (("sun11", 11, 114.4, (113.7, 118.6)), ("sun12", 12, 135.4, (134.7, 139.7)), ("lady", 12, 126.9, (126.2, 131.0))):
        F = floor_y(deck)
        b.eval(f"{S}.spawnAt({{x: {X(m)}, y: {F}, route: 'inside'}})")
        b.wait(1.2)
        img = walk.snap(b)
        v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
        if name == "sun11":
            img.resize((img.width * 2, img.height * 2), Image.NEAREST).save(OUT / "s1-place.png")
        L, R = int(X(span[0]) - v[0]), int(X(span[1]) - v[0])
        crops[name] = img.crop((L, int(F - 66 - v[1]), R, int(F + 14 - v[1])))
finally:
    b.close()
Z = 5
w = max(c.width for c in crops.values())
sheet = Image.new("RGB", (w * Z, sum(c.height * Z + 22 for c in crops.values())), (24, 24, 30))
d = ImageDraw.Draw(sheet)
y = 0
for k, t in (("sun11", "1. the two on deck 11, as they are"), ("lady", "2. the old lady on her sunbed (deck 12), for comparison"), ("sun12", "3. deck 12's two, the same kind")):
    d.text((6, y + 5), t, fill=(255, 220, 0))
    c = crops[k]
    sheet.paste(c.resize((c.width * Z, c.height * Z), Image.NEAREST), (0, y + 22))
    y += c.height * Z + 22
sheet.save(OUT / "s1-look.png")
print(sheet.size)
