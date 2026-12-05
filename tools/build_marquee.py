"""The Stardust Lounge's entrance (deck 6; the user, 2026-12-05: "Let's generate this properly", B of two): PixelLab's
redraw of the game's own picture of the place (assets/source/ship/marquee/, its README has the jobs), the name stamped in
the red panel in Galmuri9 at 10 (the popups' lettering), lit as its bulbs, a dark shadow a px right and down; the wall
round it and through its doorway keyed out (navy: dark with no more red than blue), the floor's rows off. Into
assets/ship/marquee.png, cut to what is drawn, with marquee.json (where its top left stands from the portal's middle on
the floor line). The ship scene's `drawMarquee` lays it.
    python tools/build_marquee.py"""
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "assets/source/ship/marquee"
OUT = ROOT / "assets/ship"
NAME = "STARDUST LOUNGE"
PANEL = (19, 17, 109, 30)          # (the red inside of try B's panel: x0, y0, x1, y1, inclusive)
FLOOR = 130                        # (the floor line's row in the rough: the portal's feet stand on it)
MID = 64                           # (the portal's middle column in the rough: the decor's x)
LEFT = 10                          # (columns left of this are the stair core's pipe, not the portal's)
LIT, WARM, SHADOW = (253, 250, 218, 255), (252, 234, 136, 255), (62, 18, 22, 255)


def lettering(s):
    f = ImageFont.truetype(str(ROOT / "assets/source/popups/font/Galmuri9-subset.ttf"), 10)
    im = Image.new("L", (int(f.getlength(s)) + 4, 14), 0)
    d = ImageDraw.Draw(im)
    d.fontmode = "1"
    d.text((0, 0), s, font=f, fill=255)
    return im.crop(im.getbbox())


def stamp(im, m):
    x0, y0, x1, y1 = PANEL
    x, y = x0 + (x1 - x0 + 1 - m.width) // 2, y0 + (y1 - y0 + 1 - m.height) // 2
    a = np.array(m) > 127
    low = a.shape[0] - 1
    for yy, xx in zip(*np.nonzero(a)):
        for dx, dy in ((1, 0), (0, 1), (1, 1)):
            if not (yy + dy < a.shape[0] and xx + dx < a.shape[1] and a[yy + dy, xx + dx]):
                im.putpixel((x + xx + dx, y + yy + dy), SHADOW)
    for yy, xx in zip(*np.nonzero(a)):
        im.putpixel((x + xx, y + yy), WARM if yy == low else LIT)


def main():
    im = Image.open(SRC / "try-b.png").convert("RGBA")
    stamp(im, lettering(NAME))
    a = np.array(im)
    r, g, b = (a[..., i].astype(int) for i in range(3))
    wall = (np.maximum(np.maximum(r, g), b) < 90) & (b >= r)
    a[wall] = 0
    a[FLOOR:] = 0
    a[:, :LEFT] = 0
    out = Image.fromarray(a)
    box = out.getbbox()
    out = out.crop(box)
    out.save(OUT / "marquee.png")
    (OUT / "marquee.json").write_text(json.dumps({"dx": box[0] - MID, "dy": box[1] - FLOOR}) + "\n", encoding="utf8")
    print("marquee.png", out.size, "from the middle and the floor:", box[0] - MID, box[1] - FLOOR)


if __name__ == "__main__":
    main()
