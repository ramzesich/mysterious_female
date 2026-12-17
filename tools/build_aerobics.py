"""The aerobics studio (deck 11, 65 to 74 m), redecorated (the user, 2026-12-17, 11EJ): four windows on the sea over honey-coloured
panelling, gymnastics wall bars between them, and the step class's man pulling an elastic band tied to them (11EF).

From the generated pieces in `assets/source/aerobics/tries/` (its README has the jobs) into `assets/ship/aerobics/`:

- `room.png`: the whole back of the room, 432 x 128 (ceiling to floor), its panes empty: the live sea and sky show through them.
- `aerobics.json`: its size and the panes' boxes, px from its top left corner (`src/world/roompicture.js`).

    python tools/build_aerobics.py"""
import json
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "assets" / "source" / "aerobics" / "tries"
OUT = ROOT / "assets" / "ship" / "aerobics"
W, H = 432, 128
WASH, TOWARD = 0.12, (233, 223, 204)
LEFT = 57                                   # the generated wall's left edge in the room
WINDOWS = (60, 116, 204, 260)               # the four windows' left edges in the room: one picture of one
WIN = (59, 14, 111, 82)                     # that one, in the generated wall: its frame and the shade round it
BARS = (172, 199)                           # the wall bars' posts' outer edges in the room


def room():
    a = np.array(Image.open(SRC / "bay-s11.png").convert("RGB"))
    # the plain wall and the panelling, carried along the room: two clean columns of plaster, the panelling's planks from window to window
    out = np.zeros((H, W, 3), np.uint8)
    planks = a[:, 0:112]
    for x in range(W):
        k = (x - LEFT) % 224
        out[:, x] = planks[:, k if k < 112 else 223 - k]
    plaster = a[:82, 113]                   # between the second window and the bars
    even = np.median(plaster[12:78], axis=0)      # (the generator's bands across it evened)
    for y in range(82):
        out[y, :] = even if 10 <= y < 80 else plaster[y]
    win = a[WIN[1]:WIN[3], WIN[0]:WIN[2]]
    for x in WINDOWS:
        out[WIN[1]:WIN[3], x:x + WIN[2] - WIN[0]] = win
    return a, out


def bars(a, out):
    """The bars by the generated posts and one generated rung, laid every 9 px (the generator spaced and bent them unevenly)."""
    x0, x1 = BARS
    post = a[21:128, 114:118]
    h = post.shape[0]
    for x in (x0, x1 - 4):
        out[H - h:H, x:x + 4] = post
    out[H - h - 1, x0:x0 + 4] = out[H - h - 1, x1 - 4:x1] = (112, 72, 44)
    rung = ((224, 172, 112), (190, 130, 78), (128, 84, 52))
    for y in range(H - h + 5, H - 5, 9):
        for k, c in enumerate(rung):
            out[y + k, x0 + 4:x1 - 4] = c
        out[y + 3, x0 + 4:x1 - 4] = out[y + 3, x0 + 4:x1 - 4] * 0.86


def panes(out):
    """The panes by their colour, squared to their own boxes."""
    near = (np.abs(out.astype(int) - np.array((142, 198, 236))).sum(2) < 40)
    boxes = []
    for x in WINDOWS:
        cols = [c for c in range(x, x + 52) if near[24:70, c].mean() > .8]
        runs, start = [], cols[0]
        for p, q in zip(cols, cols[1:] + [None]):
            if q != p + 1:
                runs.append((start, p)); start = q
        rows = [y for y in range(14, 82) if near[y, runs[0][0] + 4]]
        boxes += [[int(a), int(min(rows)), int(b - a + 1), int(max(rows) - min(rows) + 1)] for a, b in runs]
    return boxes


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    src, pic = room()
    bars(src, pic)
    boxes = panes(pic)
    rgb = pic.astype(float) * (1 - WASH) + np.array(TOWARD) * WASH
    im = np.dstack([rgb.round().astype(np.uint8), np.full((H, W), 255, np.uint8)])
    for x, y, w, h in boxes:
        im[y:y + h, x:x + w] = 0
    Image.fromarray(im).save(OUT / "room.png")
    (OUT / "aerobics.json").write_text(json.dumps({"width": W, "height": H, "wash": WASH, "panes": boxes}, separators=(",", ":")) + "\n", encoding="utf8")
    print(f"room {W} x {H}, panes {boxes}")
