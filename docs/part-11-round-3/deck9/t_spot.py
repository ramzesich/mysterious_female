"""Deck 9's item T (2026-12-12): the first balcony, 65.5 to 68.1 m, as built, she standing on it; and deck 9's balcony
tangerine aft (240 m) as it lies today, for comparison. Into docs/part-11-round-3/deck9/t-spot.png.

    python docs/part-11-round-3/deck9/t_spot.py"""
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


def shot(b, m_her, m0, m1):
    b.eval(f"{S}.spawnAt({{x: {X(m_her)}, y: {D9}, route: 'promenade'}})")
    b.wait(1.2)
    L, R = int(X(m0)), int(X(m1))
    b.eval(f"(() => {{ const s = {S}; s.cameras.main.stopFollow(); s.cameras.main.centerOn({(L + R) // 2}, {D9 - 60}); }})()")
    b.advance(0.5, draw=False)
    img = walk.snap(b)
    v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
    return img.crop((int(L - v[0]), int(D9 - 130 - v[1]), int(R - v[0]), int(D9 + 10 - v[1]))), L


def main():
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play&cards=all", start=None)
        b.wait(1.0)
        a, La = shot(b, 66.0, 61.5, 71.5)
        c, Lc = shot(b, 236.5, 235.0, 245.0)
        print("errors:", b.eval("window.__errors || []"))
    finally:
        b.close()
    Z = 3
    rows = []
    for img, L, marks in ((a, La, (65.5, 68.1)), (c, Lc, ())):
        big = img.resize((img.width * Z, img.height * Z), Image.NEAREST)
        d = ImageDraw.Draw(big)
        for m in marks:
            x = (int(X(m)) - L) * Z
            for y in range(0, big.height, 12):
                d.line([(x, y), (x, y + 6)], fill=(255, 220, 0), width=3)
        rows.append(big)
    out = Image.new("RGB", (max(r.width for r in rows), sum(r.height for r in rows) + 8), (40, 40, 40))
    y = 0
    for r in rows:
        out.paste(r, (0, y))
        y += r.height + 8
    out.save(OUT / "t-spot.png")
    print(OUT / "t-spot.png")


if __name__ == "__main__":
    main()
