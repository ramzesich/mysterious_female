"""Bliss Ultra Lounge (deck 6, 110 to 124 m), redecorated from the user's photos (2026-12-15, "the evening of your video").

From the generated pieces in `assets/source/bliss/tries/` (its README has the jobs) into `assets/ship/bliss/`:

- `room.png`: the whole back of the room as one picture, 672 x 128 (the glass doors across the deck at its ends, the ceiling
  to the floor): the plum wall (one bay repeated, every other one mirrored, no lamp where the stage's ceiling cuts it), two
  bronze columns, two paintings, the stage, the bar's hatch, the BLISS sign (drawn by rule after the real one), the sofa, the
  tub chairs and their table; washed 20% toward the wall (the user, of 8, 12, 20 and 35%).
- `ball.png`: the disco ball on its cord, washed the same (over the stage's light, so a picture of its own).
- `lens.png`: the eight lamps' lenses, white, for the game to colour (`src/world/bliss.js`).
- `bliss.json`: where everything is, px from the room's left edge and its ceiling: the lamps, the curtain's small lights
  (placed here by rule on the velvet only), the ball, the stage.

And the two people pictures' folders, `assets/source/people/twist/` (the old couple) and `bliss_lady/` (the lady with the
martini), from their `-raw` folders: run `tools/build_people.py` after.

    python tools/build_bliss.py"""
import json
import random
import shutil
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "assets" / "source" / "bliss" / "tries"
PEOPLE = ROOT / "assets" / "source" / "people"
OUT = ROOT / "assets" / "ship" / "bliss"
W, H = 672, 128
WALL, WASH = (54, 38, 60), 0.2
BAY = 48
COLUMNS = (166, 360)            # their middles
PAINTINGS = (("paint1b", 122), ("paint2b", 221))
SOFA, TABLE, TUBS = 122, 221, (195, 247)
SIGN = (56, 14)                 # its middle, its top
STAGE = 407                     # the stage's picture's left edge (192 px; its front from 13 to 178)
BAR = 589
BALL = (451, 20)                # the ball's middle, its picture's top (its cord from the lamps' bar, row 5, down to it)


def piece(name):
    return Image.open(SRC / f"{name}.png").convert("RGBA")


def washed(img, k=WASH):
    a = np.array(img.convert("RGBA")).astype(float)
    a[..., :3] = a[..., :3] * (1 - k) + np.array(WALL) * k
    return Image.fromarray(a.round().astype("uint8"))


def sign():
    """The lit sign over the way in, after the real one: light tubes on black, its small i."""
    w, h = 58, 18
    im = Image.new("RGBA", (w, h), (12, 11, 16, 255))
    ImageDraw.Draw(im).rectangle((0, 0, w - 1, h - 1), outline=(58, 54, 66, 255))
    glyphs = {"B": ["######.", "#.....#", "#.....#", "######.", "#.....#", "#.....#", "#.....#", "######."],
              "L": ["#......"] * 7 + ["#######"], "I": ["#", "."] + ["#"] * 6,
              "S": [".######", "#......", "#......", ".#####.", "......#", "......#", "......#", "######."]}
    x, pts = 0, []
    for c in "BLISS":
        pts += [(x + i, 5 + j) for j, row in enumerate(glyphs[c]) for i, v in enumerate(row) if v == "#"]
        x += len(glyphs[c][0]) + 3
    off = (w - (x - 3)) // 2
    tube = {(a + off, b) for a, b in pts}
    px = im.load()
    for a, b in tube:
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                if (a + i, b + j) not in tube and 0 < a + i < w - 1 and 0 < b + j < h - 1:
                    px[a + i, b + j] = (34, 58, 104, 255)
    for p in tube:
        px[p] = (196, 224, 255, 255)
    return im


def framed(img):
    """A painting's white rim to a silver frame, lit from above."""
    p, (w, h) = img.load(), img.size
    for y in range(h):
        for x in range(w):
            edge = min(x, y, w - 1 - x, h - 1 - y)
            if edge < 2 and min(p[x, y][:3]) > 215:
                lit = y < h - 2 and x < w - 2
                p[x, y] = ((190, 184, 196, 255) if lit else (138, 130, 148, 255)) if edge == 0 else (164, 156, 172, 255)
    return img


