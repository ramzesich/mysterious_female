"""Her shoes (the user: "she has no feet"): the gown's hem lifted 2 px off the floor in the columns that are only the
gown (its bottom 9 rows moved up 2, two rows of its inside left out), and two silver pumps (the uniform's own greys)
drawn in the 2 rows it frees, under her middle, toes the way she faces. waltz/w1-fixed -> waltz/w1-feet;
couple-cut.png -> couple-feet.png."""
from pathlib import Path
import numpy as np
from PIL import Image

D = Path(__file__).resolve().parent
OUT_, LT, MID = (34, 34, 44), (168, 179, 200), (133, 144, 171)
FACE = {0: -1, 1: -1, 2: -1, 3: 1, 4: 1, 5: 1, 6: 1, 7: 1, 8: 1, 9: 1, 10: 1, 11: 1, 12: -1, 13: -1, 14: -1, 15: -1,
        16: -1}
LIFT = 2


def blue(a):
    r, g, b = (a[..., k].astype(int) for k in range(3))
    return (a[..., 3] > 0) & (b > r + 40) & (b > g + 25)


def light(a):
    return (a[..., 3] > 0) & (a[..., 0] > 120) & (a[..., 1] > 120) & (a[..., 2] > 120)


def mend(src, dst, face):
    a = np.array(Image.open(src).convert("RGBA"))
    bl, wh = blue(a), light(a)
    floor = int(np.nonzero(a[..., 3] > 0)[0].max())
    cols = []
    for x in range(a.shape[1]):
        ys = np.nonzero(a[:, x, 3] > 0)[0]
        if not len(ys):
            continue
        b = ys.max()
        if b < floor - 1 or wh[b - 8:b + 1, x].any() or not bl[b - 3:b + 1, x].any():
            continue
        cols.append(x)
    old = a.copy()
    for x in cols:
        b = floor
        for y in range(b - 8, b - LIFT + 1):
            a[y, x] = old[y + LIFT, x]
        a[b - LIFT + 1:b + 1, x] = 0
    if cols:
        cx = int(round(np.mean(cols)))
        for x0 in (cx - face, cx - face * 6):                    # her front foot under her middle, the other behind
            for k in range(4):
                x = x0 + face * k
                if a[floor, x, 3] and not (x in cols):
                    continue
                a[floor, x] = (*OUT_, 255)
                a[floor - 1, x] = (*(OUT_ if k == 0 else (LT if k == 2 else MID)), 255)
            a[floor, x0 + face] = (0, 0, 0, 0)                     # the gap under her arch, heel and sole apart
    Image.fromarray(a).save(dst)
    return len(cols)


(D / "waltz/w1-feet").mkdir(exist_ok=True)
for i in range(17):
    print(i, mend(D / f"waltz/w1-fixed/{i:02d}.png", D / f"waltz/w1-feet/{i:02d}.png", FACE[i]), end="; ")
print("stand", mend(D / "couple-cut.png", D / "couple-feet.png", -1))
