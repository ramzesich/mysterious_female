"""The Seven Seas (deck 5, 202 to 250.7 m), redecorated from the user's photo of its stair hall (2026-12-15): taupe cloth walls
in white mouldings, white columns on mahogany, honey travertine below, a big window under gold swags at every table, and in the
middle the lit glass of the waves under a peach sky.

From the generated pieces in `assets/source/sevenseas/tries/` (its README has the jobs) into `assets/ship/sevenseas/`:

- `room.png`: the whole back of the room as one picture, 2336 x 128 (the ceiling to the floor), washed `WASH`. One window, one
  column, one stretch of cloth, stone and ceiling are the same generated ones along the room. The panes are empty: the game's
  live sea and sky show through them.
- `sevenseas.json`: its size and the panes' boxes, px from its top left corner (`src/world/roompicture.js`).

    python tools/build_sevenseas.py"""
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "assets" / "source" / "sevenseas" / "tries"
OUT = ROOT / "assets" / "ship" / "sevenseas"
W, H = 2336, 128
WASH, TOWARD = 0.12, (196, 178, 156)
TABLES = (318, 528, 740, 950, 1739, 1949)   # the six tables' middles: a window behind each
GLASS_AT = 1352                             # the waves' middle
COLUMNS = (212, 423, 634, 845, 1056, 1240, 1464, 1634, 1844, 2060)
PANELS = ((14, 200), (1070, 1226), (1478, 1620), (2076, 2254))     # the mouldings where no window is
MENU = 153                                  # the lit case of menus, by the host
PANE = (140, 196, 234)
WHITE, SHADE, DARK = (242, 238, 228), (214, 206, 192), (150, 136, 120)


def piece(name):
    return Image.open(SRC / f"{name}.png").convert("RGBA")


def wall():
    """The bay's own cloth, stone and ceiling, run along the room: two plain stretches of cloth, each there and back; the
    stone by four blocks, the ceiling by one lamp."""
    b, out = np.array(piece("bay-s3")), np.zeros((H, W, 4), np.uint8)
    cloth = [x for a, z in ((38, 62), (193, 217)) for x in (*range(a, z), *range(z - 1, a - 1, -1))]
    for x in range(W):
        out[13:92, x] = b[13:92, cloth[x % len(cloth)]]
        out[91:, x] = b[91:, 36 + x % 144]
        out[:13, x] = b[:13, 30 + x % 44]
    return Image.fromarray(out)


def column():
    """The bay's column, cut by its outline; its middle at 14, its top 11 px under the ceiling's."""
    a = np.array(piece("bay-s3").crop((8, 11, 36, H)))
    for j in range(a.shape[0]):
        y = j + 11
        x0, x1 = (2, 26) if y < 19 else (3, 25) if y < 20 else (5, 23) if y < 107 else (4, 24) if y < 111 else (2, 26)
        a[j, :x0] = a[j, x1:] = 0
    return Image.fromarray(a)


def window():
    """The bay's window with its swags, cut off its wall: 124 px wide, its middle at 62."""
    b = np.array(piece("bay-s3"))
    c = b[..., :3].astype(int)
    gold = (c[..., 0] - c[..., 2] > 70) | (c.sum(2) < 250)
    white = c.sum(2) > 610
    keep, edge = np.zeros((H, 256), bool), np.zeros((H, 256), bool)
    keep[17:20, 68:188] = keep[20:84, 79:178] = True
    edge[20:62, 70:79] = edge[20:62, 178:187] = edge[28:91, 72:79] = edge[28:91, 178:186] = edge[84:91, 72:186] = True
    b[~(keep | edge & (gold | white))] = 0
    return Image.fromarray(b).crop((66, 0, 190, H))


def moulding(im, a, b, y0=18, y1=86):
    inner = Image.new("RGBA", im.size)
    ImageDraw.Draw(inner).rectangle((a + 3, y0 + 3, b - 3, y1 - 3), fill=(236, 220, 200, 46))
    im.alpha_composite(inner)
    d = ImageDraw.Draw(im)
    for i, c in enumerate((WHITE, SHADE, DARK)):
        d.rectangle((a + i, y0 + i, b - i, y1 - i), outline=c)
    d.line((a, y1 + 1, b, y1 + 1), fill=DARK)


def room(wash=WASH):
    im, win, col = wall(), window(), column()
    for a, b in PANELS:
        moulding(im, a, b)
    im.alpha_composite(piece("glass-s11").crop((32, 13, 224, 110)), (GLASS_AT - 96, 13))
    for x in TABLES:
        im.alpha_composite(win, (x - 62, 0))
    for x in COLUMNS:
        im.alpha_composite(col, (x - 14, 11))
    im.alpha_composite(piece("panel-s3").crop((135, 42, 172, 70)), (MENU - 18, 42))
    a = np.array(im)
    glass, panes = np.zeros((H, W), bool), []
    near = np.abs(a[..., :3].astype(int) - np.array(PANE)).sum(2) < 52
    for x in TABLES:
        box = np.zeros_like(glass)
        box[33:83, x - 49:x + 50] = True
        ys, xs = np.where(near & box)
        glass |= near & box
        panes.append([int(xs.min()), int(ys.min()), int(xs.max() - xs.min() + 1), int(ys.max() - ys.min() + 1)])
    a[..., :3] = (a[..., :3].astype(float) * (1 - wash) + np.array(TOWARD) * wash).round().astype(np.uint8)
    a[..., 3] = 255
    a[glass] = 0
    return Image.fromarray(a), panes


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    im, panes = room()
    im.save(OUT / "room.png")
    (OUT / "sevenseas.json").write_text(json.dumps({"width": W, "height": H, "wash": WASH, "panes": panes}, separators=(",", ":")) + "\n", encoding="utf8")
    print(f"room {W} x {H}, panes {panes}")
