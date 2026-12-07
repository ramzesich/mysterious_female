"""Deck 7's play-test, 3, the forward lobby (2026-12-07): 72 to 84 m as built, from the renderer, 3x with metre marks.

    python docs/part-11-round-3/deck7/pt3b_spot.py"""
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
A, B = 72, 84


def main():
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play", start=None)
        pt.wait(1.0)
        b.eval(f"{S}.spawnAt({{x: {X(76.4)}, y: {D7}}})")
        pt.wait(1.0)
        a = Image.new("RGB", (int(X(B)) - int(X(A)), 144))
        for lo, hi in ((72, 78), (78, 84)):
            b.eval(f"(() => {{ const c = {S}.cameras.main; c.stopFollow(); c.centerOn({X((lo + hi) / 2)}, {D7 - 60}); }})()")
            b.advance(0.4, draw=False)
            img = walk.snap(b)
            v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
            x0, x1 = int(X(lo)), int(X(hi))
            a.paste(img.crop((int(x0 - v[0]), int(D7 - 136 - v[1]), int(x1 - v[0]), int(D7 + 8 - v[1]))), (x0 - int(X(A)), 0))
    finally:
        b.close()
    a.save(OUT / "pt3b-spot-1x.png")
    Z = 3
    sh = Image.new("RGB", (a.width * Z, 144 * Z + 18), (255, 255, 255))
    sh.paste(a.resize((a.width * Z, 144 * Z), Image.NEAREST), (0, 0))
    d = ImageDraw.Draw(sh)
    for m in range(A, B + 1):
        x = (int(X(m)) - int(X(A))) * Z
        d.line([(x, 432), (x, 438)], fill=(0, 0, 0), width=2)
        d.text((x + 3, 437), str(m), fill=(0, 0, 0))
    sh.save(OUT / "pt3b-spot.png")
    print(sh.size)


if __name__ == "__main__":
    main()
