"""What PixelLab is sent: the fitter's side view on an 80 px canvas (feet on row 71) and on 96 (row 91, his jump); the bulge
drawn by rule in the atrium walk's own picture without its rail (docs/part-11-round-3/deck7/pt4-*.png), 96 x 64, the floor on 48."""
import math
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
DECK = HERE.parents[3] / "docs/part-11-round-3/deck7"
OUT = HERE / "inputs"
st = Image.open(HERE.parent / "fitter/stand.png").convert("RGBA")
for n, size, foot in (("walk", 80, 71), ("jump", 96, 91)):
    o = Image.new("RGBA", (size, size))
    o.alpha_composite(st, (size // 2 - 31, foot + 1 - 63))
    o.save(OUT / f"{n}.png")
base, wh, bl = (np.asarray(Image.open(DECK / f"pt4-{k}.png").convert("RGB")).astype(float) for k in ("base", "white", "black"))
thru = (wh - bl) / 255
bare = np.where(thru > 0.4, (base - bl) / np.maximum(thru, 0.01), np.nan)
x0, y0 = 98, 136 - 48
c = np.full((64, 96, 3), (0xf1, 0xe8, 0xcf), float)
c[:56] = bare[y0:y0 + 56, x0:x0 + 96]
# (under the rail's bars: the row's own colour)
for y in range(64):
    row = c[y]
    ok = ~np.isnan(row[:, 0])
    med = np.median(row[ok], axis=0) if ok.any() else np.array([0xf1, 0xe8, 0xcf])
    row[~ok] = med
place = Image.fromarray(c.clip(0, 255).round().astype("uint8"))
place.save(OUT / "place.png")
print([place.getpixel((10, y)) for y in range(44, 60)], place.getpixel((10, 20)))

CARPET, LIT, DARK, DOT = (72, 74, 119), (98, 104, 160), (50, 51, 83), (143, 211, 255)
o = place.copy()
d = o.load()
for x in range(96):
    d[x, 48] = d[x, 50] = CARPET
W, H, M = 56, 16, 48
for i in range(-W // 2, W // 2 + 1):
    u = round(H * (0.5 + 0.5 * math.cos(math.pi * 2 * i / W)) ** 0.85)
    for y in range(48 - u, 51):
        k = y - (48 - u)
        col = LIT if k == 0 or k < 3 and -14 < i < 2 else DARK if i > 10 and k > 1 else CARPET
        if k in (2, 7, 12) and (i + (k // 5) * 2) % 5 < 2:
            col = DOT
        d[M + i, y] = col
o.save(OUT / "bulge.png")
o.resize((768, 512), 0).save(DECK / "pt4-bulge-in.png")
