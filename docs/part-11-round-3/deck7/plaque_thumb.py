"""The plaque wall's small copy of the user's watercolour (2026-12-06): three PixelLab redraws at 18 x 22, each in the
photo slots' gold frame (tools/frame_nook_thumb.py's), 24 x 28 as the certificate; laid where the certificate hangs, over
the wall as the renderer draws it, she away; the certificate as it is first. Into
docs/part-11-round-3/deck7/plaque-thumb.png (3x).

    python docs/part-11-round-3/deck7/plaque_thumb.py"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image, ImageDraw  # noqa: E402

import check_overlaps as C  # noqa: E402
import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import D7, exact_x as X  # noqa: E402

OUT = Path(__file__).resolve().parent
SRC = ROOT / "assets" / "source" / "photos" / "plaque"
S = "window.__ship"


def framed(t):
    W, H = t.width + 6, t.height + 6
    f = Image.new("RGBA", (W, H), (0x2e, 0x22, 0x2f, 255))
    f.paste((0xd9, 0xa4, 0x3b, 255), (1, 1, W - 1, H - 1))
    f.paste((0xf0, 0xc8, 0x60, 255), (1, 1, W - 1, 2))
    f.alpha_composite(t.convert("RGBA"), (3, 3))
    return f


def main():
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play", start=None)
        pt.wait(1.0)
        b.eval(f"{S}.spawnAt({{x: {X(87.5)}, y: {D7}, route: 'inside'}})")
        pt.wait(1.0)
        b.eval(f"{S}.player.setAlpha(0)")
        x0, x1 = int(X(82.6)), int(X(86.8))
        b.eval(f"(() => {{ const s = {S}; s.cameras.main.stopFollow(); s.cameras.main.centerOn({(x0 + x1) // 2}, {D7 - 55}); }})()")
        b.advance(0.3, draw=False)
        objs = json.loads(b.eval(C.DUMP))
        cert = [o for o in objs if C.name_of(o).startswith("certificate") and abs(o["x"] + o["w"] / 2 - X(84.03)) < 20]
        print("certificate:", [(C.name_of(o), o["x"], o["y"], o["w"], o["h"]) for o in cert])
        img = walk.snap(b)
        v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
    finally:
        b.close()
    c = cert[0]
    box = (int(x0 - v[0]), int(D7 - 110 - v[1]), int(x1 - v[0]), int(D7 + 4 - v[1]))
    wall = img.crop(box).convert("RGBA")
    cx, cy = int(c["x"] - x0), int(c["y"] - (D7 - 110))
    tiles = [("as it is", wall)]
    from build_people import washed
    for i, tag in ((5, "BS"), (6, "BT")):
        f = framed(Image.open(SRC / f"thumb{i}.png"))
        f.save(SRC / f"framed{i}.png")
        for k, how in ((0.0, "full colour"), (0.2, "washed 20%")):
            t = wall.copy()
            t.alpha_composite(washed(f, k) if k else f, (cx, cy))
            tiles.append((f"{tag}, {how}", t))
    Z = 3
    w, h = wall.width * Z, wall.height * Z
    sheet = Image.new("RGB", (len(tiles) * (w + 8), h + 18), (255, 255, 255))
    d = ImageDraw.Draw(sheet)
    for k, (tag, t) in enumerate(tiles):
        sheet.paste(t.convert("RGB").resize((w, h), Image.NEAREST), (k * (w + 8), 0))
        d.text((k * (w + 8) + 2, h + 3), tag, fill=(0, 0, 0))
    sheet.save(OUT / "plaque-thumb.png")


if __name__ == "__main__":
    main()
