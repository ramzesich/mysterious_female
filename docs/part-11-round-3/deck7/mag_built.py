"""Magnum's as built after the user's three fixes (2026-12-05): no decanter on the floor, its props
washed 8% (the people by them), the new pianist at his piano washed 20%. Its whole length, 109.5 to 130 m, in two shots from the renderer.

    python docs/part-11-round-3/deck7/mag_built.py
Into docs/part-11-round-3/deck7/mag-built.png (2x).
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image  # noqa: E402

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import D7, exact_x as X, wait  # noqa: E402

OUT = Path(__file__).resolve().parent
S = "window.__ship"


def main():
    b = pt.Browser(stepped=True)
    shots = []
    try:
        b.open("?play&at=cork7", start=None)
        wait(1.0)
        for m0, her in ((109.6, 110.6), (119.6, 128.6)):
            b.eval(f"{S}.spawnAt({{x: {X(her)}, y: {D7}, route: 'inside'}})")
            wait(1.5)
            b.eval(f"(() => {{ const s = {S}; s.cameras.main.stopFollow(); s.cameras.main.centerOn({X(m0 + 5)}, {D7 - 60}); }})()")
            wait(0.4)
            img = walk.snap(b)
            v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
            box = (X(m0), D7 - 130, X(m0 + 10), D7 + 6)
            shots.append(img.crop((int(box[0] - v[0]), int(box[1] - v[1]), int(box[2] - v[0]), int(box[3] - v[1]))).convert("RGB"))
        print("errors:", b.errors[-3:])
    finally:
        b.close()
    w, h = shots[0].size
    out = Image.new("RGB", (w * 4, h * 2), (255, 255, 255))
    for i, s in enumerate(shots):
        out.paste(s.resize((w * 2, h * 2), Image.NEAREST), (i * w * 2, 0))
    out.save(OUT / "mag-built.png")


if __name__ == "__main__":
    main()
