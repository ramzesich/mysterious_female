"""Item 8 (P), RZ: the shared tangerine (TV, the clip TY: bite/e2) over the bare corridor at the game's px: a tangerine
thrown at them from aft, reaching them waist high or above, caught straight into her raised hands (the user: "the
tangerine flying up from the floor does not look good. If it ends up on the floor, then it stays there, and is pickable.
If it hits them waist and up, it goes to their hands"), her bite at frame 4 (then bit1), his at 12
(bit2), the first half again, her third at 4 (gone), back down; the fruit over her hand at the traced point
(bite/fists.json), its middle (5, 6) there. r8-share.gif, r8-share-strip.png.

    python docs/part-11-round-3/deck9/r8_share.py"""
import json
import re
import sys
from pathlib import Path
import numpy as np
from PIL import Image
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from playtest import floor_y, exact_x as X  # noqa: E402

OUT = Path(__file__).resolve().parent
W = ROOT / "assets/source/people/waltz-raw"
bare = Image.open(OUT / "r8-bare.png").convert("RGBA")
vx, vy = json.loads((OUT / "r8-bare.json").read_text())
FLOOR = floor_y(9) - vy
clip = [Image.open(W / f"bite/e2/{i:02d}.png").convert("RGBA") for i in range(17)]
fists = json.loads((W / "bite/fists.json").read_text())

src = (ROOT / "src/textures.js").read_text(encoding="utf8")
pal = dict(re.findall(r"(\w): '(#[0-9a-f]{6})', //", src.split("const FRUIT_PALETTE")[1].split("};")[0]))


def fruit(name):
    block = src.split(f"{name}': [" if "-" in name else f"{name}: [")[1].split("]")[0]
    rows = re.findall(r"'([^']*)'", block)
    im = Image.new("RGBA", (10, 10))
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch in pal:
                h = pal[ch]
                im.putpixel((x, y), (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255))
    return im


DROP = 3                                   # the fruit held in her fingers: its middle 3 px under their top
FR = {"whole": fruit("tangerine"), "bit1": fruit("tangerine-bit1"), "bit2": fruit("tangerine-bit2")}


def lowest(im):
    return int(np.nonzero(np.array(im)[..., 3] > 0)[0].max())


bx = round(X(35.0) - vx) - 48
by = FLOOR - lowest(clip[0]) + 1
seq = []                                   # (clip frame, fruit state, fruit point or None)
f0 = (bx + fists[0][0], by + fists[0][1])
start = (f0[0] + 120, f0[1] - 6)          # thrown from aft (her throw: 4 px a frame at 10 a second here, a slight drop)
for _ in range(3):
    seq.append((0, None, None))
n = 9
for k in range(n + 1):
    t = k / n
    seq.append((0, "whole", (round(start[0] + (f0[0] - start[0]) * t), round(start[1] + (f0[1] - start[1]) * t * t))))
state = "whole"
order = list(range(0, 17)) + list(range(1, 8)) + list(range(7, -1, -1))
bites = 0
for n, i in enumerate(order):
    if n in (4, 12, 21):                   # her bite, his bite, her third
        bites += 1
    if n == 6:
        state = "bit1"
    if n == 14:
        state = "bit2"
    if n == 23:
        state = None
    f = fists[i]
    seq.append((i, state, (bx + f[0], by + f[1]) if state else None))
for _ in range(6):
    seq.append((0, None, None))
frames = []
for i, st, pt in seq:
    im = bare.copy()
    im.alpha_composite(clip[i], (bx, by))
    if st and pt:
        im.alpha_composite(FR[st], (pt[0] - 5, pt[1] - 6 + DROP))
    frames.append(im.crop((bx - 10, by - 6, bx + 140, by + 74)))
big = [f.resize((f.width * 3, f.height * 3), Image.NEAREST).convert("P", palette=Image.ADAPTIVE) for f in frames]
big[0].save(OUT / "r8-share.gif", save_all=True, append_images=big[1:], duration=[60] * 13 + [110] * (len(big) - 13), loop=0)
keys = [5, 9, 13, 18, 21, 25, 29, 33]
strip = Image.new("RGBA", (len(keys) * 110, 50))
for j, k in enumerate(keys):
    strip.alpha_composite(frames[k].crop((30, 2, 140, 52)), (j * 110, 0))
strip.resize((strip.width * 4, strip.height * 4), Image.NEAREST).save(OUT / "r8-share-strip.png")
print(len(frames))
