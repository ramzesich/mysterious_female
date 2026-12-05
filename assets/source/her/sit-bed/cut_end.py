"""Her end pose cut out of the chosen edit (tries/end-e867469d.png, seed 11) by what differs from the room (set.png),
inside her box only (the edit redrew the window), her largest piece kept and what her outline encloses filled;
then laid on the green set (end-green.png) for the clip, and alone (end-cut.png)."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage

HERE = Path(__file__).parent
TRY = HERE / "tries/end-e867469d.png"
BOX = (58, 36, 108, 104)   # x0, y0, x1, y1 in the 128 canvas
LIMIT = int(sys.argv[1]) if len(sys.argv) > 1 else 70

a = np.asarray(Image.open(TRY).convert("RGB")).astype(int)
s = np.asarray(Image.open(HERE / "set.png").convert("RGB")).astype(int)
d = np.abs(a - s).sum(2) > LIMIT
m = np.zeros_like(d)
x0, y0, x1, y1 = BOX
m[y0:y1, x0:x1] = d[y0:y1, x0:x1]
lab, n = ndimage.label(m)
if n:
    sizes = ndimage.sum(m, lab, range(1, n + 1))
    m = lab == (1 + int(np.argmax(sizes)))
m = ndimage.binary_fill_holes(m)
# The picture's frame and mount, redrawn by the edit, joined to her hair: all but her dark hair cleared right of her.
light = a.sum(2) >= 200
for y0_, y1_, xa in ((30, 49, 87), (55, 70, 90), (74, 84, 86)):
    m[y0_:y1_, xa:] &= ~light[y0_:y1_, xa:]
# Her shin was drawn 23 px from knee to sole, her standing one is 17 (the user: "her leg has to stay proportional"):
# six rows of its straight part taken out, the foot moved up.
CUT = (88, 94)
k = CUT[1] - CUT[0]
for arr in (a, m):
    arr[CUT[0]:-k] = arr[CUT[1]:].copy()
    arr[-k:] = 0
m = m.astype(bool)
# And 1 px thinner from the knee down (the user): on each row of the shin, the skin pixel next to its front (left)
# outline taken out and the outline moved in.
for y in range(75, 89):
    x0 = 62 + int(np.argmax(m[y, 62:74]))
    for arr in (a, m):
        arr[y, x0 + 1:x0 + 2] = arr[y, x0:x0 + 1].copy()
        arr[y, x0] = 0
# The edit sat her 11 px forward of where she stood, and a clip toward it slid her bottom along the bed (the user:
# "Why is she shifting forwards on the bed?"): the pose moved aft so that her bottom is where her squat puts it.
SHIFT = 11
a = np.roll(a, SHIFT, axis=1)
m = np.roll(m, SHIFT, axis=1)
m[:, :SHIFT] = False
rgba = np.zeros((128, 128, 4), np.uint8)
rgba[..., :3] = a
rgba[..., 3] = m * 255
cut = Image.fromarray(rgba)
cut.save(HERE / "end-cut.png")
g = Image.open(HERE / "set-green.png").convert("RGBA")
g.alpha_composite(cut)
g.save(HERE / "end-green.png")
ys, xs = np.nonzero(m)
print("her box", xs.min(), xs.max(), ys.min(), ys.max(), "px", m.sum())
