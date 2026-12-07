"""The sunset's smaller version (the user: "make the sunset picture a bit smaller"): the 160 x 64 try redrawn at 128 x 52
(`tries/sun-128-conv.png`, image_to_pixelart, 1 generation) came darker: its sky, hills and sea set to the big try's colours by rule,
its sun, stars and grid lines kept. Into `mural-sun.png`.

    python sun_small.py"""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
T = Path(__file__).resolve().parent / "tries"
big = np.array(Image.open(T / "mural-sun-7.png").convert("RGB"))
c = np.array(Image.open(T / "sun-128-conv.png").convert("RGB")).astype(int)
H, W, _ = c.shape


def mode(row):
    u, n = np.unique(row.reshape(-1, 3), axis=0, return_counts=True)
    return u[np.argmax(n)]


BIG_HZ = next(y for y in range(30, 64) if big[y, 5][1] > 150)        # the big one's horizon, its first turquoise row
HZ = 34                                                                # the small one's
HILL, PALM, SEA = (big[BIG_HZ - 2, 4], (108, 36, 104), big[BIG_HZ + 12, 79 - 40])
SEA = mode(big[BIG_HZ + 4:])
LINE = np.array((47, 245, 250))
out = np.zeros_like(c)
for y in range(H):
    if y < HZ:
        by = min(BIG_HZ - 1, y * BIG_HZ // HZ)
        sky = mode(np.concatenate([big[by, 44:54], big[by, 106:116]]))
        sm = np.median(np.concatenate([c[y, 36:42], c[y, 86:92]]), axis=0)
    for x in range(W):
        p = c[y, x]
        if y >= HZ:
            out[y, x] = LINE if p[1] > 120 else (LINE * 0.45 + SEA * 0.55 if p[2] > 110 and p[1] > 40 else SEA)
            continue
        sun = (x - 63.5) ** 2 + (y - 23.5) ** 2 < 20.5 ** 2
        if sun and p[0] > 140 or p[0] > 200:
            out[y, x] = p
        elif p[1] > 110 and p[2] > 130:
            out[y, x] = LINE
        elif abs(x - 63.5) > 20 and y > 5 and (p[0] - sm[0] > 22 and p[1] < 70):
            out[y, x] = PALM
        elif abs(x - 63.5) > 20 and y > 5 and p.sum() < sm.sum() - 45:
            out[y, x] = HILL
        else:
            out[y, x] = sky
# The sea's grid drawn again by rule (the redraw's lines were broken): rows, and lines from one point over the horizon.
DIM = LINE * 0.45 + SEA * 0.55
out[HZ:] = SEA
for y in (37, 41, 46):
    out[y] = DIM
im = Image.fromarray(out.astype("uint8"))
d = ImageDraw.Draw(im)
for k in (0, 29, 60, 96, 140, 200):
    for x, way in ((63, -1), (64, 1)):
        d.line((x + way * round(k * 7 / 24), HZ, x + way * k, H - 1), fill=tuple(int(v) for v in LINE))
out = np.array(im)
out[HZ] = LINE
# The hills whole under their outline; the lone yellow chip a star.
for x in range(W):
    if abs(x - 63.5) > 34:
        out[29:HZ, x] = HILL
out[3:8, 9:14] = out[3:8, 20:21]
out[4:7, 11] = out[5, 10:13] = (254, 220, 48)
Image.fromarray(out.astype("uint8")).save(T.parent / "mural-sun.png")
