"""The Spinnaker Lounge (deck 12, 44 to 57.5 m), redecorated from the user's photos (2026-12-15, direction B: a window
lounge, a bandstand under coloured glass, a bar in cherry wood).

From the generated pieces in `assets/source/spinnaker/tries/` (its README has the jobs) into `assets/ship/spinnaker/`:

- `room.png`: the whole back of the room as one picture, 648 x 128 (the ceiling to the floor), washed 12% (the user, of their
  own colours, 12 and 20%): the cherry wall with its poster and the lounge's plate (drawn by rule in the signs' letters,
  src/signs.js), the leaning windows, the bandstand, the bar's wall, the fans, the seats and tables (the cream armchair and the navy sofa under
  the two guests, who are people of their own: `assets/source/people/spin_lady-raw/clean.py`). The panes are
  empty: the game's live sea and sky show through them.
- `counter.png`: the bar's counter with its stools, in front of the barman.
- `lens.png`: the seven lamps' lenses, white, for the game to colour (`src/world/spinnaker.js`).
- `spinnaker.json`: where everything is, px from the room's left edge and its ceiling: the lamps, the stage, the panes' box.

    python tools/build_spinnaker.py"""
import json
import re
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "assets" / "source" / "spinnaker" / "tries"
OUT = ROOT / "assets" / "ship" / "spinnaker"
W, H = 648, 128
WALL, WASH = (232, 224, 204), 0.12
LOUNGE, BAND, BAR = 12, 268, 524            # the three parts' left edges
PANES = (82, 18, 524, 86)                   # the box the windows' glass is in
FRAME = (20, 11, 236, 26)                   # the coloured glass in its wood ring, in the bandstand's picture
FANS = (116, 222)
SEATS = (("cream", 26), ("round", 62), ("cognac", 98), ("navy", 142), ("cross", 208))     # their left edges
COUNTER = 527


def piece(name):
    return Image.open(SRC / f"{name}.png").convert("RGBA")


def lounge_part():
    """The poster 8 plain rows shorter, so that it ends over the lady's hair; the panel's wood carried on under it."""
    im = piece("lounge-s11")
    box, out = (17, 42, 52, 85), [y for y in range(42, 85) if y not in (64, 65, 66, 67, 68, 76, 79, 80)]
    rows = {y: im.crop((box[0], y, box[2], y + 1)) for y in range(38, 85)}
    for i, y in enumerate(range(42, 85)):
        im.paste(rows[out[i]] if i < len(out) else rows[38 + i % 3], (box[0], y))
    return im


def bandstand():
    """Its first lamp's lens ran into the window frame behind it, with no rim on that side (the user, 2026-12-15): the lens and
    the rim of the fifth, which hangs clear, in their place."""
    im = piece("band-s3")
    for y in range(37, 44):
        for x in range(3 if y < 42 else 4, 12 if y < 43 else 11):
            im.putpixel((34 + x, y), im.getpixel((150 + x, y)))
    return im


def washed(img, k=WASH):
    a = np.array(img.convert("RGBA")).astype(float)
    a[..., :3] = a[..., :3] * (1 - k) + np.array(WALL) * k
    return Image.fromarray(a.round().astype("uint8"))


def on_floor(im, p, x, under=1):
    """`under`: px below the room's foot, as everything on the floor line stands."""
    im.alpha_composite(p.crop((0, 0, p.width, p.height - under)), (x, H + under - p.height))


def plate():
    """The lounge's name on a small brass plate."""
    glyphs = dict(re.findall(r"\b([A-Z]): '([.#|]+)'", (ROOT / "src" / "signs.js").read_text(encoding="utf8")))
    wide = lambda line: sum(len(glyphs[c].split("|")[0]) + 1 for c in line) - 1
    lines = ("SPINNAKER", "LOUNGE")
    w = wide(lines[0]) + 8
    im = Image.new("RGBA", (w, 18), (222, 174, 84, 255))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, w - 1, 17), outline=(126, 80, 40)), d.line((1, 1, w - 2, 1), fill=(250, 216, 140))
    for j, line in enumerate(lines):
        x = (w - wide(line)) // 2
        for c in line:
            rows = glyphs[c].split("|")
            for y, row in enumerate(rows):
                for i, v in enumerate(row):
                    if v == "#":
                        im.putpixel((x + i, 3 + j * 7 + y), (62, 34, 28, 255))
            x += len(rows[0]) + 1
    return im


