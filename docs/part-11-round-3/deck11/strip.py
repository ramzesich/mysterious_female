"""Deck 11 end to end in one picture, in rows, at half the game's pixels, every item of the fill plan marked.
Into docs/part-11-round-3/deck11/deck11-items.png (and deck11-bare.png at the game's own pixels, nothing marked).

    python docs/part-11-round-3/deck11/strip.py"""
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
F = floor_y(11)
A, Z = 23.0, 247.0
STEP = 8.0
UP, DOWN = 140, 36
ITEMS = [(115.2, 118.4, "1  two sunbathers"), (160, 183, "2  34 the buffet"), (191.6, 195.2, "3  Washie"),
         (203.5, 208.5, "4  67 the waitress"), (235.4, 237.6, "5  71 the reader"),
         (56.5, 63.5, "6  70 cucumber eyes"), (73.0, 75.0, "7  L8 a lamp")]


def stand(m):
    """Where she stands (unseen) for the stretch at m: near it, but never where a scene begins (near-catch 5)."""
    if 118 < m < 136:
        return 113.0
    if 136 <= m < 160:
        return 159.0
    return min(max(m, 30.5), 243)


def main():
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play&cards=all", start=None)
        b.wait(1.0)
        b.eval(f"{S}.scareContact = () => false")        # (the gym's balls)
        out = Image.new("RGB", (int(X(Z) - X(A)), UP + DOWN))
        m = A
        while m < Z:
            L, R = int(X(m)), int(X(min(Z, m + STEP)))
            b.eval(f"{S}.spawnAt({{x: {X(stand(m + STEP / 2))}, y: {F}, route: 'inside'}})")
            b.advance(1.2, draw=False)
            b.eval(f"{S}.player.setAlpha(0)")
            b.eval(f"(() => {{ const s = {S}; s.cameras.main.stopFollow(); s.cameras.main.centerOn({(L + R) // 2}, {F - 52}); }})()")
            b.advance(0.3, draw=False)
            img = walk.snap(b)
            v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
            out.paste(img.crop((int(L - v[0]), int(F - UP - v[1]), int(R - v[0]), int(F + DOWN - v[1]))), (L - int(X(A)), 0))
            m += STEP
        print("errors:", b.eval("window.__errors || []"))
    finally:
        b.close()
    out.save(OUT / "deck11-bare.png")
    k = 2
    small = out.resize((out.width // k, out.height // k), Image.BOX)
    rows = 4
    span = (Z - A) / rows
    pxm = 48 / k
    W = int(span * pxm) + 20
    band = small.height
    rowh = 22 + band + 20
    sheet = Image.new("RGB", (W, rows * rowh + 4), (24, 24, 30))
    d = ImageDraw.Draw(sheet, "RGBA")
    for r in range(rows):
        a = A + r * span
        x0, y = int((a - A) * pxm), r * rowh + 22
        sheet.paste(small.crop((x0, 0, x0 + int(span * pxm), band)), (10, y))
        for m0, m1, text in ITEMS:
            if m1 <= a or m0 >= a + span:
                continue
            xa, xb = 10 + int((max(m0, a) - a) * pxm), 10 + int((min(m1, a + span) - a) * pxm)
            d.rectangle([xa, y, xb, y + band - 1], fill=(255, 220, 0, 45), outline=(255, 220, 0, 255), width=2)
            d.rectangle([xa, y - 17, xa + 6 * len(text) + 8, y - 3], fill=(0, 0, 0, 210))
            d.text((xa + 3, y - 16), text, fill=(255, 220, 0))
        for m in range(int(a), int(a + span) + 1):
            if m % 5 == 0:
                x = 10 + int((m - a) * pxm)
                d.line([(x, y + band), (x, y + band + 4)], fill=(255, 255, 255))
                d.text((x + 2, y + band + 3), str(m), fill=(255, 255, 255))
    p = OUT / "deck11-items.png"
    sheet.save(p)
    print(p, sheet.size)


if __name__ == "__main__":
    main()
