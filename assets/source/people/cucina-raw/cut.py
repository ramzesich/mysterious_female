"""Takes a diner off the green and the furniture: what differs from the set in her or his half, its largest piece and what it encloses. frame(picture, "lady" or "man") ->
RGBA, 128 x 96, the table's middle at column 64, the floor's line row 88. The still is tries/pair-s3.png (the user's lady in lilac and man in mustard, 2026-12-18)."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H.parent / "lobos-raw"))
G = np.array((0, 200, 60)); SET = np.array(Image.open(H / "set.png").convert("RGB")).astype(int)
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
def frame(pic, who, least=6):
    a = np.array(Image.open(pic).convert("RGB") if not isinstance(pic, Image.Image) else pic.convert("RGB")).astype(int)
    green = a[..., 1] - np.maximum(a[..., 0], a[..., 2]) > 60
    wood = (SET - G).astype(bool).any(-1) & (np.abs(a - SET).max(-1) < 20)          # (the chair's and the table's own pixels, near enough)
    Y, X = np.mgrid[:96, :128]; seat = (SET - G).astype(bool).any(-1) & (Y > 71) & (Y < 80) & (a[..., 0] > 200) & (a[..., 1] < 160)   # (the cushion, repainted)
    m = ~green & ~wood & ~seat; m[:, 64:] &= who != "lady"; m[:, :64] &= who == "lady"; m[89:] = False
    keep = np.zeros_like(m)
    P = pieces(m)
    for p in P[:1]:
        for q in p: keep[q] = True
    hole = pieces(~keep)                                                           # (what she or he encloses is hers or his, but the green)
    for p in hole:
        if len(p) < 12 and not any(y in (0, 95) or x in (0, 127) for y, x in p):
            for q in p: keep[q] = not green[q]
    a[..., 1] = np.where(keep, np.minimum(a[..., 1], np.maximum(a[..., 0], a[..., 2]) + 4), a[..., 1])
    for _ in range(2):                                                              # (the green's olive left on an edge: the nearest clean pixel beside it, inward)
        r, g, b = a[..., 0], a[..., 1], a[..., 2]; bad = keep & (((g > r - 4) & (g > b + 12)) | ((g > r + 6) & (g > b + 2)))
        for y, x in zip(*np.where(bad)):
            near = [(abs(i) + abs(j), y + i, x + j) for i in (-1, 0, 1) for j in (-2, -1, 0, 1, 2) if 0 <= y + i < 96 and 0 <= x + j < 128 and keep[y + i, x + j] and not bad[y + i, x + j]]
            if near: a[y, x] = a[min(near)[1], min(near)[2]]
    return Image.fromarray(np.dstack((a, keep * 255)).astype(np.uint8), "RGBA")
