"""The user's "All frames: a grey pixel in her hair, repaint it" (2026-12-02), on her sitting picture too (`stand.png`, what
the game shows between her tips): the one light pixel on the outline at the back of her hair repainted with the dark
outline round it, by `tip/fix_pixels.py`'s rule (her head's rows here 22 to 42: the clip's canvas has her at (4, 8)).
Found at the build (2026-12-02). Idempotent.    python fix_stand.py   (after seat_out.py)"""
from collections import Counter
from pathlib import Path

from PIL import Image

p = Path(__file__).resolve().parent / "stand.png"
im = Image.open(p).convert("RGBA")
px = im.load()
fixed = []
for y in range(22, 42):
    xs = [x for x in range(16, 66) if px[x, y][3]]
    if not xs:
        continue
    x, c = xs[0], px[xs[0], y]
    if c[3] and max(c[:3]) > 140:
        dark = [px[x, y + d] for d in (-1, 1, -2, 2)] + [px[x + 1, y + d] for d in (-1, 0, 1)]
        dark = [n for n in dark if n[3] and max(n[:3]) < 80]
        if dark:
            px[x, y] = Counter(dark).most_common(1)[0][0]
            fixed.append((x, y, c[:3]))
im.save(p)
print(fixed)
