"""Row H's spot (2026-12-06): the boat walkway's forward end, 104 to 116 m, as built, from the renderer; she at 110.5 m
for scale. Metre marks along the floor. Into docs/part-11-round-3/deck7/h-spot.png (2x).

    python docs/part-11-round-3/deck7/h_spot.py"""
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
L, R = int(X(104.0)), int(X(116.0))


def shot(b):
    b.eval(f"(() => {{ const s = {S}; s.cameras.main.stopFollow(); s.cameras.main.centerOn({(L + R) // 2}, {D7 - 60}); }})()")
    b.advance(0.4, draw=False)
    img = walk.snap(b)
    v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
    return img.crop((int(L - v[0]), int(D7 - 140 - v[1]), int(R - v[0]), int(D7 + 8 - v[1])))


def main():
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play&cards=all", start=None)
        pt.wait(1.0)
        b.eval(f"{S}.spawnAt({{x: {X(110.5)}, y: {D7}, route: 'walkway'}})")
        pt.wait(1.0)
        print("route:", b.state().get("route"))
        a = shot(b)
        print("errors:", b.eval("window.__errors || []"))
    finally:
        b.close()
    Z = 2
    w, h = a.width * Z, a.height * Z
    sheet = a.resize((w, h), Image.NEAREST)
    d = ImageDraw.Draw(sheet)
    for m in range(105, 116):
        x = (int(X(m)) - L) * Z
        d.line([(x, h - 8), (x, h)], fill=(255, 255, 255), width=2)
        d.text((x + 2, h - 20), str(m), fill=(255, 255, 255))
    sheet.save(OUT / "h-spot.png")
    print(sheet.size)


if __name__ == "__main__":
    main()
