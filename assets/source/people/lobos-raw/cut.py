"""The figures out of the raw clips. The generator painted its ground afresh frame by frame, so a figure is what a flood from the picture's edge cannot reach: the flood stops at
dark outlines, at the drink's lime, and (his) at skin. Colours set to the stills' own."""
from pathlib import Path
import numpy as np
from PIL import Image
H = Path(__file__).resolve().parent
def load(f): return np.array(Image.open(f).convert("RGB"))
def lime(c): return (c[..., 1] > c[..., 0] + 14) & (c[..., 1] > c[..., 2] + 70) & (c[..., 1] > 110)
def dark(c, t=78): return c.max(2) < t
def flood(stop):
    h, w = stop.shape; seen = np.zeros_like(stop); st = [(y, x) for y in range(h) for x in (0, w - 1)] + [(y, x) for x in range(w) for y in (0, h - 1)]
    st = [p for p in st if not stop[p]]
    for p in st: seen[p] = True
    while st:
        y, x = st.pop()
        for q in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
            if 0 <= q[0] < h and 0 <= q[1] < w and not stop[q] and not seen[q]: seen[q] = True; st.append(q)
    return seen
def parts(m):
    h, w = m.shape; seen = np.zeros_like(m); out = []
    for y in range(h):
        for x in range(w):
            if m[y, x] and not seen[y, x]:
                st, p = [(y, x)], []; seen[y, x] = True
                while st:
                    a, b = st.pop(); p.append((a, b))
                    for u in (-1, 0, 1):
                        for v in (-1, 0, 1):
                            q = (a + u, b + v)
                            if 0 <= q[0] < h and 0 <= q[1] < w and m[q] and not seen[q]: seen[q] = True; st.append(q)
                out.append(p)
    return sorted(out, key=len, reverse=True)
def palette(*files):
    s = set()
    for f in files:
        a = load(f).reshape(-1, 3).astype(int); a = a[(np.minimum(a[:, 0], a[:, 2]) - a[:, 1]) < 30]; s |= {tuple(int(k) for k in p) for p in a}
    return np.array(sorted(s))
def snap(a, al, pal):
    ys, xs = np.where(al); c = a[ys, xs].astype(int); out = np.zeros((len(c), 3), np.uint8)
    for i in range(0, len(c), 2000): d = ((c[i:i + 2000, None] - pal[None]) ** 2 * np.array([2, 4, 3])).sum(-1); out[i:i + 2000] = pal[d.argmin(1)]
    a = a.copy(); a[ys, xs] = out; return a
def figure(a, keep=1, small=0, green=True, thr=78):
    c = a.astype(int); stop = dark(c, thr) | (lime(c) if green else False); m = ~flood(stop); P = parts(m); o = np.zeros_like(m)
    for i, p in enumerate(P):
        if i < keep and len(p) > 30 or (small and len(p) <= 12 and any(lime(c)[q] for q in p)):
            for q in p: o[q] = True
    return o
