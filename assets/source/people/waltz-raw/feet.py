"""Her shoes put under the gown's hem by rule in every frame of the waltz (the user: "she has no feet"): silver pumps
in the uniform's own greys, the hem lifted over them by an outline row. waltz/w1-fixed -> waltz/w1-feet, and the
standing picture couple-cut.png -> couple-feet.png."""
from pathlib import Path
import numpy as np
from PIL import Image

D = Path(__file__).resolve().parent
OUT_, LT, MID, DK = (34, 34, 44), (168, 179, 200), (133, 144, 171), (70, 75, 101)
# which way her toes point in each frame (+1 aft/right, -1 forward/left), from the clip: she faces him
FACE = {0: -1, 1: -1, 2: -1, 3: 1, 4: 1, 5: 1, 6: 1, 7: 1, 8: 1, 9: 1, 10: 1, 11: 1, 12: -1, 13: -1, 14: -1, 15: -1,
        16: -1}


def blue(a):
    r, g, b = a[..., 0].astype(int), a[..., 1].astype(int), a[..., 2].astype(int)
    return (a[..., 3] > 0) & (b > r + 40) & (b > g + 25)


def shoe(a, x0, face, floor):
    """A pump 4 px long, its heel at x0, toe toward face: sole on the floor row, its top one row up, the hem's edge
    outlined over it."""
    xs = [x0 + face * k for k in range(4)]
    for k, x in enumerate(xs):
        a[floor, x, :3] = OUT_
        a[floor - 1, x, :3] = (OUT_ if k in (0, 3) else (LT if k == 2 else MID))
        a[floor - 2, x, :3] = OUT_ if blue(a[floor - 2:floor - 1, x:x + 1])[0, 0] else a[floor - 2, x, :3]
        a[floor, x, 3] = a[floor - 1, x, 3] = 255


def mend(src, dst, face):
    a = np.array(Image.open(src).convert("RGBA"))
    bl = blue(a)
    floor = int(np.nonzero(a[..., 3] > 0)[0].max())
    ys, xs = np.nonzero(bl[floor - 4:floor + 1])
    if len(xs) == 0:
        Image.fromarray(a).save(dst)
        return None
    cx = int(round(xs.mean()))
    shoe(a, cx - face * 1, face, floor)           # her front foot under her middle
    shoe(a, cx - face * 5, face, floor)           # the other a step behind
    Image.fromarray(a).save(dst)
    return cx


(D / "waltz/w1-feet").mkdir(exist_ok=True)
for i in range(17):
    print(i, mend(D / f"waltz/w1-fixed/{i:02d}.png", D / f"waltz/w1-feet/{i:02d}.png", FACE[i]))
print("stand", mend(D / "couple-cut.png", D / "couple-feet.png", -1))
