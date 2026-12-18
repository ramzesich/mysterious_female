"""One style for the ship's people (the user, 2026-12-18: "Why can't we stick to a single style?"): a newly made figure put on the game's palette as the older cast is, its near-black outlines and its dark greys the cast's dark plums.
Nothing is generated. `house(img, remap)`: an RGBA picture; `remap`: {palette colour: palette colour}, hex, for one that falls badly (a brown beard on the palette's olive). Used on a still BEFORE its clips are generated, and on every frame after."""
import numpy as np
from PIL import Image
from palettize import palettize
PLUM, PLUM2 = (46, 34, 47), (62, 53, 70)
_done = {}
def house(img, remap=None):
    a = np.array(img.convert("RGBA")); m = a[..., 3] > 0; key = tuple(sorted((remap or {}).items())); T = _done.setdefault(key, {}); c = a[m][:, :3]; u = np.unique(c.reshape(-1, 3), axis=0); new = [tuple(int(v) for v in q) for q in u if tuple(int(v) for v in q) not in T]
    if new:
        s = np.zeros((1, len(new), 4), np.uint8); s[..., 3] = 255
        for i, q in enumerate(new): s[0, i, :3] = PLUM if max(q) < 46 else PLUM2 if max(q) < 84 and max(q) - min(q) < 16 else q
        p = np.array(palettize(Image.fromarray(s)).convert("RGBA"))[0, :, :3]
        for q, r in zip(new, p): h = "%02x%02x%02x" % tuple(int(v) for v in r); T[q] = tuple(bytes.fromhex((remap or {}).get(h, h)))
    a[m, :3] = [T[tuple(int(v) for v in q)] for q in c]; return Image.fromarray(a)
