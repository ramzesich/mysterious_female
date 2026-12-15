"""The Four Seasons (deck 5, 168 to 194 m), redecorated from the user's photos (2026-12-15): cherry wood walls, a big window
with sheer curtains and a crystal chandelier at every table, columns and paintings in turn, a white panelled ceiling.

From the generated pieces in `assets/source/seasons/tries/` (its README has the jobs) into `assets/ship/seasons/`:

- `room.png`: the whole back of the room as one picture, 1248 x 128 (the ceiling to the floor), washed 20% (the user: the walls
  only, what stands in front as it was). One window, one column and the wall's panels are the same generated ones along the
  room; the three paintings differ. The panes are empty: the game's live sea and sky show through them.
- `seasons.json`: its size and the panes' boxes, px from its top left corner (`src/world/roompicture.js`).

The chairs (`velvet-chair`, its near arm `velvet-chair-arm` in front of who sits on it) are pieces of the ship's atlas:
`--chairs` writes them from the generated one into `assets/source/ship/`; run `tools/build_ship_art.py` after.

    python tools/build_seasons.py [--chairs]"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "assets" / "source" / "seasons" / "tries"
OUT = ROOT / "assets" / "ship" / "seasons"
W, H = 1248, 128
WASH, TOWARD = 0.20, (172, 136, 116)
TABLES = (144, 355, 566, 778, 989)          # the five tables' middles: a window behind each
COLUMNS = (249, 672, 1076)
PAINTINGS = (("paint-arc", 43, 38), ("paint-circle", 460, 36), ("paint-blocks", 883, 36))      # their middles, their tops
LINE = 26                                   # the panels' brass lines stand this far either side of a window, a column, a painting
GLASS = (140, 202, 240)


def piece(name):
    return Image.open(SRC / f"{name}.png").convert("RGBA")


def wall():
    """The panels of `aft-s3`, each as wide as it must be (its wood mirrored on past its own width), and one ceiling."""
    a, out = np.array(piece("aft-s3")), np.zeros((H, W, 4), np.uint8)
    panels = ((43, 76), (80, 114), (118, 152))
    mids = (*TABLES, 249, 460, 672, 883)
    lines = sorted({x + s * LINE for x in mids for s in (-1, 1)} | {1076 + LINE + 52 * i for i in range(3)} | {TABLES[0] - 78, TABLES[0] - 130})
    lines = [x for x in lines if 0 <= x < W]
    for k, (x0, x1) in enumerate(zip([-1, *lines], [*lines, W])):
        a0, a1 = panels[k % 3]
        m = a1 - a0
        for i in range(x1 - x0 - 1):
            out[:, x0 + 1 + i] = a[:, a0 + (i if i < m else 2 * m - 1 - i if i < 2 * m else i - 2 * m)]
    for x in lines:
        out[:, x] = a[:, 116]
    for x in range(W):
        out[:13, x] = a[:13, 34 + (x - 10) % 44]
    return Image.fromarray(out)


def window():
    """The window of `bay-s3` with its curtains, its rail and its chandelier, cut off its wall; 136 px wide, the table's middle
    at 68. Its wall's cherry shows past the drapes' edges: taken out there by its colour."""
    b = np.array(piece("bay-s3"))
    keep, edge = np.zeros((H, 256), bool), np.zeros((H, 256), bool)
    keep[14:19, 77:211] = keep[19:98, 79:210] = keep[19:108, 79:99] = keep[19:108, 189:210] = True
    edge[19:108, 76:84] = edge[19:108, 205:212] = edge[95:109, 76:212] = True
    c = b[..., :3].astype(int)
    cherry = (c[..., 0] > c[..., 1] * 1.75) & (c[..., 0] - c[..., 2] > 28) & (c[..., 0] < 190)
    b[~(keep & ~(edge & cherry))] = 0
    return Image.fromarray(b).crop((76, 0, 212, H))


def painting(name):
    """Its picture in the first one's frame, which every try redrew a little."""
    frame = piece("bay-s3").crop((21, 40, 66, 74))
    if name != "bay-s3":
        frame.paste(piece(name).crop((11, 17, 50, 46)), (2, 3))
    return frame


def room():
    im, win, column = wall(), window(), piece("aft-s3").crop((8, 14, 32, H))
    for x in TABLES:
        im.alpha_composite(win, (x - 68, 0))
    for x in COLUMNS:
        im.alpha_composite(column, (x - 12, 14))
    for name, x, y in PAINTINGS:
        im.alpha_composite(painting(name), (x - 22, y))
    a = np.array(im)
    glass, panes = np.zeros((H, W), bool), []
    near = np.abs(a[..., :3].astype(int) - np.array(GLASS)).sum(2) < 46
    for x in TABLES:
        box = np.zeros_like(glass)
        box[18:92, x - 50:x + 50] = True
        ys, xs = np.where(near & box)
        glass |= near & box
        panes.append([int(xs.min()), int(ys.min()), int(xs.max() - xs.min() + 1), int(ys.max() - ys.min() + 1)])
    rgb = a[..., :3].astype(float) * (1 - WASH) + np.array(TOWARD) * WASH
    a[..., :3], a[..., 3] = rgb.round().astype(np.uint8), 255
    a[glass] = 0
    return Image.fromarray(a), panes


def chairs():
    im = piece("chair-s11")
    a = np.array(im)
    arm = a.copy()
    arm[:20] = 0
    arm[:23, :17] = 0
    for name, px in (("velvet-chair", a), ("velvet-chair-arm", arm)):
        to = ROOT / "assets" / "source" / "ship" / name
        to.mkdir(parents=True, exist_ok=True)
        Image.fromarray(px).save(to / "frame_0.png")


if __name__ == "__main__":
    if "--chairs" in sys.argv:
        chairs()
    OUT.mkdir(parents=True, exist_ok=True)
    im, panes = room()
    im.save(OUT / "room.png")
    (OUT / "seasons.json").write_text(json.dumps({"width": W, "height": H, "wash": WASH, "panes": panes}, separators=(",", ":")) + "\n", encoding="utf8")
    print(f"room {W} x {H}, panes {panes}")
