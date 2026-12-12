"""Item 8 (P), RZ: the waltz (TL, his skin put back in frames 9 to 11, her feet: waltz/w1-feet) over the bare corridor round
37 m at the game's px, travelling aft 0.5 m/s at 10 frames a second, then back: r8-waltz.gif, r8-waltz-strip.png.

    python docs/part-11-round-3/deck9/r8_waltz.py"""
import json
import sys
from pathlib import Path
import numpy as np
from PIL import Image
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from playtest import floor_y, exact_x as X  # noqa: E402

OUT = Path(__file__).resolve().parent
SRC = ROOT / "assets/source/people/waltz-raw/waltz/w1-feet"
bare = Image.open(OUT / "r8-bare.png").convert("RGBA")
vx, vy = json.loads((OUT / "r8-bare.json").read_text())
FLOOR = floor_y(9) - vy
fr = [Image.open(SRC / f"{i:02d}.png").convert("RGBA") for i in range(16)]   # 16 is 0 again


def lowest(im):
    return int(np.nonzero(np.array(im)[..., 3] > 0)[0].max())


PXM = X(1) - X(0)
v = 0.5 * PXM / 10                       # px a frame at 10 a second
x = X(34.0) - vx
frames, d = [], 1
for k in range(64):
    pic = fr[k % 16]
    im = bare.copy()
    im.alpha_composite(pic, (round(x) - 48, FLOOR - lowest(pic) + 1))
    frames.append(im)
    x += v * d
    if k == 31:
        d = -1
big = [f.resize((f.width * 2, f.height * 2), Image.NEAREST).convert("P", palette=Image.ADAPTIVE) for f in frames]
big[0].save(OUT / "r8-waltz.gif", save_all=True, append_images=big[1:], duration=100, loop=0)
strip = Image.new("RGBA", (8 * 120, 100))
for j, k in enumerate(range(0, 16, 2)):
    c = frames[k].crop((int(X(34.0) - vx) - 60 + round(v * k), FLOOR - 90, int(X(34.0) - vx) + 60 + round(v * k), FLOOR + 10))
    strip.alpha_composite(c, (j * 120, 0))
strip.resize((strip.width * 3, strip.height * 3), Image.NEAREST).save(OUT / "r8-waltz-strip.png")
print("px/m", PXM)