def trimmed(img):
    return img.crop(img.getbbox())


def room():
    im = Image.new("RGBA", (W, H))
    src = piece("room-s11")
    bay = Image.new("RGBA", (BAY, H))
    bay.paste(src.crop((193, 0, 240, H)), (0, 0)), bay.paste(src.crop((239, 0, 240, H)), (47, 0))
    b = bay.load()
    for y in range(120, H):                     # (the lamps' reflections in the skirting out: its rows from a plain column)
        for x in range(BAY):
            b[x, y] = b[6, y]
    for k in range(W // BAY):
        im.paste(bay if k % 2 == 0 else bay.transpose(Image.FLIP_LEFT_RIGHT), (k * BAY, 0))
    plain = bay.crop((3, 0, 11, 118))           # (no lamp where the stage's ceiling would cut it in half)
    for q in range(6):
        im.paste(plain if q % 2 == 0 else plain.transpose(Image.FLIP_LEFT_RIGHT), (384 + q * 8, 0))
    column = src.crop((15, 8, 34, H))
    c = column.load()
    for y in range(113, column.height):
        for x in range(column.width):
            if sum(c[x, y][:3]) > 130:
                c[x, y] = (20, 18, 24, 255)
    for x in COLUMNS:
        im.paste(column, (x - 9, 8))
    for name, x in PAINTINGS:
        im.paste(framed(piece(name)), (x - 26, 28))
    stage = piece("stage-s3")
    im.paste(stage.crop((2, 0, 190, 22)), (STAGE + 2, 0)), im.paste(stage.crop((13, 22, 179, H)), (STAGE + 13, 22))
    im.paste(piece("bar-s11").crop((8, 32, 88, H)), (BAR, 32))
    s = sign()
    im.paste(s, (SIGN[0] - 29, SIGN[1]), s)
    seats = piece("seats-s11")
    sofa, table, tub = trimmed(seats.crop((2, 5, 71, 39))), trimmed(seats.crop((101, 6, 128, 40))), trimmed(piece("tub-front"))
    im.paste(sofa, (SOFA - sofa.width // 2, H - sofa.height), sofa)
    for x in TUBS:
        im.paste(tub, (x - 16, H - tub.height), tub)
    im.paste(table, (TABLE - table.width // 2, H - table.height), table)
    return im


def lamps(im):
    """The lenses: each lamp's bright pixels, as white; and where each is."""
    a = np.array(im).astype(int)[..., :3].sum(2)
    xs = [x for x in range(STAGE + 2, STAGE + 190) if (a[14:21, x] > 420).any()]
    groups = []
    for x in xs:
        if groups and x - groups[-1][-1] <= 2:
            groups[-1].append(x)
        else:
            groups.append([x])
    sheet, at = Image.new("RGBA", (12 * len(groups), 8)), []
    for i, g in enumerate(groups):
        x0 = (g[0] + g[-1]) // 2 - 5
        for x in g:
            for y in range(14, 21):
                if a[y, x] > 420:
                    v = int(a[y, x] / 3)
                    sheet.putpixel((i * 12 + x - x0, y - 14), (v, v, v, 255))
        at.append([x0, 14, (g[0] + g[-1]) // 2])
    return sheet, at


def stars(im):
    """The curtain's small lights, on the velvet only: [x, y, its place in the round, whether it glows]."""
    random.seed(5)
    a, out = np.array(im).astype(int)[..., :3].sum(2), []
    for y0 in range(32, H - 12, 7):
        for x0 in range(442, 568, 9):
            x, y = x0 + random.randint(-3, 3) + (y0 % 2) * 4, y0 + random.randint(-2, 2)
            f, b = random.random() * 6.28, random.random()
            if a[y, x] < 110 and a[y, x - 2] < 150 and a[y, x + 2] < 150:
                out.append([x, y, round(f, 2), 2 if b > 0.7 else 1 if b > 0.45 else 0])
    return out


def ball():
    """The game's own disco ball (the ship's atlas) on a cord from the lamps' bar, the lamp's end of its chain kept."""
    art = json.loads((ROOT / "assets" / "ship" / "ship.json").read_text(encoding="utf8"))["frames"]["disco-ball"]["frame"]
    b = Image.open(ROOT / "assets" / "ship" / "ship.png").convert("RGBA").crop((art["x"], art["y"], art["x"] + art["w"], art["y"] + art["h"]))
    up = BALL[1] - 5
    im = Image.new("RGBA", (b.width, b.height + up))
    top = next(x for x in range(b.width) if b.getpixel((x, 0))[3])
    ImageDraw.Draw(im).line((top, 0, top, up), fill=(78, 74, 90, 255))
    im.paste(b, (0, up), b)
    return im


# The lady's dress ended on the cushion she sits on (the user, 2026-12-15: "why is there a green spot on the sofa under the
# sitting lady?"): it hung 5 rows over the cushion's front. Its rows under HEM off, its lower corner rounded, a dark hem.
HEM = 55


def hemmed(im):
    im = im.copy()
    p = im.load()

    def dress(c):
        return c[3] and c[1] > c[0] + 10

    def dark(c):
        return c[3] and sum(c[:3]) < 90
    for y in range(HEM + 1, 63):
        for x in range(42, 56):
            if dress(p[x, y]) or (dark(p[x, y]) and x <= 51):
                p[x, y] = (0, 0, 0, 0)
    for x in range(42, 56):
        if dress(p[x, HEM]):
            p[x, HEM] = (16, 62, 46, 255)
    for x, y in ((45, HEM), (45, HEM - 1), (46, HEM), (44, HEM), (44, HEM - 1)):
        if dress(p[x, y]) or dark(p[x, y]):
            p[x, y] = (0, 0, 0, 0)
    return im


def unspecked(im):
    a = np.array(im)
    lab, n = ndimage.label(a[..., 3] > 0, np.ones((3, 3)))
    for j, size in enumerate(ndimage.sum(a[..., 3] > 0, lab, range(1, n + 1)), 1):
        if size < 4:
            a[lab == j] = 0
    return Image.fromarray(a)


def folder(who, stand, clips):
    out = PEOPLE / who
    if out.exists():
        shutil.rmtree(out)
    out.mkdir()
    stand.save(out / "stand.png")
    for clip, frames in clips.items():
        (out / clip).mkdir()
        for i, f in enumerate(frames):
            f.save(out / clip / f"{i}.png")


def people():
    def load(raw, n, i):
        return unspecked(Image.open(PEOPLE / raw / n / f"{i}.png").convert("RGBA"))
    folder("twist", load("twist-raw", "up5", 0),
           {"twist": [load("twist-raw", "up5", i) for i in range(6)], "down": [load("twist-raw", "dn31", i) for i in range(1, 8)],
            "low": [load("twist-raw", "lo5", i) for i in range(12)]})
    lady = lambda n, i: hemmed(load("bliss_lady-raw", n, i))
    folder("bliss_lady", hemmed(Image.open(PEOPLE / "bliss_lady-raw" / "lady.png").convert("RGBA")),
           {"sip": [lady("sip5", i) for i in range(1, 16)], "nod": [lady("nod", i) for i in range(1, 8)]})


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    im = room()
    lens, at = lamps(im)
    b = ball()
    washed(im).convert("RGB").save(OUT / "room.png")
    washed(b).save(OUT / "ball.png")
    lens.save(OUT / "lens.png")
    info = {"width": W, "height": H, "wall": list(WALL), "wash": WASH, "lamps": at, "lens": [12, 8], "beams": 21,
            "stage": [STAGE + 13, STAGE + 179], "ball": [BALL[0], 5, BALL[0], BALL[1] + 19], "stars": stars(im)}
    (OUT / "bliss.json").write_text(json.dumps(info, separators=(",", ":")) + "\n", encoding="utf8")
    people()
    print(f"room {im.size}, {len(at)} lamps, {len(info['stars'])} lights, the ball {b.size}")
