"""Row H: the boat walkway's forward end, 98 to 114 m, as built, from the renderer, shot in two strips (each inside the
camera's view) and joined; she at 103 m for scale. Metre marks along the floor. Into
docs/part-11-round-3/deck7/h-end.png (2x).

    python docs/part-11-round-3/deck7/h_end.py"""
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
A, B = 98.0, 114.0
L, R = int(X(A)), int(X(B))
TOP, BOT = D7 - 150, D7 + 8


def strip(b, l, r):
    b.eval(f"(() => {{ const s = {S}; s.cameras.main.stopFollow(); s.cameras.main.centerOn({(l + r) // 2}, {D7 - 60}); }})()")
    b.advance(0.4, draw=False)
    img = walk.snap(b)
    v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
    return img.crop((int(l - v[0]), int(TOP - v[1]), int(r - v[0]), int(BOT - v[1])))


def main():
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play&cards=all", start=None)
        pt.wait(1.0)
        b.eval(f"{S}.spawnAt({{x: {X(103.0)}, y: {D7}, route: 'walkway'}})")
        pt.wait(1.0)
        mid = (L + R) // 2
        a, c = strip(b, L, mid), strip(b, mid, R)
        print("errors:", b.eval("window.__errors || []"))
    finally:
        b.close()
    img = Image.new("RGB", (R - L, BOT - TOP))
    img.paste(a, (0, 0))
    img.paste(c, (mid - L, 0))
    Z = 2
    w, h = img.width * Z, img.height * Z
    sheet = img.resize((w, h), Image.NEAREST)
    d = ImageDraw.Draw(sheet)
    for m in range(int(A) + 1, int(B)):
        x = (int(X(m)) - L) * Z
        d.line([(x, h - 8), (x, h)], fill=(255, 255, 255), width=2)
        d.text((x + 2, h - 20), str(m), fill=(255, 255, 255))
    sheet.save(OUT / "h-end.png")
    print(sheet.size)


if __name__ == "__main__":
    main()
