"""Row 93's spot (2026-12-06): the Stardust balcony round 227.0 m as built, from the renderer, she out of sight;
the lighting man's approved place marked. Into docs/part-11-round-3/deck7/r93-spot.png.

    python docs/part-11-round-3/deck7/r93_spot.py"""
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
L = int(X(221.5))
BOX = (L, D7 - 150, L + 478, D7 + 4)


def main():
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play", start=None)
        b.wait(1.0)
        b.eval(f"{S}.spawnAt({{x: {X(226.0)}, y: {D7}, route: 'inside'}})")
        b.wait(1.0)
        b.eval(f"{S}.player.setAlpha(0)")
        b.eval(f"(() => {{ const s = {S}; s.cameras.main.stopFollow(); s.cameras.main.centerOn({(BOX[0] + BOX[2]) // 2}, {D7 - 72}); }})()")
        b.advance(0.5, draw=False)
        img = walk.snap(b)
        v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
        print("errors:", b.eval("window.__errors || []"))
    finally:
        b.close()
    shot = img.crop((int(BOX[0] - v[0]), int(BOX[1] - v[1]), int(BOX[2] - v[0]), int(BOX[3] - v[1])))
    Z = 3
    big = shot.resize((shot.width * Z, shot.height * Z), Image.NEAREST)
    d = ImageDraw.Draw(big)
    for m, col in ((227.0, (255, 220, 0)),):
        x = (int(X(m)) - BOX[0]) * Z
        for y in range(0, big.height, 12):
            d.line([(x, y), (x, y + 6)], fill=col, width=3)
        d.text((x + 6, 6), f"{m} m", fill=col)
    for m in (222, 224, 226, 228, 230, 232):
        x = (int(X(m)) - BOX[0]) * Z
        d.line([(x, big.height - 10), (x, big.height)], fill=(255, 255, 255), width=2)
        d.text((x + 3, big.height - 22), str(m), fill=(255, 255, 255))
    big.save(OUT / "r93-spot.png")


if __name__ == "__main__":
    main()
