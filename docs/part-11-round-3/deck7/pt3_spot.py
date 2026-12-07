"""Deck 7's play-test, 3 (2026-12-07): deck 7 from Entourage's aft half to the plaques, 56 to 102 m, as built, stitched from
the renderer, in two rows with metre marks, into pt3-spot.png (2x).

    python docs/part-11-round-3/deck7/pt3_spot.py"""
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
A, B = 56, 102
L, R = int(X(A)), int(X(B))


def main():
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play&cards=all", start=None)
        pt.wait(1.0)
        b.eval(f"{S}.spawnAt({{x: {X(72.0)}, y: {D7}}})")
        pt.wait(1.0)
        a = Image.new("RGB", (R - L, 144))
        for lo, hi in [(m, min(m + 7, 102)) for m in range(56, 102, 7)]:
            cx = X((lo + hi) / 2)
            b.eval(f"(() => {{ const c = {S}.cameras.main; c.stopFollow(); c.centerOn({cx}, {D7 - 60}); }})()")
            b.advance(0.4, draw=False)
            img = walk.snap(b)
            v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
            x0, x1 = int(X(lo)), int(X(hi))
            a.paste(img.crop((int(x0 - v[0]), int(D7 - 136 - v[1]), int(x1 - v[0]), int(D7 + 8 - v[1]))), (x0 - L, 0))
        print("errors:", b.eval("window.__errors || []"))
    finally:
        b.close()
    a.save(OUT / "pt3-spot-1x.png")
    Z, rows = 2, []
    for lo, hi in ((56, 71.5), (71.5, 87), (87, 102)):
        x0, x1 = int(X(lo)) - L, int(X(hi)) - L
        sh = Image.new("RGB", ((x1 - x0) * Z, 144 * Z + 20), (255, 255, 255))
        sh.paste(a.crop((x0, 0, x1, 144)).resize(((x1 - x0) * Z, 144 * Z), Image.NEAREST), (0, 0))
        d = ImageDraw.Draw(sh)
        for m in range(A, B + 1):
            x = (int(X(m)) - L - x0) * Z
            d.line([(x, 288), (x, 296)], fill=(0, 0, 0), width=2)
            d.text((x + 3, 296), str(m), fill=(0, 0, 0))
        rows.append(sh)
    W = max(r.width for r in rows)
    out = Image.new("RGB", (W, sum(r.height for r in rows)), (255, 255, 255))
    y = 0
    for r in rows:
        out.paste(r, (0, y))
        y += r.height
    out.save(OUT / "pt3-spot.png")
    print(out.size)


if __name__ == "__main__":
    main()
