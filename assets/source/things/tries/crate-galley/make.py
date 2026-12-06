"""The galley's crate (`sec_crate_galley`, the secrets' refinement 19; the user, 2026-12-06: "B", 20 x 17 by the
mock-ups, "2, 18", "Let's draw a tangerine on its side, in the center", "B"): try 2 (`try2-style.png`, Pro Flash with
the galley's flour sacks as its style) cut to what is drawn, a small tangerine painted on its planks by pixels (flat,
15% into the wood). Writes `assets/ship/crate-galley.png`, loaded by the BootScene as `crate-galley`."""
from pathlib import Path

from PIL import Image

HERE = Path(__file__).parent
OUT = HERE.parents[3] / "ship" / "crate-galley.png"
P = dict(o=(0xfb, 0x6b, 0x1d), O=(0xea, 0x4f, 0x36), l=(0x23, 0x90, 0x63), L=(0x16, 0x5a, 0x4c))
PAINT = ['...lL..', '..ooo..', '.ooooo.', 'ooooooO', 'ooooooO', 'oooooOO', '.oOOOO.', '..OOO..']
MIX = 0.15

im = Image.open(HERE / "try2-style.png").convert("RGBA")
im = im.crop(im.getbbox())
px = im.load()
x0, y0 = (im.width - len(PAINT[0])) // 2, (im.height - len(PAINT)) // 2 + 1
for y, row in enumerate(PAINT):
    for x, ch in enumerate(row):
        if ch in P:
            wood, c = px[x0 + x, y0 + y], P[ch]
            px[x0 + x, y0 + y] = tuple(round(c[i] + (wood[i] - c[i]) * MIX) for i in range(3)) + (255,)
im.save(OUT)
print(OUT, im.size)
