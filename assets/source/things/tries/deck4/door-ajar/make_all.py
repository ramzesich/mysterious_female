"""The three sticker cabin doors a little open, for every door that opens a crack on the corridors (the user,
2026-11-30: of 49's and 45's doors, "great, let's apply the same door visual logic to the doors that open when the trays
and the newspapers are being handed out"). The rule of make.py, the one the user approved on the minibar's door, for
each of the corridor's sticker doors (`door-cabin-stickers-1`, `-2`, `-3`: 36, 33 and 28 px wide, each its own opening):
every pixel of its opening takes the game's plain ajar door's (`door-cabin-ajar`) at the same place, scaled from the
plain one's opening (x 4 to 29, rows 4 to 72, outline and all) to its own; where that is the leaf's face, its own leaf is
drawn in, warped into the leaf's shape column by column. Its frame round the opening is its own. In full colour, into
`assets/source/ship/door-cabin-stickers-<n>-ajar/frame_0.png`, a piece of the ship's atlas, which washes its `-bg` twin as
it washes every piece (`tools/build_ship_art.py`)."""
import json
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[6]
m = json.load(open(ROOT / "assets/ship/ship.json"))["frames"]
sh = Image.open(ROOT / "assets/ship/ship.png").convert("RGBA")


def get(n):
    f = m[n]["frame"]
    return sh.crop((f["x"], f["y"], f["x"] + f["w"], f["y"] + f["h"]))


ajar = get("door-cabin-ajar")
ap = ajar.load()
FACE = {(0xCD, 0x68, 0x3D), (0x9E, 0x45, 0x39)}          # the leaf's face and its inset lines
cols = {}
for xp in range(9, 28):
    rows = [y for y in range(5, 73) if ap[xp, y][:3] in FACE]
    cols[xp] = (min(rows), max(rows))
P0 = (4, 29, 4, 72)                                     # the plain door's opening: x from, to, rows from, to
# Each sticker door's opening, measured from its picture (its outline's columns and rows).
OPENINGS = {1: (3, 32, 3, 73), 2: (4, 28, 4, 72), 3: (4, 23, 4, 72)}
for n, (xl, xr, yt, yb) in OPENINGS.items():
    stk = get(f"door-cabin-stickers-{n}")
    sp = stk.load()
    out = stk.copy()
    op = out.load()
    for y in range(yt, yb + 1):
        for x in range(xl, xr + 1):
            xf = P0[0] + (x - xl) * (P0[1] - P0[0]) / (xr - xl)
            yf = P0[2] + (y - yt) * (P0[3] - P0[2]) / (yb - yt)
            xp, yp = round(xf), round(yf)
            if xp in cols and cols[xp][0] <= yp <= cols[xp][1]:
                t, b = cols[xp]
                u = min(1, max(0, (xf - 9) / 18))
                v = min(1, max(0, (yf - t) / max(1, b - t)))
                op[x, y] = sp[round(xl + 1 + u * (xr - xl - 2)), round(yt + 1 + v * (yb - yt - 2))]
            else:
                op[x, y] = ap[xp, yp]
    d = ROOT / f"assets/source/ship/door-cabin-stickers-{n}-ajar"
    d.mkdir(exist_ok=True)
    out.save(d / "frame_0.png")
    print(d / "frame_0.png", out.size)
