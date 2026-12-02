"""The user's pixels on her tip (2026-12-02): "All frames: a grey pixel in her hair, repaint it"; "Frame 16: a reddish pixel
on the bottom of her foot". In `cut-pa23/`: in every frame the one light pixel on the outline at the back of her hair (a row's
first pixel, grey in frame 0, beige in the rest; it moves with her lean) is repainted with the dark outline round it; in frame 16 the stray red kernel under her shoe (57, 87) of the lying layer is
taken out.    python fix_pixels.py   (after `python cut.py pa23` and the copy to cut-pa23/)"""
from collections import Counter
from pathlib import Path

from PIL import Image

H = Path(__file__).resolve().parent / "cut-pa23"
ROWS = range(30, 50)                 # her head's rows, above the seat's backrest (canvas px)


def light(c):
    return c[3] and max(c[:3]) > 140


for i in range(17):
    p = H / f"{i}.png"
    im = Image.open(p).convert("RGBA")
    px = im.load()
    fixed = []
    for y in ROWS:
        xs = [x for x in range(20, 70) if px[x, y][3]]
        if not xs:
            continue
        x = xs[0]                         # (the back of her head: the row's first pixel, the hair's outline)
        c = px[x, y]
        if light(c):
            dark = [px[x, y + d] for d in (-1, 1, -2, 2)] + [px[x + 1, y + d] for d in (-1, 0, 1)]
            dark = [n for n in dark if n[3] and max(n[:3]) < 80]
            if dark:
                px[x, y] = Counter(dark).most_common(1)[0][0]
                fixed.append((x, y, c[:3]))
    im.save(p)
    print(i, fixed)

p = H / "floor-16.png"
im = Image.open(p).convert("RGBA")
print("floor-16 (57, 87):", im.getpixel((57, 87)))
im.putpixel((57, 87), (0, 0, 0, 0))
im.save(p)
