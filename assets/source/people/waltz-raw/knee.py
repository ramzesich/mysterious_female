"""His kneeling leg brought down to the floor (the user: "During the dip, his back leg should be on the ground level. Now
it is hovering"): in the dip's frames, the columns of his leg (left of her gown) moved down until his shin lies on the
frame's floor row, his thigh lengthened by repeating its row 56 so it stays joined to his body. dip/k1 -> dip/k1-fixed
(frames 8 to 12: 8 halfway down, 9 to 12 on the floor)."""
from pathlib import Path
import shutil
import numpy as np
from PIL import Image

D = Path(__file__).resolve().parent
SRC, DST = D / "dip/k1", D / "dip/k1-fixed"
DST.mkdir(exist_ok=True)
for p in SRC.glob("*.png"):
    shutil.copy(p, DST / p.name)
TOP = 56
FLOOR = 70


def blue(a):
    r, g, b = (a[..., k].astype(int) for k in range(3))
    return (a[..., 3] > 0) & (b > r + 40) & (b > g + 25)


def fix(i, part=1.0):
    a = np.array(Image.open(SRC / f"{i:02d}.png").convert("RGBA"))
    bl = blue(a)
    gx = int(np.nonzero(bl[60])[0].min()) - 1           # her gown's outline column at the knee's height
    cols = range(0, gx)
    low = max(int(np.nonzero(a[:, x, 3] > 0)[0].max()) for x in cols if a[TOP:, x, 3].any())
    dy = round((FLOOR - low) * part)
    out = a.copy()
    for x in cols:
        if not a[TOP:, x, 3].any():
            continue
        thigh = a[TOP - 2, x, 3] > 0
        out[TOP:, x] = 0
        for y in range(TOP, a.shape[0]):
            if thigh and y < TOP + dy:
                out[y, x] = a[TOP, x]
            elif y - dy >= TOP:
                out[y, x] = a[y - dy, x]
    Image.fromarray(out).save(DST / f"{i:02d}.png")
    return gx, low, dy


for i, part in ((8, 0.5), (9, 1), (10, 1), (11, 1), (12, 1)):
    print(i, fix(i, part))


# The user's own edit of the held dip (2026-12-12), `dip/dip-by-hand.png`, magenta #FF00FF empty: never written by a
# tool. Frame 12 is it; what the user took out of it is taken out of frames 10 and 11 too (the same stray outline px).
HAND = D / "dip/dip-by-hand.png"
if HAND.exists():
    h = np.array(Image.open(HAND).convert("RGB"))
    mag = (h[..., 0] == 255) & (h[..., 1] == 0) & (h[..., 2] == 255)
    hand = np.dstack([h, np.where(mag, 0, 255).astype(np.uint8)])
    hand[mag] = 0
    Image.fromarray(hand).save(DST / "12.png")
    for i in (10, 11):
        a = np.array(Image.open(DST / f"{i:02d}.png").convert("RGBA"))
        a[mag & (a[..., 3] > 0) & (np.array(Image.open(SRC / "12.png").convert("RGBA"))[..., 3] > 0)] = 0
        Image.fromarray(a).save(DST / f"{i:02d}.png")
