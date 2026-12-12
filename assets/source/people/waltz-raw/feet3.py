"""Her shoes (the user: "she has no feet"), by rule in every frame of the waltz and her standing picture: two silver
pumps (the uniform's own greys) on the frame's floor row under the middle of her gown, toes the way she faces, a heel
and a sole with the arch between; where the hem lies on the floor there it is lifted 2 px (its bottom rows moved up);
where it swirls higher, her ankle in her own skin shows between. His pixels (his white trousers, his black shoes) are
never drawn over: her foot is behind his leg there. waltz/w1-fixed -> waltz/w1-feet; couple-cut.png -> couple-feet.png."""
from pathlib import Path
import numpy as np
from PIL import Image

D = Path(__file__).resolve().parent
OUT_, LT, MID = (34, 34, 44), (168, 179, 200), (133, 144, 171)
SKIN, SKIN_D = (226, 142, 107), (193, 111, 81)
# which way her toes point in each frame (+1 aft/right, -1 forward/left): she faces him through the turn
FACE = {0: -1, 1: -1, 2: -1, 3: 1, 4: 1, 5: 1, 6: 1, 7: 1, 8: 1, 9: 1, 10: 1, 11: 1, 12: -1, 13: -1, 14: -1, 15: -1,
        16: -1}
MINE_DARK = {3, 4, 5}          # frames where the shoes under her gown, with his legs hidden behind her, are hers


def blue(a):
    r, g, b = (a[..., k].astype(int) for k in range(3))
    return (a[..., 3] > 0) & (b > r + 40) & (b > g + 25)


def his(a, y, x):
    p = a[y, x]
    if not p[3]:
        return False
    light = p[0] > 120 and p[1] > 120 and p[2] > 120
    return bool(light)


def mend(src, dst, face, recolour=False):
    a = np.array(Image.open(src).convert("RGBA"))
    F = int(np.nonzero(a[..., 3] > 0)[0].max())
    bl = blue(a)
    G = [x for x in range(a.shape[1]) if bl[F - 14:F + 1, x].any()]
    cx = int(round(np.mean(G)))
    if recolour:                                   # the dark shoes under her gown made her silver ones
        for y in range(F - 2, F + 1):
            for x in range(min(G), max(G) + 1):
                p = a[y, x]
                if p[3] and int(p[0]) + int(p[1]) + int(p[2]) < 60 and not bl[y, x]:
                    inner = all(a[y + dy, x + dx, 3] for dy, dx in ((0, -1), (0, 1))) and y < F
                    a[y, x, :3] = MID if inner else OUT_
        Image.fromarray(a).save(dst)
        return cx
    old = a.copy()
    for x0 in (cx - face, cx - face * 6):
        for k in range(4):
            x = x0 + face * k
            if his(a, F, x) or his(a, F - 1, x):
                continue
            if bl[F - 1:F + 1, x].any() or (old[F - 1:F + 1, x, 3].any() and bl[F - 4:F, x].any()):
                for y in range(F, F - 10, -1):     # the hem lifted 2 px in this column
                    a[y, x] = old[y - 2, x] if y - 2 >= 0 else 0
                a[F - 1:F + 1, x] = 0
            a[F, x] = (*OUT_, 255)
            a[F - 1, x] = (*(OUT_ if k == 0 else (LT if k == 2 else MID)), 255)
            if k == 0:                              # her ankle up to the hem where it swirls higher
                y = F - 2
                while y > F - 8 and a[y, x, 3] == 0:
                    a[y, x] = (*SKIN, 255)
                    y -= 1
        x = x0 + face
        if not his(a, F, x):
            a[F, x] = (0, 0, 0, 0)                 # the arch: heel and sole apart
    Image.fromarray(a).save(dst)
    return cx


if __name__ == "__main__":
    (D / "waltz/w1-feet").mkdir(exist_ok=True)
    for i in range(17):
        mend(D / f"waltz/w1-fixed/{i:02d}.png", D / f"waltz/w1-feet/{i:02d}.png", FACE[i], i in MINE_DARK)
    mend(D / "couple-cut.png", D / "couple-feet.png", -1)
    WALL = (233, 223, 204, 255)
    s = Image.new("RGBA", (17 * 44, 20), WALL)
    for i in range(17):
        s.alpha_composite(Image.open(D / f"waltz/w1-feet/{i:02d}.png").convert("RGBA").crop((24, 52, 68, 72)), (i * 44, 0))
    s.resize((s.width * 4, s.height * 4), Image.NEAREST).save(D / "waltz/w1-feet-hems.png")
