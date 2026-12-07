"""Row 50's spot (2026-12-07): deck 7's casino, 150 to 172 m, as built, stitched from the renderer; she at 160.2 m for
scale; metre marks; the plan's walk (157.0 to 164.2 m) in orange. Into r50-spot.png (2x).

    python docs/part-11-round-3/deck7/r50_spot.py"""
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
A, B = 150, 172
L, R = int(X(A)), int(X(B))


def main():
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play&cards=all", start=None)
        pt.wait(1.0)
        b.eval(f"{S}.spawnAt({{x: {X(160.2)}, y: {D7}}})")
        pt.wait(1.0)
        a = Image.new("RGB", (R - L, 144))
        for lo, hi in ((150, 157.5), (157.5, 165), (165, 172)):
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
    Z = 2
    sh = Image.new("RGB", (a.width * Z, 144 * Z + 34), (255, 255, 255))
    sh.paste(a.resize((a.width * Z, 144 * Z), Image.NEAREST), (0, 0))
    d = ImageDraw.Draw(sh)
    for m in range(A, B + 1):
        x = (int(X(m)) - L) * Z
        d.line([(x, 288), (x, 296)], fill=(0, 0, 0), width=2)
        d.text((x + 3, 298), str(m), fill=(0, 0, 0))
    d.rectangle([(int(X(157.0)) - L) * Z, 314, (int(X(164.2)) - L) * Z, 320], fill=(230, 120, 0))
    sh.save(OUT / "r50-spot.png")
    print(sh.size)


if __name__ == "__main__":
    main()
