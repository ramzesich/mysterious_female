"""Her feet (the user: "she has no feet"), in every frame of the waltz and her standing picture: the approved bride's own
lower legs and pumps (`../bride/stand.png`, rows 52 to 62), turned the way she faces, set on the frame's floor row under
the middle of her gown and drawn BEHIND everything (only into empty pixels: the gown and his legs stay in front). Where
the hem lies on the floor over them it is lifted 3 px in those columns (its bottom rows moved up), so the shoes show.
waltz/w1-fixed -> waltz/w1-feet; couple-cut.png -> couple-feet.png."""
from pathlib import Path
import numpy as np
from PIL import Image

D = Path(__file__).resolve().parent
FACE = {0: -1, 1: -1, 2: -1, 3: 1, 4: 1, 5: 1, 6: 1, 7: 1, 8: 1, 9: 1, 10: 1, 11: 1, 12: -1, 13: -1, 14: -1, 15: -1,
        16: -1}
_b = np.array(Image.open(D / "../bride/stand.png").convert("RGBA"))
FEET = _b[52:63, 25:39].copy()           # 11 rows, both feet, facing east (+1)
LIFT = 3


def blue(a):
    r, g, b = (a[..., k].astype(int) for k in range(3))
    return (a[..., 3] > 0) & (b > r + 40) & (b > g + 25)


def light(a):
    return (a[..., 3] > 0) & (a[..., 0] > 120) & (a[..., 1] > 120) & (a[..., 2] > 120)


def mend(src, dst, face):
    a = np.array(Image.open(src).convert("RGBA"))
    F = int(np.nonzero(a[..., 3] > 0)[0].max())
    bl, wh = blue(a), light(a)
    G = [x for x in range(a.shape[1]) if bl[F - 14:F + 1, x].any()]
    cx = int(round(np.mean(G)))
    feet = FEET if face > 0 else FEET[:, ::-1]
    h, w = feet.shape[:2]
    x0, y0 = cx - w // 2, F - h + 1
    lifted = []
    old = a.copy()
    for dx in range(w):
        x = x0 + dx
        col = feet[:, dx, 3] > 0
        if not col.any() or wh[F - 10:F + 1, x].any():
            continue
        if bl[F - 2:F + 1, x].any():               # the hem on the floor here: lifted
            for y in range(F, F - 12, -1):
                a[y, x] = old[y - LIFT, x]
            a[F - LIFT + 1:F + 1, x] = 0
            lifted.append(x)
    for dy in range(h):
        for dx in range(w):
            y, x = y0 + dy, x0 + dx
            if feet[dy, dx, 3] and a[y, x, 3] == 0:
                a[y, x] = feet[dy, dx]
    Image.fromarray(a).save(dst)
    return cx, len(lifted)


if __name__ == "__main__":
    (D / "waltz/w1-feet").mkdir(exist_ok=True)
    for i in range(17):
        print(i, mend(D / f"waltz/w1-fixed/{i:02d}.png", D / f"waltz/w1-feet/{i:02d}.png", FACE[i]), end="; ")
    print(mend(D / "couple-cut.png", D / "couple-feet.png", -1))
    WALL = (233, 223, 204, 255)
    s = Image.new("RGBA", (9 * 44, 40), WALL)
    for k, i in enumerate(range(0, 17, 2)):
        s.alpha_composite(Image.open(D / f"waltz/w1-feet/{i:02d}.png").convert("RGBA").crop((24, 52, 68, 72)), (k * 44, 0))
    for k, i in enumerate(range(1, 17, 2)):
        s.alpha_composite(Image.open(D / f"waltz/w1-feet/{i:02d}.png").convert("RGBA").crop((24, 52, 68, 72)), (k * 44, 20))
    s.resize((s.width * 5, s.height * 5), Image.NEAREST).save(D / "waltz/w1-feet-hems.png")
