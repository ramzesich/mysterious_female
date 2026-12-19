"""The Seven Seas' aft two, cut out for the room's own chairs and tables (deck 5; plan 7n): `man(picture)` the man in white off the green and the furniture, `lady(i)` a frame of the plumed hat's sip, from
the raw frames (../extravagant-raw/tries/hat-s5/: the cleaned ones cut her plume off at the picture's side), without Le Bistro's table and teal chairs. Each RGBA, 80 x 80, the table's middle its column 40,
the floor's line its foot. In the game the table is drawn again over them (`cover`)."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
H = Path(__file__).resolve().parent; sys.path.append(str(H.parent / "extravagant-raw"))
from clean import cleaned, ground                                                   # noqa: E402
sys.path.pop()                                                  # (its rough.py is not La Cucina's)
SET = np.array(Image.open(H / "set.png").convert("RGB")).astype(int); GREEN = np.array((0, 200, 60)); FURN = (SET - GREEN).astype(bool).any(-1)
LEAN = 7                                                        # (she sits that much nearer the table than at Le Bistro's)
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
    a = np.array((pic if isinstance(pic, Image.Image) else Image.open(pic)).convert("RGB")).astype(int); r, g, b = a[..., 0], a[..., 1], a[..., 2]; Y, X = np.mgrid[:96, :128]
    green = g - np.maximum(r, b) > 60; same = FURN & (np.abs(a - SET).max(-1) < 26)
    pink = FURN & (r > 190) & (r - b > 40) & (g > 150) & ((X >= 93) | (Y >= 71))                                                       # (the chair's back and seat, repainted)
    foot = (Y > 81) & (X >= 62) & ~green & (a.max(-1) < 150) & ~((X > 78) & same)                                                   # (his shoes, over the table's foot)
    m = ~green & ~same & ~pink & ((X >= 75) | (X >= 66) & (Y < 64)) | foot; m[88:] = False; keep = np.zeros_like(m)
    for p in pieces(m):
        if len(p) >= 8 and (max(q[1] for q in p) > 78 or p[0][0] > 80):                                                              # (a glass or the flame, repainted, is not his)
            for q in p: keep[q] = True
    for p in pieces(~keep):
        if len(p) < 6:
            for q in p: keep[q] = not green[q]
    a[..., 1] = np.where(keep & (g > np.maximum(r, b) + 4), np.maximum(r, b), g)
    for y, x in zip(*np.where(keep & (Y < 70))):                # (the ground's green on an edge, teal or olive: the pixel beside it that is brightest red)
        c = a[y, x]; n = [(y + i, x + j) for i in (-1, 0, 1) for j in (-1, 0, 1) if (i or j) and keep[y + i, x + j]]
        if n and (min(c[1], c[2]) > c[0] + 30 or (c[1] >= c[0] - 12 and c[1] > c[2] + 30)): a[y, x] = max((a[q] for q in n), key=lambda v: v[0] - abs(int(v[1]) - int(v[2])) // 4)
    skin = lambda c: c[0] > 150 and c[0] > c[2] + 50
    for y, x in zip(*np.where(keep & (Y > 34) & (Y < 66) & (X < 90))):                                                                  # (a grey pixel on his face or a fingertip: the skin beside it)
        c = a[y, x]; n = [a[y + i, x + j] for i in (-1, 0, 1) for j in (-1, 0, 1) if (i or j) and keep[y + i, x + j]]; k = [v for v in n if skin(v)]
        if np.ptp(c) < 34 and 85 < c.mean() < 185 and len(k) >= max(2, len(n) // 2): a[y, x] = k[0]
    return Image.fromarray(np.dstack((a, keep * 255)).astype(np.uint8), "RGBA").crop((24, 8, 104, 88))
def lady(i):
    a = np.array(cleaned(Image.open(H.parent / f"extravagant-raw/tries/hat-s5/{i:02d}.png"))).astype(int); r, g, b = a[..., 0], a[..., 1], a[..., 2]; Y, X = np.mgrid[:88, :88]; on = ~ground(a)
    glass = on & (b > r + 12) & (g > r + 8) & (X > 28) & (X < 52) & (Y > 22) & (Y < 50); a[glass] = (206, 216, 222)
    gone = (Y > 44) & (b > r + 6) & (g > r + 6) & (X < 30) & ~glass                                                                   # the teal chair and its dark wood
    gone |= (X < 11) & (Y > 44) & (a.max(-1) < 70) | (Y > 66) & (r < b + 24) | (Y > 61) & (X > 33) & (r < b + 40)                     # its post; under her hips only the gown is hers; the cloth
    gone |= (X > 50) | (X > 39) & (Y > 48) | (X > 37) & (Y > 80)                                                                                  # the lamp, the cups, the table's foot
    tint = on & ~glass & (np.minimum(g, b) > r + 4); a[tint] = a[tint].mean(-1, keepdims=True).astype(int)                             # (the green's tint on her hat and feathers)
    on &= ~gone; keep = np.zeros_like(on)
    for p in pieces(on):
        if len(p) >= 8 or (p[0][0] < 50 and len(p) >= 2):
            for q in p: keep[q] = True
    src = np.dstack((a, keep * 255)); src[~keep] = 0
    w = np.zeros((88, 112, 4)); w[:, 8:96] = src; return Image.fromarray(w[4:84, 8 + 4 - LEAN:88 + 4 - LEAN].astype(np.uint8), "RGBA")
