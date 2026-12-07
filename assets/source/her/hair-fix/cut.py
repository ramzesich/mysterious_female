"""Her hair fixed at a mirror (the user, 2026-12-07: "let's just regenerate a smooth hair-fixing animation, and use it with the
mirrors in the game"): the take used (raw/a, its frames 1 to 19; 0 and 20 are her stand), cut out of the green by its colour, on
her palette; the lines the generator drew on her skirt taken out. 96 px frames, her feet on row 89, her middle on column 48: 0..18."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

H = Path(__file__).resolve().parent
sys.path.insert(0, str(H.parents[3] / "tools"))
from palettize import palettize, blouse_grey  # noqa: E402

TAKE = sys.argv[1] if len(sys.argv) > 1 else "a"
NAVY, INK = (0x32, 0x33, 0x53), (0x2e, 0x22, 0x2f)

for n in range(19):
    a = np.array(Image.open(H / "raw" / TAKE / f"{n + 1}.png").convert("RGBA"))
    r, g, b = (a[..., c].astype(int) for c in range(3))
    a[g - np.maximum(r, b) > 40] = 0
    lab, k = ndimage.label(a[..., 3] > 0, np.ones((3, 3)))
    size = ndimage.sum(a[..., 3] > 0, lab, range(1, k + 1))
    a[lab != int(np.argmax(size)) + 1] = 0
    a = np.array(blouse_grey(palettize(Image.fromarray(a))))
    # Her skirt: an ink pixel with navy on three of its sides or more, or between two navy ones on its row, is a line on it.
    for _ in range(4):
        navy = (a[..., :3] == NAVY).all(2) & (a[..., 3] > 0)
        ink = (a[..., :3] == INK).all(2) & (a[..., 3] > 0)
        sides = sum(np.roll(navy, s, ax).astype(int) for s, ax in ((1, 0), (-1, 0), (1, 1), (-1, 1)))
        fill = ink & ((sides >= 3) | (np.roll(navy, 1, 1) & np.roll(navy, -1, 1)))
        fill[:56] = False
        fill[76:] = False
        a[fill, :3] = NAVY
    Image.fromarray(a).save(H / f"{n}.png")
