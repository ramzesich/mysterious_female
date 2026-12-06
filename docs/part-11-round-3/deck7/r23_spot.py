"""Row 23's spot (2026-12-06): deck 7's Tradewinds, 171 to 188 m, as built after row 31, from the renderer; she at
178 m for scale. Metre marks along the floor; the carton's way (its middle's limits, door to door) and the shopper's
place marked. Into docs/part-11-round-3/deck7/r23-spot.png (2x).

    python docs/part-11-round-3/deck7/r23_spot.py"""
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
L, R = int(X(171.0)), int(X(188.0))


def main():
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play&cards=all", start=None)
        pt.wait(1.0)
        b.eval(f"{S}.spawnAt({{x: {X(179.5)}, y: {D7}}})")
        pt.wait(1.0)
        a = Image.new("RGB", (R - L, 144))
        for cx in (int(X(175.0)), int(X(184.0))):
            b.eval(f"(() => {{ const s = {S}; s.cameras.main.stopFollow(); s.cameras.main.centerOn({cx}, {D7 - 60}); }})()")
            b.advance(0.6, draw=False)
            img = walk.snap(b)
            v = b.eval(f"(c => [c.worldView.x, c.worldView.y, c.worldView.width])({S}.cameras.main)")
            x0 = max(L, int(v[0])) if cx > X(180) else L
            x1 = R if cx > X(180) else int(X(179.5))
            if cx > X(180):
                x0 = int(X(179.5))
            a.paste(img.crop((int(x0 - v[0]), int(D7 - 136 - v[1]), int(x1 - v[0]), int(D7 + 8 - v[1]))), (x0 - L, 0))
        span = b.eval(f"(m => [m.span.lo, m.span.hi, m.x, m.img.width])({S}.world.movers.find(m => m.span))")
        shop = b.eval(f"(p => p && [p.sprite ? p.sprite.x : p.x])({S}.world.people.byId.amb_shopper)")
        print("errors:", b.eval("window.__errors || []"), "span", span, "shopper", shop)
    finally:
        b.close()
    Z = 2
    w, h = a.width * Z, a.height * Z
    sheet = Image.new("RGB", (w, h + 30), (255, 255, 255))
    sheet.paste(a.convert("RGB").resize((w, h), Image.NEAREST), (0, 0))
    d = ImageDraw.Draw(sheet)
    for m in range(171, 189):
        x = (int(X(m)) - L) * Z
        d.line([(x, h), (x, h + 8)], fill=(0, 0, 0), width=2)
        d.text((x + 2, h + 10), str(m), fill=(0, 0, 0))
    lo, hi, _, cw = span
    d.rectangle([(int(lo - cw / 2) - L) * Z, h + 24, (int(hi + cw / 2) - L) * Z, h + 29], fill=(230, 120, 0))
    sheet.save(OUT / "r23-spot.png")
    print(sheet.size)


if __name__ == "__main__":
    main()
