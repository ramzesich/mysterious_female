"""Deck 9's item T placed (2026-12-12): the first balcony, 61.5 to 71.5 m, at 3x with she standing aft of the
table, and the new tangerine beside the aft balcony's one at 8x (the same table, the same spot on it).
Into docs/part-11-round-3/deck9/t-place.png.

    python docs/part-11-round-3/deck9/t_place.py"""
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


def tx(b, tid):
    return b.eval(f"{S}.tangerines.find(t => t.id === '{tid}').sprite.x")


def view(b, cx, top, bottom, left, right):
    b.eval(f"(() => {{ const c = {S}.cameras.main; c.stopFollow(); c.centerOn({cx}, {D9 - 60}); }})()")
    b.advance(0.5, draw=False)
    img = walk.snap(b)
    v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
    return img.crop((int(left - v[0]), int(D9 - top - v[1]), int(right - v[0]), int(D9 + bottom - v[1])))


def main():
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play&cards=all", start=None)
        b.wait(1.0)
        b.eval(f"{S}.spawnAt({{x: {X(68.3)}, y: {D9}, route: 'promenade'}})")
        b.wait(1.2)
        L, R = int(X(61.5)), int(X(71.5))
        wide = view(b, (L + R) // 2, 130, 10, L, R)
        f = tx(b, "tan_9_balc_fwd")
        near_f = view(b, f, 40, 4, f - 24, f + 24)
        b.eval(f"{S}.spawnAt({{x: {X(236.5)}, y: {D9}, route: 'promenade'}})")
        b.wait(1.2)
        a = tx(b, "tan_9_balc")
        near_a = view(b, a, 40, 4, a - 24, a + 24)
        print("fwd at m", round((f - 480) / 48, 2), "errors:", b.eval("window.__errors || []"))
    finally:
        b.close()
    w3 = wide.resize((wide.width * 3, wide.height * 3), Image.NEAREST)
    d = ImageDraw.Draw(w3)
    for m in (65.5, 68.1):
        x = (int(X(m)) - L) * 3
        for y in range(0, w3.height, 12):
            d.line([(x, y), (x, y + 6)], fill=(255, 220, 0), width=3)
    n = [p.resize((p.width * 8, p.height * 8), Image.NEAREST) for p in (near_f, near_a)]
    out = Image.new("RGB", (w3.width, w3.height + 36 + n[0].height), (40, 40, 40))
    out.paste(w3, (0, 0))
    d = ImageDraw.Draw(out)
    for i, (p, name) in enumerate(zip(n, ("new: deck 9's first balcony", "the aft balcony's, as you set it"))):
        x0 = i * (p.width + 16)
        d.text((x0 + 4, w3.height + 12), name, fill=(255, 255, 255))
        out.paste(p, (x0, w3.height + 36))
    out.save(OUT / "t-place.png")
    print(OUT / "t-place.png")


if __name__ == "__main__":
    main()
