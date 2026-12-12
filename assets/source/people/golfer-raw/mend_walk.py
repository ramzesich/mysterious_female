"""walk3's frame 2 lost the putter (the generator's; frames 1 and 3 have it upright by the front leg): drawn back by rule
into raw/walk3-mend/ - the shaft from his near fist (52, 57) down to the head, black-grey-black as frame 0's, the head's
pixels copied from frame 0 (rows 74-77, cols 59-64), his skin kept over the grip. The other frames are copied as they are.

    python assets/source/people/golfer-raw/mend_walk.py"""
from pathlib import Path
import shutil
from PIL import Image
import numpy as np
R = Path(__file__).resolve().parent / "raw"
S, O = R / "walk3", R / "walk3-mend"
O.mkdir(exist_ok=True)
for f in S.glob("*.png"):
    shutil.copy(f, O / f.name)
f0 = np.array(Image.open(S / "00.png").convert("RGBA"))
a = np.array(Image.open(S / "02.png").convert("RGBA"))
K = f0[60, 58].copy()   # the shaft's black (frame 0)
G = f0[60, 57].copy()   # its grey core
print("black", K, "grey", G)


def skin(p):
    r, g, b, al = (int(v) for v in p)
    return al > 128 and r > 200 and g > 150 and b < 170 and r > g


# the shaft: from the fist down, leaning forward to the head
top, bot = (52, 57), (59, 73)
for y in range(top[1], bot[1] + 1):
    t = (y - top[1]) / (bot[1] - top[1])
    x = round(top[0] + t * (bot[0] - top[0]))
    for dx, c in ((-1, K), (0, G), (1, K)):
        if not skin(a[y, x + dx]):
            a[y, x + dx] = c
# the head, frame 0's own pixels, its hosel under the shaft's foot (frame 0: shaft at col 57, head 59-64)
head = f0[74:78, 57:65]
for yy in range(head.shape[0]):
    for xx in range(head.shape[1]):
        if head[yy, xx, 3] > 128:
            a[74 + yy, 57 + 2 + xx] = head[yy, xx]
Image.fromarray(a).save(O / "02.png")
