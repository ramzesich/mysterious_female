"""The couple at the Great Outdoors' last table (deck 11, 241 m; the user, 2026-12-15: "3", the sun hat; 11DH): he sleeps, she sets her sun hat on his head, laughs,
freezes as his head comes up, and takes it back. From the cut clips and their one clock (assets/source/people/hatpair-raw/scene.py) to assets/ship/hatpair/pair.png, two
layers of cells: his body as it breathes, and all over it (his head, the hat, she); washed 20% toward the terrace's wall colour as the table they sit at, the chairs' near
armrests cut out of both, so that the map's own chairs stay in front of them. pair.json: the cell, the breathing's frames, the round as [frame, her chair's px, ms].
Played by src/world/hatpair.js. python tools/build_hat_pair.py"""
import json
import sys
from pathlib import Path
import numpy as np
from PIL import Image
ROOT = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / "assets/source/people/hatpair-raw"))
import scene as S                                                                        # noqa: E402
import cut as C                                                                          # noqa: E402
WALL, WASH = np.array([0xE9, 0xDF, 0xCC]), 0.2     # (as tools/build_ship_art.py's -w20)
X0, Y0, W, H, COLS = 24, 20, 96, 72, 12            # the cell in the clips' 144 x 104: the floor on its bottom row
OUT = ROOT / "assets/ship/hatpair"


def washed(a, dx):
    a = a.copy()
    a[np.array(C.arms(dx))[..., 3] > 0] = 0
    f = a[..., :3].astype(float)
    a[..., :3] = np.round(f * (1 - WASH) + WALL * WASH)
    a[a[..., 3] == 0] = 0
    assert not a[:, :X0, 3].any() and not a[:, X0 + W:, 3].any() and not a[:Y0, :, 3].any() and not a[Y0 + H:, :, 3].any(), "out of the cell"
    return a[Y0:Y0 + H, X0:X0 + W]


cells, index, steps = [], {}, []
for i in range(16):
    cells.append(washed(S.breath(i), 0))
for her, head, dx, ms in S.steps():
    k = (her, head, dx)
    if k not in index:
        im = Image.fromarray(S.top(head))
        im.alpha_composite(Image.fromarray(S.hers(her)))
        index[k] = len(cells)
        cells.append(washed(np.array(im), dx))
    steps.append([index[k], int(dx), ms])
sheet = Image.new("RGBA", (COLS * W, -(-len(cells) // COLS) * H))
for i, c in enumerate(cells):
    sheet.paste(Image.fromarray(c), (i % COLS * W, i // COLS * H))
OUT.mkdir(parents=True, exist_ok=True)
sheet.save(OUT / "pair.png")
json.dump({"w": W, "h": H, "dx": X0 - C.TABLE, "breath": 16, "breathMs": S.BREATH, "steps": steps}, open(OUT / "pair.json", "w"), separators=(",", ":"))
print(len(cells), "cells", sheet.size, len(steps), "steps", sum(s[2] for s in steps) / 1000, "s")
