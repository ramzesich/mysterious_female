"""A frame of one of the four out of a clip (plan 7n's place 4): `cell(who, clip, i)`, RGBA 80 x 80 as their still (`stills/`), the still's own pixels but for what moves (over `WAIST`); the ground of some raw
frames came back red or orange, so it is told by the colour at the picture's edge. `toe(i)`: the beer drinker's foot tap, by rule from his own shoe (the generator moved his whole leg, twice)."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
H = Path(__file__).resolve().parent; sys.path.append(str(H))
from seats import SEATS, still                                                      # noqa: E402
WAIST = {"burgundy": 71, "guest": 68, "beer": 67, "wine": 70}                       # (the first row of their legs: below it nothing moves)
HELD = {"guest": 62, "wine": 62}                                                    # (from this column on a loose piece is the glass, not a speck)
RGB = lambda p: np.array(Image.open(p).convert("RGB")).astype(int)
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
def cell(who, clip, i):
    base = still(who)
    if not clip or i == 0: return base
    flat = "-flat" if who in ("beer", "wine") else ""                                                             # (the sofa's two: the sofa one green, or its pixels came into their sleeves)
    low = SEATS[who][0]; a, first, seat = RGB(H / f"tries/{clip}/{i:02d}.png"), RGB(H / f"{who}{flat}.png"), RGB(H / f"set-{who}{flat}.png")
    v, n = np.unique(a[:30].reshape(-1, 3), axis=0, return_counts=True); g = v[n.argmax()]; r_, g_, b_ = a[..., 0], a[..., 1], a[..., 2]
    near = lambda p, q, t: np.abs(p - q).sum(-1) < t
    green = np.array((0, 200, 60)); bare = near(seat, green, 1)
    out = near(a, g, 40) | (g_ - np.maximum(r_, b_) > 25) | near(a, seat, 60) & ~bare | (g_ > r_ + 14) & (g_ > b_ - 14) & (g_ < 150)   # (nobody there: the ground, the seat, its green)
    moved = ~near(a, first, 54); moved[WAIST[who]:] = False
    o = np.zeros((96, 128, 4), int); o[8 + low:88 + low, 24:104] = np.array(base).astype(int)
    o[moved & out] = 0; m = moved & ~out; o[m] = np.dstack((a, np.full(a.shape[:2], 255)))[m]
    on = o[..., 3] > 0
    for p in pieces(on)[1:]:
        if len(p) < 120 and not (who in HELD and all(HELD[who] <= q[1] and q[0] > 38 for q in p) and len(p) > 4):
            for q in p: o[q] = 0                                                                                  # (the generator's specks round them; a glass is kept)
    on = o[..., 3] > 0
    for p in pieces(~on):
        if len(p) < 4:                                                                                            # (a hole of a pixel or two in them: the pixel beside it)
            for y, x in p: o[y, x] = next((o[y + j, x + i] for i, j in ((-1, 0), (1, 0), (0, -1), (0, 1)) if o[y + j, x + i, 3]), o[y, x])
    Y, X = np.mgrid[:96, :128]; pale = m & (o[..., :3].min(-1) > 165)                                             # (a white speck on a shirt, a belt, an ear: the pixel beside it)
    pale &= {"beer": (Y > 46) & (X < 80), "guest": (Y > 58) & (X < 74) | (X < 60), "burgundy": X < 0, "wine": X < 0}[who]
    for y, x in zip(*np.where(pale)): o[y, x] = next((o[y + j, x + i] for i, j in ((-1, 0), (1, 0), (0, -1), (0, 1)) if o[y + j, x + i, 3] and not pale[y + j, x + i]), o[y, x])
    if who == "burgundy": o[:, :50] = 0                                                                           # (the chair's edge, behind his back)
    return Image.fromarray(o[8 + low:88 + low, 24:104].astype(np.uint8), "RGBA")
def toe(i, shoe=(74, 79)):
    """His shoe (its rows) with the front of it up by i px, its heel where it was."""
    im = still("beer"); a = np.array(im); o = a.copy(); r0, r1 = shoe; xs = np.where(a[r0 + 2:r1, :, 3].any(0))[0]; x1 = xs.max() + 1
    for x in range(x1 - 8, x1):
        up = i if x >= x1 - 5 else max(0, i - 1); col = a[r0:r1, x].copy()
        if up: o[r0:r1, x] = 0; o[r0 - up:r1 - up, x] = np.where(col[:, 3:] > 0, col, o[r0 - up:r1 - up, x])
    return Image.fromarray(o)
