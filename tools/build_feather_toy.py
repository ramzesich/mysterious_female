"""Bumbot's feather toy on its shelf on deck 4 (the user, 2026-12-02: "Place the handle horizontally on the shelf, and the
cord with the feathers hanging down from the end of the shelf"), made from its approved close-up's own pixels
(`assets/source/closeups/feather.png`, from the user's photo of his toy): the stick sampled along its axis and laid flat,
two rows (each the commonest colour of its half of the stick along its length); the cord a 1 px line in the cord's
black from the tip over the shelf's end, hanging `DROP` px; the end cap, bell and feathers the close-up's own shrunk by
the stick's factor (each px its box's commonest colour); a grey ring (the close-up's darkest feather grey) round the stick
and the feathers, not round the cord (the pale stick and white feathers were lost on the cream wall; ringed, the cord
read 3 px thick). Writes `assets/source/things/feather-toy.png`; run `tools/build_things.py` after.
The picture hangs `HANG` px under the shelf's top: the item's `hang` in `tools/population.py`."""
from collections import Counter
from pathlib import Path
import numpy as np
from PIL import Image
from build_things import majority_shrink, outlined

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "assets/source/closeups/feather.png"
OUT = ROOT / "assets/source/things/feather-toy.png"
L = 24                                   # the stick's length on the shelf, px
DROP = 5                                 # the cord's hang over the shelf's end, px
TAIL, TIP = (2.5, 101.5), (44.0, 5.0)    # the stick's axis in the close-up, tail to tip (before the knot)
GROUP = (63, 42, 104, 107)               # the cap, bell and feathers in the close-up
CORD_X = 67                              # the cap's middle in the close-up
CORD = (24, 20, 21, 255)                 # the cord's black
RING = "797575"


def build():
    cu = Image.open(SRC).convert("RGBA")
    a = np.array(cu)
    p0, p1 = np.array(TAIL), np.array(TIP)
    d = (p1 - p0) / np.linalg.norm(p1 - p0); n = np.array([-d[1], d[0]])
    length = int(np.linalg.norm(p1 - p0))
    strip = np.zeros((7, length, 4), np.uint8)
    for t in range(length):
        for u in range(-3, 4):
            x, y = p0 + d * t + n * u
            xi, yi = int(round(x)), int(round(y))
            if 0 <= xi < a.shape[1] and 0 <= yi < a.shape[0] and a[yi, xi, 3] and a[yi, xi, :3].mean() <= 200:
                strip[u + 3, t] = a[yi, xi]
    rows = [r for r in range(7) if (strip[r, :, 3] > 0).mean() > 0.6]
    body = strip[rows[0]:rows[-1] + 1]
    half = len(body) // 2
    stick = Image.new("RGBA", (L, 2), (0, 0, 0, 0))
    for i in range(L):
        t0, t1 = int(i * length / L), max(int(i * length / L) + 1, int((i + 1) * length / L))
        for row, rs in ((0, range(0, half)), (1, range(half, len(body)))):
            c = Counter(tuple(body[r, t]) for r in rs for t in range(t0, t1) if body[r, t, 3])
            if c: stick.putpixel((i, row), c.most_common(1)[0][0])
    k = L / length
    grp = cu.crop(GROUP); grp = grp.crop(grp.getbbox())
    gw, gh = max(1, round(grp.width * k)), max(1, round(grp.height * k))
    group = majority_shrink(grp, gw, gh)
    pic = Image.new("RGBA", (L + 3 + gw, 2 + 1 + DROP + gh + 2), (0, 0, 0, 0))
    pic.alpha_composite(stick, (0, 0))
    cx = L + 1
    pic.putpixel((L, 0), CORD); pic.putpixel((cx, 1), CORD)
    for y in range(2, 2 + DROP): pic.putpixel((cx, y), CORD)
    pic.alpha_composite(group, (cx - max(0, round((CORD_X - GROUP[0]) * k)), 2 + DROP))
    pic = pic.crop(pic.getbbox())
    # the ring round the stick and the feathers, not round the cord, cap and bell
    px = np.array(pic).astype(int)
    dark = (px[..., 3] > 0) & (px[..., :3].mean(2) < 75) & ((px[..., :3].max(2) - px[..., :3].min(2)) < 14)
    rest = px.copy(); rest[dark] = 0
    ring = outlined(Image.fromarray(rest.astype(np.uint8)), RING)
    out = Image.new("RGBA", ring.size, (0, 0, 0, 0)); out.alpha_composite(ring); out.alpha_composite(pic, (1, 1))
    o = np.array(out).astype(int)
    src = np.zeros(o.shape[:2], bool); src[1:-1, 1:-1] = px[..., 3] > 0
    restm = np.zeros(o.shape[:2], bool); restm[1:-1, 1:-1] = rest[..., 3] > 0
    near = np.zeros_like(restm)
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)): near |= np.roll(np.roll(restm, dy, 0), dx, 1)
    o[(~src) & (~near)] = 0
    Image.fromarray(o.astype(np.uint8)).save(OUT)
    print(f"{OUT.name}: {out.width}x{out.height}; the stick on rows 1 and 2, the shelf's top at row 3: hang {out.height - 3}")


if __name__ == "__main__":
    build()
