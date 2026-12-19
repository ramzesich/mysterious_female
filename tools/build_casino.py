"""Deck 7's casino (150 to 172 m) made again after the Norwegian Sun's own Sun Club (the user, 2026-12-19: 7U, "Make it less loaded with detail in the background. Also, check carefully the tiling and how the
items are placed on the walls"): its back as one picture, 1056 x 128, into assets/ship/casino/ with casino.json (src/world/roompicture.js), as Tradewinds' next door (tools/build_tradewinds.py).
The whole wall by rule from one painted bay (assets/source/casino/tries/wall-s3.png; its README has the jobs): one pillar six times, one pane of the ceiling's glass brought to each bay's width, one gilt frame a
bay, the plain wall, the rail and the skirting one colour a row. Where everything stands: `PIL`, `PANES`, `HANGS`, each bay's middle the middle of what stands in it. The signs' words by rule.

    python tools/build_casino.py, then tools/build_ship_map.py"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from build_atrium import washed

ROOT = Path(__file__).resolve().parent.parent
SRC, OUT = ROOT / "assets/source/casino", ROOT / "assets/ship/casino"
sys.path.insert(0, str(SRC))
from walls import PIL, PANES, GAP, TOP_, FOOT_, width, word                          # noqa: E402

W, H, WASH = 1056, 128, 0.20
AT = 262                                                        # the painted bay's first column in the room
# what hangs, its middle and the wall's: a sign's lines, or a picture's box in the painted bay
CARDS, SUN = (39, 32, 87, 62), (179, 32, 229, 62)
HANGS = ((91, ("SUN CLUB", "CASINO")), (207, CARDS), (395, ("ROULETTE",)), (595, ("BLACKJACK",)), (806, SUN))      # (the MONEY JACKPOT sign, the map's, at 149)
MIDDLE = 46                                                     # the line they all hang on, the frames' middle
INK, GLOW = (255, 236, 176), (150, 70, 60)


def rows(a, cols, y0, y1):
    """One colour a row: the middle one of the painted bay's plain columns."""
    return np.median(a[y0:y1][:, cols], axis=1).round()


def pane(a, w):
    """The painted bay's middle pane, its left half twice, brought to a width: its green ends and its leading kept, the amber between drawn out."""
    p = a[:15, 93:134]; end = 10; n = w // 2 + w % 2
    cols = list(range(end)) + [end + round(i * (p.shape[1] - 1 - end) / (n - end - 1)) for i in range(n - end)]
    half = p[:, cols]
    return np.concatenate((half, half[:, ::-1][:, w % 2:]), axis=1)


def plate(im, m, lines):
    d = ImageDraw.Draw(im); w = max(width(t) for t in lines) // 2 + 6; h = 4 + 5 * len(lines); y0, y1 = MIDDLE - h, MIDDLE + h
    d.rectangle((m - w + 1, y1 + 1, m + w, y1 + 1), fill=(112, 26, 36))
    d.rectangle((m - w, y0, m + w, y1), fill=(89, 25, 44), outline=(222, 160, 66)); d.line((m - w, y0, m + w, y0), fill=(246, 204, 98)); d.line((m - w, y1, m + w, y1), fill=(190, 124, 44))
    for k, t in enumerate(lines):
        y = MIDDLE - 5 * len(lines) + 2 + 10 * k
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)): word(d, m + dx, y + dy, t, GLOW)
        word(d, m, y, t, INK)


def room():
    a = np.array(Image.open(SRC / "tries/wall-s3.png").convert("RGB")).astype(float); o = np.zeros((H, W, 3))
    plain = [*range(91, 100), *range(166, 175)]                 # (between the pictures and the plate: wall from the cornice to the skirting)
    o[:] = np.median(a[:, plain], axis=1).round()[:, None]
    o[18:82] = np.median(np.concatenate([o[18:28, 0], o[30:60, 0], o[66:82, 0]]), axis=0)                                # (one red over the rail, a little darker in the cornice's shade)
    for k, s in enumerate((0.80, 0.88, 0.95)): o[18 + k] *= s
    low = np.median(a[90:120][:, plain].reshape(-1, 3), axis=0); o[87:121] = low; o[87] = low * 0.82; o[82:87] = rows(a, range(60, 220), 82, 87)[:, None]; o[121:127] = rows(a, range(60, 220), 121, 127)[:, None]; o[127] = o[126]
    beam = a[:15, 90]; o[:15] = beam[:, None]; o[15:18] = rows(a, range(30, 240), 15, 18)[:, None]
    for (p, q), n in zip(zip(PIL, PIL[1:]), PANES):
        for k in range(n):
            x0, x1 = round(p + k * (q - p) / n), round(p + (k + 1) * (q - p) / n); g = pane(a, x1 - x0 - 1); o[:15, x0 + 1:x1] = g
        for y, c in ((TOP_, 1.0), (FOOT_, 0.86)): o[y, p + GAP:q - GAP + 1] = np.array((214, 152, 60)) * c
        o[TOP_:FOOT_ + 1, p + GAP] = (214, 152, 60); o[TOP_:FOOT_ + 1, q - GAP] = np.array((214, 152, 60)) * 0.92
        o[FOOT_ + 1, p + GAP + 1:q - GAP + 1] *= 0.86
    for x in PIL:                                               # (the painted pillar, its middle the bay's column 10)
        o[18:121, x - 7:x + 8] = a[18:121, 3:18]; o[18:27, x - 9:x + 10] = a[18:27, 1:20]; o[117:121, x - 9:x + 10] = a[117:121, 1:20]
        o[28:82, x + 8] *= 0.86; o[87:117, x + 8] *= 0.86
    im = Image.fromarray(o.clip(0, 255).round().astype(np.uint8)); src = Image.fromarray(a.astype(np.uint8))
    for m, what in HANGS:
        if isinstance(what[0], str): plate(im, m, what)
        else:
            c = src.crop(what)
            if what is CARDS:                                   # (its mount 4 px wider each side: as wide as the sign on the other side of MONEY JACKPOT, the same gap to both)
                w = Image.new("RGB", (c.width + 8, c.height)); w.paste(c.crop((0, 0, 5, 30)), (0, 0)); w.paste(c.crop((c.width - 5, 0, c.width, 30)), (w.width - 5, 0))
                [w.paste(c.crop((5, 0, 6, 30)), (x, 0)) for x in range(5, 9)]; [w.paste(c.crop((c.width - 6, 0, c.width - 5, 30)), (x, 0)) for x in range(w.width - 9, w.width - 5)]; w.paste(c.crop((5, 0, c.width - 5, 30)), (9, 0)); c = w
            im.paste(c, (m - c.width // 2, MIDDLE - c.height // 2))
    return im


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    washed(room().convert("RGBA"), WASH).save(OUT / "room.png")
    json.dump(dict(width=W, height=H, wash=WASH, panes=[]), open(OUT / "casino.json", "w"))
