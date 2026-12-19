"""Her two looks from the raw frames (tries/cup, tries/cone2): she alone, 64 x 64, her middle the middle, her foot row 62, what the generator drew of the thing taken out (the game draws its own cup or cone there, filled as far as it was): cup/, cone/.
python clips.py prints where the game's thing stands in each, [px ahead of her middle, px up from her feet]: `PUZZLED` in src/world/carry.js."""
import shutil, sys
from pathlib import Path
import numpy as np
from PIL import Image
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H.parents[1] / "people/lobos-raw")); sys.path.insert(0, str(H))
from cut import parts
from sets import MID, FOOT, thing
SRC = {"cup": "cup", "cone": "cone2"}; LAST = 16
ORDER = {"cup": [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 15], "cone": [1, 2, 3, 4, 5, 6, 8, 9, 10, 11, 12, 13, 14, 15]}
def raw(n, i): return np.array(Image.open(H / f"tries/{SRC[n]}/{i:02d}.png").convert("RGB")).astype(int)
def place(n, a):
    """Where the game's thing lies over the generator's: its top left in the set's px."""
    t = np.array(thing(n)).astype(int); m = t[..., 3] > 0; h, w = m.shape; x0, y0 = MID + 14 - w // 2, FOOT - 31 - h; best = None
    for dy in range(-12, 4):
        for dx in range(-6, 5):
            q = a[y0 + dy:y0 + dy + h, x0 + dx:x0 + dx + w]; e = np.abs(q[m] - t[m][:, :3]).sum()
            if best is None or e < best[0]: best = (e, dx, dy)
    return x0 + best[1], y0 + best[2], best[1], best[2]
def frame(n, i):
    a = raw(n, i); t = np.array(thing(n)); h, w = t.shape[:2]; x, y, dx, dy = place(n, a); d = a[..., 1] - np.maximum(a[..., 0], a[..., 2]); k = d < 50; Y, X = np.mgrid[:64, :64]
    R, g, b = a[..., 0], a[..., 1], a[..., 2]; skin = (R > 235) & (g > 120) & (b > 110) & (R - b > 30) & (R - b < 110); dark = a.max(-1) < 70
    box = (X >= x - 2) & (X <= x + w + 1) & (Y >= y - 2) & (Y <= y + h); on = np.zeros_like(k); on[y:y + h, x:x + w] = t[..., 3] > 0
    # (Of the thing only what the game's covers may stay, where it stands before her; the rest of the box but her skin and what is joined to her.)
    if n == "cone": k &= ~(box & (X >= np.where(Y < y + 3, x + 4, x + 1)) & (Y >= y) & ~((Y >= y + h - 4) & (skin | dark)))
    else: k &= ~(box & (X >= MID + 9) & ~on & ~skin)
    # (Specks: in her skirt, in her hair.)
    blot = k & (Y > 33) & (Y < 46) & (X > 15) & (X < 31) & (np.abs(a - np.array((50, 51, 83))).sum(-1) > 40) & (np.roll(b, 1, 0) > 75) & (np.roll(b, -1, 0) > 75); a[blot] = (50, 51, 83)
    hot = k & (Y < 13) & (R > 120) & (g < 80); a[hot] = (46, 34, 47)
    P = sorted(parts(k), key=len); m = np.zeros_like(k)
    for p in P[-1]: m[p] = True
    o = np.zeros((64, 64, 4), np.uint8); o[:, 32 - MID:] = np.dstack((a, m * 255)).astype(np.uint8)[:, :64 - (32 - MID)]; return o, (14 + dx, 31 - dy)
if __name__ == "__main__":
    for n in SRC:
        shutil.rmtree(H / n, ignore_errors=True); (H / n).mkdir(); L = [frame(n, i) for i in ORDER[n]]; [Image.fromarray(o).save(H / n / f"{k}.png") for k, (o, _) in enumerate(L)]; print(n, [list(p) for _, p in L])
        for k, (o, p) in enumerate(L):
            t = thing(n); q = Image.fromarray(o); q.alpha_composite(t, (32 + p[0] - t.width // 2, FOOT - p[1] - t.height)); (H / "tries/seen").mkdir(exist_ok=True); q.save(H / f"tries/seen/{n}{k:02d}.png")
