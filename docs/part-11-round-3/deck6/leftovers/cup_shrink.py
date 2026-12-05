"""The rolling cup a little smaller (the user, 2026-12-05: "shrink a little bit the rolling coke, it is too large"): the
lid's base (assets/source/things/tries/deck6/cup-base.png, 16 x 17) shrunk by each px's commonest colour to a few sizes,
for a look beside the current one. Into cup-shrink.png (10x) beside this file.
    python docs/part-11-round-3/deck6/leftovers/cup_shrink.py"""
from collections import Counter
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[4]
OUT = Path(__file__).resolve().parent
BASE = Image.open(ROOT / "assets/source/things/tries/deck6/cup-base.png").convert("RGBA")


def shrink(im, w, h):
    out = Image.new("RGBA", (w, h))
    sx, sy = im.width / w, im.height / h
    for y in range(h):
        for x in range(w):
            c = Counter()
            for yy in range(int(y * sy), max(int(y * sy) + 1, int((y + 1) * sy + 0.999))):
                for xx in range(int(x * sx), max(int(x * sx) + 1, int((x + 1) * sx + 0.999))):
                    if xx < im.width and yy < im.height:
                        p = im.getpixel((xx, yy))
                        c[p if p[3] else (0, 0, 0, 0)] += 1
            out.putpixel((x, y), c.most_common(1)[0][0])
    return out


def main():
    b = BASE.crop(BASE.getbbox())
    sizes = [(b.width, b.height), (14, 15), (13, 14), (12, 13)]
    tiles = [b] + [shrink(b, w, h) for w, h in sizes[1:]]
    for t, (w, h) in zip(tiles, sizes):
        t.save(OUT / f"cup-base-{w}.png")
    Z = 10
    sheet = Image.new("RGBA", (sum(t.width * Z + 20 for t in tiles), b.height * Z + 10), (60, 50, 70, 255))
    x = 0
    for t in tiles:
        sheet.alpha_composite(t.resize((t.width * Z, t.height * Z), Image.NEAREST), (x, sheet.height - t.height * Z - 5))
        x += t.width * Z + 20
    sheet.save(OUT / "cup-shrink.png")


if __name__ == "__main__":
    main()
