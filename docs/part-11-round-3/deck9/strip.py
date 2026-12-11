"""Deck 9 end to end in one picture: the corridor inside and the balcony row outside, aligned by metre, in three rows,
at half the game's pixels; every item still to build marked. Into docs/part-11-round-3/deck9/deck9-items.png.

    python docs/part-11-round-3/deck9/strip.py"""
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
D9 = floor_y(9)
A, Z = 24.0, 250.0
STEP = 8.0
INSIDE = [(121.9, 128.6, "1  51 room service"), (233.5, 241.5, "2  63 kid in a cape"), (83, 91, "5  73 scooter"),
          (104.7, None, "6  deck-plan man"), (30, 54, "8  P placeholder"), (54, 70, "7  officer's round")]
OUTSIDE = [(65.5, 68.1, "3  T tangerine"), (86, None, "4  79 gull"), (107, None, "4  79 occupied")]


def shoot(b, route):
    b.eval(f"{S}.spawnAt({{x: {X(A + 4)}, y: {D9}, route: '{route}'}})")
    b.wait(1.0)
    b.eval(f"{S}.player.setAlpha(0)")
    out = Image.new("RGB", (int(X(Z) - X(A)), 154))
    m = A
    while m < Z:
        L, R = int(X(m)), int(X(min(Z, m + STEP)))
        if route != "inside":
            # (Stood on the row itself, each stretch: from far off the balconies show dimmed.)
            b.eval(f"{S}.spawnAt({{x: {X(min(max(m + 4, 66.5), 241))}, y: {D9}, route: '{route}'}})")
            b.advance(0.6, draw=False)
            b.eval(f"{S}.player.setAlpha(0)")
        b.eval(f"(() => {{ const s = {S}; s.cameras.main.stopFollow(); s.cameras.main.centerOn({(L + R) // 2}, {D9 - 72}); }})()")
        b.advance(0.4, draw=False)
        img = walk.snap(b)
        v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
        out.paste(img.crop((int(L - v[0]), int(D9 - 150 - v[1]), int(R - v[0]), int(D9 + 4 - v[1]))), (L - int(X(A)), 0))
        m += STEP
    return out


def main():
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play&cards=all", start=None)
        b.wait(1.0)
        ins = shoot(b, "inside")
        out = shoot(b, "promenade")
        print("errors:", b.eval("window.__errors || []"))
    finally:
        b.close()
    k = 2                                       # half the game's px
    ins = ins.resize((ins.width // k, ins.height // k), Image.BOX)
    out = out.resize((out.width // k, out.height // k), Image.BOX)
    rows = 3
    span = (Z - A) / rows
    pxm = 48 / k
    W = int(span * pxm) + 70
    band = ins.height
    rowh = 22 + band + 4 + band + 16
    sheet = Image.new("RGB", (W, rows * rowh + 6), (24, 24, 30))
    d = ImageDraw.Draw(sheet, "RGBA")
    for r in range(rows):
        a = A + r * span
        x0 = int((a - A) * pxm)
        y0 = r * rowh + 22
        for j, (img, label) in enumerate(((ins, "inside"), (out, "balconies"))):
            y = y0 + j * (band + 4)
            sheet.paste(img.crop((x0, 0, x0 + int(span * pxm), band)), (64, y))
            d.text((4, y + band // 2 - 6), label, fill=(220, 220, 220))
        for j, marks in enumerate((INSIDE, OUTSIDE)):
            y = y0 + j * (band + 4)
            for m0, m1, text in marks:
                if not (a - 0.5 <= m0 < a + span):
                    continue
                xa = 64 + int((m0 - a) * pxm)
                if m1:
                    xb = 64 + int((min(m1, a + span) - a) * pxm)
                    d.rectangle([xa, y, xb, y + band - 1], fill=(255, 220, 0, 60), outline=(255, 220, 0, 255), width=2)
                else:
                    d.rectangle([xa - 1, y, xa + 1, y + band - 1], fill=(255, 220, 0, 255))
                ty = y0 - 18 if j == 0 else y + band - 14
                d.rectangle([xa, ty, xa + 6 * len(text) + 6, ty + 13], fill=(0, 0, 0, 210))
                d.text((xa + 3, ty + 1), text, fill=(255, 220, 0))
        ty = y0 + 2 * band + 6
        for m in range(int(a), int(a + span) + 1):
            if m % 5 == 0:
                x = 64 + int((m - a) * pxm)
                d.line([(x, ty), (x, ty + 4)], fill=(255, 255, 255))
                d.text((x + 2, ty + 2), str(m), fill=(255, 255, 255))
    p = OUT / "deck9-items.png"
    sheet.save(p)
    print(p, sheet.size)


if __name__ == "__main__":
    main()
