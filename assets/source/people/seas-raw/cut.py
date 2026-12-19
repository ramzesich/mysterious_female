"""The forward dining room's two, cut out for its own armchairs and tables (deck 5; the user, 2026-12-18, plan 7n): `man(picture)` the man in burgundy off the green and the furniture (tries/man-s3.png, his
still), `lady(i)` a frame of the turban's sip (../extravagant-raw/clean/turban/) without Le Bistro's table and teal chairs. Each RGBA, 80 x 80, the table's middle its column 40, the floor's line its foot.
In the game the armchair's near arm and the table are drawn again over them (`cover`), so what those hide is not mended."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
H = Path(__file__).resolve().parent; sys.path.append(str(H.parent / "cucina-raw"))
SET = np.array(Image.open(H / "set.png").convert("RGB")).astype(int); GREEN = np.array((0, 200, 60)); FURN = (SET - GREEN).astype(bool).any(-1)
LEAN = 5                                                        # (she sits nearer the table than at Le Bistro's: the armchair is deeper)
def pieces(m):
    m = m.copy(); out = []
    for y, x in zip(*np.where(m)):
        if not m[y, x]: continue
        q, p = [(y, x)], []; m[y, x] = False
        while q:
            a, b = q.pop(); p.append((a, b))
            for c, d in ((a + i, b + j) for i in (-1, 0, 1) for j in (-1, 0, 1)):
                if 0 <= c < m.shape[0] and 0 <= d < m.shape[1] and m[c, d]: m[c, d] = False; q.append((c, d))
        out.append(p)
    return sorted(out, key=len, reverse=True)
def man(pic):
    a = np.array((pic if isinstance(pic, Image.Image) else Image.open(pic)).convert("RGB")).astype(int); r, g, b = a[..., 0], a[..., 1], a[..., 2]
    green = g - np.maximum(r, b) > 60; chair = FURN & (np.abs(a - SET).max(-1) < 26)
    Y, X = np.mgrid[:96, :128]; rose = X < 70                   # (the vase and all that is the table's own)
    grey = FURN & (np.abs(r - g) < 14) & (np.abs(g - b) < 20) & (r > 92) & (X > 74) & (Y > 52)        # (the armchair, repainted)
    m = ~green & ~chair & ~rose & ~grey; m[88:] = False; keep = np.zeros_like(m)
    for p in pieces(m):
        if len(p) >= 8:
            for q in p: keep[q] = True
    for p in pieces(~keep):
        if len(p) < 6:
            for q in p: keep[q] = not green[q]
    a[..., 1] = np.where(keep & (g > np.maximum(r, b) + 4), np.maximum(r, b), g)
    near = [(i, j) for i in (-1, 0, 1) for j in (-1, 0, 1) if i or j]
    for y, x in zip(*np.where(keep & (Y < 70))):                # (a spur of one pixel off his back goes; the ground's teal on an edge: the cleanest pixel beside it)
        n = [(y + i, x + j) for i, j in near if keep[y + i, x + j]]
        if len(n) <= 2 and X[y, x] > 90: keep[y, x] = False
        elif min(a[y, x, 1], a[y, x, 2]) > a[y, x, 0] + 40: a[y, x] = max((a[q] for q in n if min(a[q][1], a[q][2]) <= a[q][0] + 40), key=lambda c: c[0])
    return Image.fromarray(np.dstack((a, keep * 255)).astype(np.uint8), "RGBA").crop((24, 8, 104, 88))
def lady(i):
    im = Image.open(H.parent / f"extravagant-raw/clean/turban/{i}.png").convert("RGBA"); a = np.array(im).astype(int); r, g, b = a[..., 0], a[..., 1], a[..., 2]; Y, X = np.mgrid[:80, :80]
    gone = (b > r + 10) & (g > r + 8) & (Y > 38) | (X < 10) & (Y > 41) & (a[..., :3].max(-1) < 70) | (X < 10) & (Y > 60)      # the teal chair, its post, its legs
    gone |= (X >= 50) | (X >= 34) & (Y >= 44) | (X >= 24) & (Y >= 50) & (a[..., :3].min(-1) > 120) | (X >= 28) & (Y >= 56)                  # the lamp, the cups, the cloth and the table's foot
    gone &= ~((a[..., :3] == (206, 216, 222)).all(-1) & (Y < 50))                                                                  # (her glass)
    a[gone] = 0; o = np.zeros_like(a); keep = np.zeros((80, 80), bool)
    for p in pieces(a[..., 3] > 0):
        if len(p) >= 8 or p[0][0] < 48:
            for q in p: keep[q] = True
    a[~keep] = 0; o[:, LEAN:] = a[:, :-LEAN]; return Image.fromarray(o.astype(np.uint8), "RGBA")
