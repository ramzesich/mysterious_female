"""Row 31's spot (2026-12-06): deck 7's Tradewinds, 172 to 190 m, as built, from the renderer; she at 181 m for scale.
Metre marks along the floor; the carton's planned span (182.0 to 184.2 m) and the perfume's puff (177.8 to 179.4 m)
marked. Into docs/part-11-round-3/deck7/r31-spot.png (2x).

    python docs/part-11-round-3/deck7/r31_spot.py"""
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
L, R = int(X(172.0)), int(X(190.0))


def main():
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play&cards=all", start=None)
        pt.wait(1.0)
        b.eval(f"{S}.spawnAt({{x: {X(181.0)}, y: {D7}}})")
        pt.wait(1.0)
        b.eval(f"(() => {{ const s = {S}; s.cameras.main.stopFollow(); s.cameras.main.centerOn({(L + R) // 2}, {D7 - 60}); }})()")
        b.advance(0.6, draw=False)
        img = walk.snap(b)
        v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
        a = img.crop((int(L - v[0]), int(D7 - 136 - v[1]), int(R - v[0]), int(D7 + 8 - v[1])))
        print("errors:", b.eval("window.__errors || []"))
    finally:
        b.close()
    Z = 2
    w, h = a.width * Z, a.height * Z
    sheet = Image.new("RGB", (w, h + 30), (255, 255, 255))
    sheet.paste(a.convert("RGB").resize((w, h), Image.NEAREST), (0, 0))
    d = ImageDraw.Draw(sheet)
    for m in range(172, 191):
        x = (int(X(m)) - L) * Z
        d.line([(x, h), (x, h + 8)], fill=(0, 0, 0), width=2)
        d.text((x + 2, h + 10), str(m), fill=(0, 0, 0))
    for (a0, a1, c) in [(182.0, 184.2, (230, 120, 0)), (177.8, 179.4, (220, 0, 160))]:
        d.rectangle([(int(X(a0)) - L) * Z, h + 24, (int(X(a1)) - L) * Z, h + 29], fill=c)
    sheet.save(OUT / "r31-spot.png")
    print(sheet.size)


if __name__ == "__main__":
    main()
