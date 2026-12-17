"""The gym (deck 11, 82 to 102 m), redecorated after the user's photo of the real one (2026-12-17, 11EQ): round wooden columns with white tops between tall windows
on the sea, mahogany panelling at both ends, a clock over the crew door, a wall of mirrors behind the weights.

From the generated pieces in `assets/source/gym/tries/` (its README has the jobs) into `assets/ship/gym/`:

- `room.png`: the whole back of the room, 960 x 128 (ceiling to floor), its panes empty: the live sea and sky show through them.
- `gym.json`: its size and the panes' boxes, px from its top left corner (`src/world/roompicture.js`).

- `barbell.png`, `barbell.json`: the man with the barbell (11EK, 11ET), every frame 112 x 104, his middle column 56, his soles on row 100: from the cleaned clips
  (`assets/source/gym/clean.py`), in his own colours; `bar` the barbell's height in each frame, `her` hers as she holds it (`src/world/barbell.js`).

    python tools/build_gym.py"""
import json
import random
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "assets" / "source" / "gym" / "tries"
OUT = ROOT / "assets" / "ship" / "gym"
W, H = 960, 128
WASH, TOWARD = 0.12, (233, 223, 204)
COLUMN, WINDOW = (187, 203), (64, 186)      # one column and one window of `bay-s3`, its px
FIRST, STEP, WINDOWS = 48, 138, 5           # the first column's left edge in the room, from column to column, how many windows
PANES = ((69, 54), (128, 54))               # a window's two panes in `bay-s3`: left edge, width
PANE_Y = (12, 114)
CLOCK = (27, 28, 10.5)
UNDER = 4                                   # the floor's own rows under its line: speckled sand-coloured rubber, a joint every metre
CLIPS = ("lift", "hold", "shift", "bite")


def room():
    bay, mir = (np.array(Image.open(SRC / f"{n}-s3.png").convert("RGB")) for n in ("bay", "mirror"))
    out = np.zeros((H, W, 3), np.uint8)
    # the panelling of the forward end: the mirror wall's own, its two clear stretches in turn
    strips = [mir[:, 211:223], mir[:, 21:33]]
    for k in range(4):
        out[:, k * 12:k * 12 + 12] = strips[k % 2]
    yy, xx = np.mgrid[0:H, 0:W]
    disc = (xx - CLOCK[0]) ** 2 + (yy - CLOCK[1]) ** 2 <= CLOCK[2] ** 2
    ys, xs = np.nonzero(disc)
    out[ys, xs] = bay[ys, xs]
    panes = []
    for k in range(WINDOWS + 1):
        x = FIRST + k * STEP
        out[:, x:x + 16] = bay[:, COLUMN[0]:COLUMN[1]]
        if k < WINDOWS:
            out[:, x + 16:x + STEP] = bay[:, WINDOW[0]:WINDOW[1]]
            panes += [[x + 16 + a - WINDOW[0], PANE_Y[0], w, PANE_Y[1] - PANE_Y[0]] for a, w in PANES]
    x = FIRST + WINDOWS * STEP + 16
    out[:, x:] = mir[:, 224 - (W - x):]
    out[:, x:x + 2] = mir[:, 20:22]
    return out, panes


def floor():
    rng = random.Random(4)
    out = np.zeros((UNDER, W, 3), np.uint8)
    for x in range(W):
        for y in range(UNDER):
            t = rng.randrange(-10, 11)
            out[y, x] = [min(255, max(0, c + t)) for c in ((206, 176, 128) if y == 0 else (186, 154, 108))] if x % 48 else (150, 122, 88)
    return out


def man():
    clips = ROOT / "assets" / "source" / "gym" / "clips"
    bars = json.loads((clips / "bar.json").read_text())
    frames, at = [], {}
    for c in CLIPS:
        at[c] = [len(frames), len(bars[c])]
        frames += [Image.open(clips / c / f"{i}.png").convert("RGBA") for i in range(len(bars[c]))]
    w, h = frames[0].size
    sheet = Image.new("RGBA", (8 * w, -(-len(frames) // 8) * h))
    for i, f in enumerate(frames):
        sheet.paste(f, (i % 8 * w, i // 8 * h))
    sheet.save(OUT / "barbell.png")
    data = {"w": w, "h": h, "clips": at, "bar": {c: bars[c] for c in CLIPS}, "her": {k: [b and b[0] for b in bars[f"her-{k}"]] for k in ("up", "kick")}}
    (OUT / "barbell.json").write_text(json.dumps(data, separators=(",", ":")) + "\n", encoding="utf8")
    print(f"the man: {len(frames)} frames, {sheet.size}")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    pic, panes = room()
    rgb = pic.astype(float) * (1 - WASH) + np.array(TOWARD) * WASH
    im = np.dstack([np.vstack([rgb.round().astype(np.uint8), floor()]), np.full((H + UNDER, W), 255, np.uint8)])
    for x, y, w, h in panes:
        im[y:y + h, x:x + w] = 0
    Image.fromarray(im).save(OUT / "room.png")
    (OUT / "gym.json").write_text(json.dumps({"width": W, "height": H, "under": UNDER, "wash": WASH, "panes": panes}, separators=(",", ":")) + "\n", encoding="utf8")
    print(f"room {W} x {H}, {len(panes)} panes")
    man()