def fan():
    art = json.loads((ROOT / "assets" / "ship" / "ship.json").read_text(encoding="utf8"))["frames"]["ceiling-fan"]["frame"]
    return Image.open(ROOT / "assets" / "ship" / "ship.png").convert("RGBA").crop((art["x"], art["y"], art["x"] + art["w"], art["y"] + art["h"]))


def room():
    im = Image.new("RGBA", (W, H), (*WALL, 255))
    lounge, band, other = lounge_part(), bandstand(), piece("band-s11")
    im.paste(lounge, (LOUNGE, 0)), im.paste(piece("bar-s11"), (BAR, 0)), im.paste(band, (BAND, 0))
    # One ceiling along the room: a run of 128 px of the lounge's (two lamps, a beam).
    run = lounge.crop((58, 0, 186, 14))
    for x in range(LOUNGE + 58 - 128, W, 128):
        im.paste(run, (x, 0))
    # Over the coloured glass no lamps (its ring would cut them): plain slats, the beams across them kept.
    whole, plain = im.copy(), im.crop((66, 0, 86, 13))
    for x in range(270, 524, 20):
        im.paste(plain.crop((0, 0, min(20, 524 - x), 13)), (x, 0))
    for x in range(268, 524):
        r, _, b, _ = whole.getpixel((x, 3))
        if r - b > 80:
            im.paste(whole.crop((x, 0, x + 1, 13)), (x, 0))
    im.paste(other.crop(FRAME), (BAND + FRAME[0], FRAME[1]))
    im.paste(plate(), (47 - plate().width // 2, 21))
    # The glass: the panes' one flat blue, taken out.
    a = np.array(im)
    c = a[..., :3].astype(int)
    glass = (c[..., 2] > 215) & (c[..., 0] < 175) & (c[..., 1] > 170) & (c[..., 2] - c[..., 0] > 55)
    box = np.zeros_like(glass)
    box[PANES[1]:PANES[3], PANES[0]:PANES[2]] = True
    f = fan()
    im = Image.fromarray(a)
    for x in FANS:
        im.alpha_composite(f, (x - f.width // 2, 17))
        shade = np.zeros_like(glass)
        shade[17:17 + f.height, x - f.width // 2:x - f.width // 2 + f.width] = np.array(f)[..., 3] > 0
        glass &= ~shade
    for name, x in SEATS:
        on_floor(im, piece(f"seat-{name}"), x)
    a = np.array(washed(im))
    a[glass & box] = 0
    return Image.fromarray(a)


def lamps():
    """The lenses: each lamp's bright pixels, as white; and where each is."""
    a = np.array(bandstand())[..., :3].astype(int).sum(2)
    sheet, at = Image.new("RGBA", (12 * 7, 8)), []
    for i in range(7):
        x0 = 41 + 29 * i - 4
        lit, n = ndimage.label(a[38:44, x0:x0 + 9] > 690)
        big = lit == 1 + int(np.argmax(ndimage.sum(lit > 0, lit, range(1, n + 1))))
        ys, xs = np.where(big)
        for y, x in zip(ys, xs):
            sheet.putpixel((i * 12 + int(x), int(y)), (255, 255, 255, 255))
        at.append([BAND + x0, 38, BAND + x0 + int(round(xs.mean()))])
    return sheet, at


def counter():
    """Its wood base put back down to the floor (the generator left it short)."""
    im = piece("counter-s11")
    a = np.array(im)[..., 3]
    foot = max(y for y in range(40) if (a[y, 8:88] > 0).mean() > 0.9)
    for y in range(foot + 1, 40):
        for x in range(5, 91):
            if not a[y, x]:
                im.putpixel((x, y), (104, 50, 30, 255) if y < 39 else (84, 40, 26, 255))
    return washed(im)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    lens, at = lamps()
    room().save(OUT / "room.png")
    counter().save(OUT / "counter.png")
    lens.save(OUT / "lens.png")
    info = {"width": W, "height": H, "wall": list(WALL), "wash": WASH, "lamps": at, "lens": [12, 8], "beams": 44,
            "stage": [BAND + 12, BAND + 244], "panes": list(PANES), "counter": [COUNTER, H - 40]}
    (OUT / "spinnaker.json").write_text(json.dumps(info, separators=(",", ":")) + "\n", encoding="utf8")
    print(f"room {W} x {H}, {len(at)} lamps")
