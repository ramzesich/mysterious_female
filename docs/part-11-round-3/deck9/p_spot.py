"""Deck 9's placeholder P (2026-12-06): the officers' corridor 26 to 58 m as built, from the renderer, she out of
sight, the robot paused at its forward end; P's span (30 to 54 m) marked. Into docs/part-11-round-3/deck9/p-spot-*.png.

    python docs/part-11-round-3/deck9/p_spot.py"""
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
PARTS = [(26.0 + 8 * i, 34.0 + 8 * i) for i in range(4)]


def main():
    b = pt.Browser(stepped=True)
    shots = []
    try:
        b.open("?reset&play&cards=all", start=None)
        b.wait(1.0)
        b.eval(f"{S}.spawnAt({{x: {X(60.0)}, y: {D9}, route: 'inside'}})")
        b.wait(1.0)
        b.eval(f"{S}.player.setAlpha(0)")
        for a, z in PARTS:
            L, R = int(X(a)), int(X(z))
            box = (L, D9 - 150, R, D9 + 4)
            b.eval(f"(() => {{ const s = {S}; s.cameras.main.stopFollow(); s.cameras.main.centerOn({(L + R) // 2}, {D9 - 72}); }})()")
            b.advance(0.5, draw=False)
            img = walk.snap(b)
            v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
            shots.append((a, z, box, img.crop((int(box[0] - v[0]), int(box[1] - v[1]), int(box[2] - v[0]), int(box[3] - v[1])))))
        print("errors:", b.eval("window.__errors || []"))
    finally:
        b.close()
    strip = Image.new("RGB", (sum(sh.width for *_, sh in shots), shots[0][3].height))
    x0 = 0
    for *_, sh in shots:
        strip.paste(sh, (x0, 0))
        x0 += sh.width
    L0 = shots[0][2][0]
    half = strip.width // 2
    for i, (lo, hi) in enumerate(((0, half), (half, strip.width))):
        Z = 2
        part = strip.crop((lo, 0, hi, strip.height))
        big = part.resize((part.width * Z, part.height * Z), Image.NEAREST)
        d = ImageDraw.Draw(big)
        for m in range(26, 59):
            x = (int(X(m)) - L0 - lo) * Z
            if 0 <= x < big.width:
                yel = m in (30, 54)
                if yel:
                    for y in range(0, big.height, 12):
                        d.line([(x, y), (x, y + 6)], fill=(255, 220, 0), width=3)
                d.line([(x, big.height - 10), (x, big.height)], fill=(255, 255, 255), width=2)
                d.text((x + 3, big.height - 22), str(m), fill=(255, 255, 255))
        big.save(OUT / f"p-spot-{i + 1}.png")

if __name__ == "__main__":
    main()
