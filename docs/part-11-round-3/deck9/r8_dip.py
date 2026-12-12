"""Item 8 (P), RZ: a round of the waltz ending in the kneeling dip (TO; the clip into it k1, his knee on the floor: k1-fixed, frames 5 to 12, then held
1.5 s, the same frames back up), over the bare corridor at the game's px: r8-dip.gif, r8-dip-strip.png.

    python docs/part-11-round-3/deck9/r8_dip.py"""
import json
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
waltz = [Image.open(W / f"waltz/w1-feet/{i:02d}.png").convert("RGBA") for i in range(16)]
down = [Image.open(W / f"dip/k1-fixed/{i:02d}.png").convert("RGBA") for i in range(5, 13)]


def lowest(im):
    return int(np.nonzero(np.array(im)[..., 3] > 0)[0].max())


v = 0.5 * 48 / 10
seq = []
x = X(33.0) - vx
for k in range(32):                      # two turns aft
    seq.append((waltz[k % 16], x)); x += v
seq += [(f, x) for f in down]            # into the dip
seq += [(down[-1], x)] * 15              # held 1.5 s
seq += [(f, x) for f in down[::-1]]      # and up
for k in range(16):                      # a turn on
    seq.append((waltz[k % 16], x)); x += v
frames = []
for pic, px in seq:
    im = bare.copy()
    im.alpha_composite(pic, (round(px) - 48, FLOOR - lowest(pic) + 1))
    frames.append(im)
big = [f.resize((f.width * 2, f.height * 2), Image.NEAREST).convert("P", palette=Image.ADAPTIVE) for f in frames]
big[0].save(OUT / "r8-dip.gif", save_all=True, append_images=big[1:], duration=100, loop=0)
keys = [31, 33, 35, 37, 39, 45, 58, 62, 64]
cx = round(X(33.0) - vx + 32 * v)
strip = Image.new("RGBA", (len(keys) * 110, 96))
for j, k in enumerate(keys):
    strip.alpha_composite(frames[k].crop((cx - 55, FLOOR - 86, cx + 55, FLOOR + 10)), (j * 110, 0))
strip.resize((strip.width * 3, strip.height * 3), Image.NEAREST).save(OUT / "r8-dip-strip.png")
