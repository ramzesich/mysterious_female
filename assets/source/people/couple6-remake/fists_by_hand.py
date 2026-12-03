"""The new pair's fruit in the hand, set by hand on the gridded source frames (grid-<who>.png: the trace of fists.py fell
on the woman's arm in her pose and on both foreheads at the mouth, as it had on some approved eaters): the fruit's
middle in each `bite` frame's canvas px, turned into `FISTS` (px ahead of the figure's middle, over its feet; the frame
set as tools/build_people.py sets it) and checked on the built sheet with fists.py's pictures.

    python fists_by_hand.py        (from this folder, after tools/build_people.py)
"""
import json
from pathlib import Path
from PIL import Image
import fists as F

HERE = Path(__file__).resolve().parent
# (Then the user, 2026-12-03: "On both of them, all frames: move the tangerine 1 px out (right) and 1 px up".)
MID = {"atriumwoman": [(41, 24), (42, 20), (41, 18), (38, 16), (38, 16), (38, 16), (40, 17), (42, 19)],
       "railman": [(41, 31), (43, 26), (43, 17), (39, 14), (39, 14), (40, 15), (44, 23), (42, 28)]}
res, rows = {}, []
for who, mids in MID.items():
    out = []
    for i, (cx, cy) in enumerate(mids):
        f = Image.open(F.PEOPLE / who / "bite" / f"{i}.png").convert("RGBA")
        out.append([cx - f.width // 2, F.low(f) + 1 - cy])
    res[who] = out
    print(f"    {who}: {json.dumps(out).replace(' ', '').replace('],[', '], [')},")
    cells = []
    for i, n in enumerate(F.meta["people"][who]["anims"]["bite"]):
        C, COLS = F.C, F.COLS
        cell = F.sheet.crop(((n % COLS) * C, (n // COLS) * C, (n % COLS) * C + C, (n // COLS) * C + C))
        fx, fy = out[i]
        cell.alpha_composite(F.BITES[0 if i < 3 else 1 if i < 5 else 2], (C // 2 + fx - 5, C - fy - 5))
        cells.append(cell.crop((16, 0, 64, 52)))
    rows.append(cells)
json.dump(res, open(HERE / "fists-game.json", "w"))
w, h = rows[0][0].size
chk = Image.new("RGBA", (8 * (w + 2), 2 * (h + 2)), (146, 182, 214, 255))
for r, cells in enumerate(rows):
    for i, c in enumerate(cells):
        chk.alpha_composite(c, (i * (w + 2), r * (h + 2)))
chk.resize((chk.width * 6, chk.height * 6), Image.NEAREST).save(HERE / "fists-check.png")
