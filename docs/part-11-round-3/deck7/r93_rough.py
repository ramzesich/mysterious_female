"""Row 93's rough (2026-12-06, the user: "an electrician on a ladder, fixing a lamp above? Sparks flying down, and an
electricity discharge from above shocks us ... a narrower area, clear of the sitting neighbors"): the balcony round
227.0 m from the renderer (the two seats cleared, AK), she out of sight; drawn over it by rule: a lamp under the
ceiling, a step ladder, the deck 4 electrician standing in on its top, a narrow discharge from the lamp to the floor.
AR: the ladder in the middle empty seat's place (the seat out); AS: the ladder in front of the three empty seats.
Round 2 (the user: "AS, but 1. ... their shared center has to be at the center of the middle empty seat 2. The lamp has to
be mounted at the ceiling, above him and to the right of him, above the middle seat"): AS only, the ladder and the man
centred as one on the middle seat's drawn middle (measured: the seat shown less the seat hidden), the lamp flush under
the ceiling (its lowest row D7 - 129), right of him, over the seat. Into docs/part-11-round-3/deck7/r93-rough.png.

    python docs/part-11-round-3/deck7/r93_rough.py"""
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image, ImageDraw  # noqa: E402

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import D7, exact_x as X  # noqa: E402

OUT = Path(__file__).resolve().parent
S = "window.__ship"
L = int(X(222.5))
BOX = (L, D7 - 150, L + 380, D7 + 4)
MID = int(X(227.0))


def find(x):
    return f"""(() => {{ const all = []; const walk = o => {{ if (o.list) o.list.forEach(walk); all.push(o); }};
        {S}.children.list.forEach(walk);
        return all.find(o => o.type === 'Image' && o.texture.key === 'shipart' && Math.round(o.x) === {x}
        && Math.abs(o.y - {D7}) < 2 && /audience|theatre-seat/.test(o.frame.name)); }})()"""


def ceiling(img):
    """The ceiling's lowest row over the middle seat, in box px: the first row from the top whose colour is the wall's."""
    col = MID - BOX[0] - 30
    wall = img.getpixel((col, BOX[3] - BOX[1] - 80))
    for y in range(0, 100):
        if img.getpixel((col, y)) == wall:
            return y
    return 22


def draw(img, seat_mid):
    d = ImageDraw.Draw(img)
    fy = D7 - BOX[1]                     # the floor's row
    cy = (D7 - 128) - BOX[1]             # the wall's first row under the ceiling
    man = Image.open(ROOT / "assets/source/people/electrician/stand.png").convert("RGBA")
    man = man.crop(man.getbbox())
    top = fy - 58                        # the ladder's top
    # the ladder spans mx - 16 .. mx + 16, the man his width on its top: both centred on the seat's middle
    left = min(-16, -(man.width // 2))
    right = max(16, man.width - man.width // 2)
    mx = seat_mid - (left + right) // 2
    alu, dark = (196, 204, 214), (110, 118, 132)
    d.line([(mx - 6, top), (mx - 15, fy - 1)], fill=alu, width=2)
    d.line([(mx + 6, top), (mx + 15, fy - 1)], fill=dark, width=2)
    d.rectangle([mx - 8, top - 2, mx + 8, top], fill=alu)
    for k in range(1, 5):
        y = top + k * 11
        w = 6 + 9 * (y - top) / 58
        d.line([(mx - w, y), (mx - w + 5, y)], fill=alu, width=1)
    mxl = mx - man.width // 2
    img.paste(man, (mxl, top - 2 - man.height), man)
    # the lamp flush under the ceiling, right of him, over the seat; its discharge straight down
    lx = mxl + man.width - 1                # (his right edge: over the seat, 2 px in from its right end)
    d.rectangle([lx - 7, cy, lx + 7, cy + 3], fill=(150, 150, 160))
    d.rectangle([lx - 5, cy + 4, lx + 5, cy + 5], fill=(110, 110, 120))
    d.rectangle([lx - 3, cy + 6, lx + 3, cy + 7], fill=(255, 240, 170))
    rnd = random.Random(3)
    pts, x = [], lx
    for y in range(cy + 8, fy + 1, 6):
        pts.append((x, y))
        x = max(lx - 6, min(lx + 6, x + rnd.choice((-4, -2, 2, 4))))
    d.line(pts, fill=(255, 230, 120), width=3)
    d.line(pts, fill=(255, 255, 240), width=1)
    d.ellipse([lx - 7, fy - 3, lx + 7, fy + 1], outline=(255, 230, 120))
    print("seat middle", seat_mid + BOX[0], "ladder+man middle", mx + (left + right) // 2 + BOX[0], "lamp", lx + BOX[0])
    return lx


def main():
    b = pt.Browser(stepped=True)
    shots = []
    seat_mid = 0
    try:
        b.open("?reset&play", start=None)
        b.wait(1.0)
        b.eval(f"{S}.spawnAt({{x: {X(224.0)}, y: {D7}, route: 'inside'}})")
        b.wait(1.0)
        b.eval(f"{S}.player.setAlpha(0)")
        b.eval(f"(() => {{ const s = {S}; s.cameras.main.stopFollow(); s.cameras.main.centerOn({(BOX[0] + BOX[2]) // 2}, {D7 - 72}); }})()")
        grabs = []
        for hide in (True, False):
            b.eval(f"({find(MID)}).setVisible({'false' if hide else 'true'})")
            b.advance(0.2, draw=False)
            img = walk.snap(b)
            v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
            grabs.append(img.crop((int(BOX[0] - v[0]), int(BOX[1] - v[1]), int(BOX[2] - v[0]), int(BOX[3] - v[1]))).convert("RGB"))
        from PIL import ImageChops
        bb = ImageChops.difference(grabs[0], grabs[1]).getbbox()
        seat_mid = (bb[0] + bb[2]) // 2
        print("seat drawn", bb[0] + BOX[0], bb[2] + BOX[0])
        shots.append(("AS", grabs[1]))
        print("errors:", b.eval("window.__errors || []"))
    finally:
        b.close()
    Z = 3
    w, h = (BOX[2] - BOX[0]) * Z, (BOX[3] - BOX[1]) * Z
    sheet = Image.new("RGB", (w, (h + 30) * len(shots)), (255, 255, 255))
    d = ImageDraw.Draw(sheet)
    for i, (label, s) in enumerate(shots):
        lx = draw(s, seat_mid)
        y = i * (h + 30)
        d.text((8, y + 8), label, fill=(0, 0, 0))
        big = s.resize((w, h), Image.NEAREST)
        bd = ImageDraw.Draw(big)
        for m in (224, 225, 226, 227, 228, 229, 230):
            x = (int(X(m)) - BOX[0]) * Z
            bd.line([(x, h - 10), (x, h)], fill=(255, 255, 255), width=2)
            bd.text((x + 3, h - 22), str(m), fill=(255, 255, 255))
        sheet.paste(big, (0, y + 26))
    sheet.save(OUT / "r93-rough.png")


if __name__ == "__main__":
    main()
