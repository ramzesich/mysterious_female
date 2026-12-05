"""The Stardust Lounge's name stamped on the redrawn marquee (the generator's letters would be a scribble): three pixel
letterings tried on both redraws (Galmuri9 at 10, Pixelzone at 16, the signs' 5 px capitals made 7 rows tall), each
lit as the bulbs (their own pale yellow, a warmer row under it) with a dark shadow a px right and down, centred in the
red panel. Into marquee-letters.png (3x) beside this file, and marquee-<try>-<font>.png at 1x.
    python docs/part-11-round-3/deck6/leftovers/marquee_letters.py"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "tools"))
import pixelzone  # noqa: E402

OUT = Path(__file__).resolve().parent
NAME = "STARDUST LOUNGE"
PANEL = {"a": (19, 15, 108, 30), "b": (19, 17, 109, 30)}      # (the red inside: x0, y0, x1, y1, inclusive)
LIT, WARM, SHADOW = (253, 250, 218, 255), (252, 234, 136, 255), (62, 18, 22, 255)

G5 = {}
for line in (ROOT / "src/signs.js").read_text(encoding="utf8").splitlines()[12:24]:
    import re
    for k, v in re.findall(r"(?:'(.)'|\b([A-Z0-9])): '([.#|]+)'", line) and [(a or b, c) for a, b, c in re.findall(r"(?:'(.)'|\b([A-Z0-9])): '([.#|]+)'", line)]:
        G5[k] = v


def tall5(s):
    """The signs' 5 px capitals made 7 rows tall: their 2nd and 4th rows doubled."""
    cols = []
    for ch in s:
        if ch == " ":
            cols += [[False] * 7] * 3
            continue
        rows = G5[ch].split("|")
        rows = [rows[0], rows[1], rows[1], rows[2], rows[3], rows[3], rows[4]]
        w = len(rows[0])
        for x in range(w):
            cols.append([r[x] == "#" for r in rows])
        cols.append([False] * 7)
    a = np.array(cols).T[:, :-1]
    return Image.fromarray((a * 255).astype(np.uint8))


def galmuri(s):
    f = ImageFont.truetype(str(ROOT / "assets/source/popups/font/Galmuri9-subset.ttf"), 10)
    im = Image.new("L", (int(f.getlength(s)) + 4, 14), 0)
    d = ImageDraw.Draw(im)
    d.fontmode = "1"
    d.text((0, 0), s, font=f, fill=255)
    return im.crop(im.getbbox())


def zone(s):
    m = pixelzone.mask(s)
    return m.crop(m.getbbox())


def stamp(base, panel, m):
    im = base.copy()
    x0, y0, x1, y1 = panel
    x = x0 + (x1 - x0 + 1 - m.width) // 2
    y = y0 + (y1 - y0 + 1 - m.height) // 2
    a = np.array(m) > 127
    low = a.shape[0] - 1
    for yy, xx in zip(*np.nonzero(a)):
        for dx, dy in ((1, 0), (0, 1), (1, 1)):
            p = (x + xx + dx, y + yy + dy)
            if not (0 <= yy + dy < a.shape[0] and 0 <= xx + dx < a.shape[1] and a[yy + dy, xx + dx]):
                im.putpixel(p, SHADOW)
    for yy, xx in zip(*np.nonzero(a)):
        im.putpixel((x + xx, y + yy), WARM if yy == low else LIT)
    return im


def main():
    fonts = {"galmuri": galmuri(NAME), "zone": zone(NAME), "tall5": tall5(NAME)}
    for k, m in fonts.items():
        print(k, m.size)
    tiles = []
    for t in "ab":
        base = Image.open(OUT / f"marquee-try-{t}.png").convert("RGBA")
        for k, m in fonts.items():
            im = stamp(base, PANEL[t], m)
            im.save(OUT / f"marquee-{t}-{k}.png")
            tiles.append(im.crop((8, 0, 120, 50)))
    Z = 3
    w, h = tiles[0].width * Z, tiles[0].height * Z
    sheet = Image.new("RGBA", (3 * (w + 8), 2 * (h + 8)), (255, 255, 255, 255))
    for i, t in enumerate(tiles):
        sheet.alpha_composite(t.resize((w, h), Image.NEAREST), ((i % 3) * (w + 8), (i // 3) * (h + 8)))
    sheet.save(OUT / "marquee-letters.png")


if __name__ == "__main__":
    main()
