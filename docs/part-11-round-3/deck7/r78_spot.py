"""Row 78's spot (2026-12-06): the boat walkway round 134 m as built, from the renderer, she 3 m forward of it, and the
same with the game's own life-jacket box (`thing:lifejacket-box`, book 11's at 230 m) laid at 134 m as a solid would be
(its depth, on the walkway's floor); she at the box for scale. Into docs/part-11-round-3/deck7/r78-spot.png (2x).

    python docs/part-11-round-3/deck7/r78_spot.py"""
import json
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
M = 134.0
L, R = int(X(128.0)), int(X(140.0))


def shot(b):
    b.eval(f"(() => {{ const s = {S}; s.cameras.main.stopFollow(); s.cameras.main.centerOn({(L + R) // 2}, {D7 - 60}); }})()")
    b.advance(0.4, draw=False)
    img = walk.snap(b)
    v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
    return img.crop((int(L - v[0]), int(D7 - 130 - v[1]), int(R - v[0]), int(D7 + 8 - v[1])))


def main():
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play&cards=all", start=None)
        pt.wait(1.0)
        b.eval(f"{S}.spawnAt({{x: {X(M - 3.4)}, y: {D7}, route: 'walkway'}})")
        pt.wait(1.0)
        print("route:", b.state().get("route"), b.state()["x"], b.state()["y"])
        a = shot(b)
        info = b.eval(f"""(() => {{ const s = {S}, w = s.world;
            const img = w.image({X(M)}, {D7}, 'thing:lifejacket-box').setOrigin(0.5, 1).setDepth(w.depthFor('walkway') - 0.01);
            w.add([img]); return JSON.stringify([img.width, img.height, img.depth, s.player.depth]); }})()""")
        print("box w, h, depth; her depth:", info)
        bx = shot(b)
        b.eval(f"{S}.spawnAt({{x: {X(M) - 22}, y: {D7}, route: 'walkway'}})")
        pt.wait(0.6)
        c = shot(b)
        print("errors:", b.eval("window.__errors || []"))
    finally:
        b.close()
    Z = 2
    tiles = [(a, "as it is (she 3.4 m forward)"), (bx, "the box at 134 m"), (c, "she beside it")]
    w, h = a.width * Z, a.height * Z
    sheet = Image.new("RGB", (w, len(tiles) * (h + 16)), (255, 255, 255))
    d = ImageDraw.Draw(sheet)
    for k, (t, tag) in enumerate(tiles):
        sheet.paste(t.resize((w, h), Image.NEAREST), (0, k * (h + 16)))
        d.text((2, k * (h + 16) + h + 2), tag, fill=(0, 0, 0))
        for m in range(129, 140):
            x = (int(X(m)) - L) * Z
            d.line([(x, k * (h + 16) + h - 8), (x, k * (h + 16) + h)], fill=(255, 255, 255), width=2)
            d.text((x + 2, k * (h + 16) + h - 20), str(m), fill=(255, 255, 255))
    sheet.save(OUT / "r78-spot.png")


if __name__ == "__main__":
    main()
