"""Deck 7's Tradewinds (172 to 186 m) made again after the Norwegian Sun's own shops (the user, 2026-12-18: 7F, "but let's give the wood a lighter tone"): cherry wood
pillars, built-in cabinets glowing with perfume, bottles, gifts and handbags, emerald panels hung with clothes, the black board over the till. Its back as one picture, 672 x 128,
into assets/ship/tradewinds/ with tradewinds.json (src/world/roompicture.js), as the Internet Cafe's (tools/build_cafe6.py). What stands in the shop stands before it, the map's.
From three generated pieces in assets/source/tradewinds/tries/ (its README has the jobs).

    python tools/build_tradewinds.py, then tools/build_ship_map.py"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from build_atrium import washed

ROOT = Path(__file__).resolve().parent.parent
SRC, OUT = ROOT / "assets/source/tradewinds", ROOT / "assets/ship/tradewinds"
sys.path.insert(0, str(SRC))
import roughs                                                                       # noqa: E402

W, H, WASH = 672, 128, 0.20
CUTS = ((0, 0, 230), (208, 230, 422), (416, 422, 672))      # each piece: where it was cut from, its columns from and to: joined past the pillars at 224 and 416
GOODS = ((8, 18, 107, 81), (118, 18, 219, 81), (230, 18, 251, 81), (422, 18, 443, 81), (454, 18, 555, 81), (566, 18, 665, 81), (269, 21, 404, 51))   # what is not wood


PILLARS = (2, 112, 224, 256, 416, 448, 560, 670)


def panelled(a, src):
    """Each bay's lower wall by rule (the user: the panels, laid along the whole wall, were cut by the pillars, slivers beside them): whole panels, 5 px apart, centred
    between its own two pillars, out of the drawn ones (`src`, the first piece: panels at columns 37 and 71, 29 wide, the stile between them 66 to 70)."""
    for p, q in zip(PILLARS, PILLARS[1:]):
        x0, w = p + 6, q - p - 11                           # the bay
        n = max(1, round(w / 32))
        left = w - 5 * (n + 1)
        cols = []
        for k in range(n):
            pw = left // n + (1 if k in (range(n)[(n - left % n) // 2:(n + left % n) // 2] if (n - left % n) % 2 == 0 else range(left % n)) else 0)
            at = (37, 71)[k % 2]
            cols += list(range(66, 71)) + [at + i if i < 4 else at + 29 - (pw - i) if i >= pw - 4 else at + 4 + (i - 4) % 21 for i in range(pw)]
        cols += list(range(66, 71))
        assert len(cols) == w, (len(cols), w)
        a[84:124, x0:x0 + w] = src[84:124, cols]


def pillars(a, src):
    """One pillar eight times (`src`, the middle piece: the one at its column 240, lit on one edge, its cap and its foot)."""
    for c in PILLARS:
        for r, y0, y1 in ((5, 14, 124), (7, 14, 18), (7, 119, 124)):
            for dx in range(-r, r + 1):
                if 0 <= c + dx < W:
                    a[y0:y1, c + dx] = src[y0:y1, 240 + dx]


def room():
    a = np.zeros((H, W, 3))
    wood = np.ones((H, W), bool)
    wood[:14] = False
    for x0, y0, x1, y1 in GOODS:
        wood[y0:y1, x0:x1] = False
    first, pieces = None, []
    for n, (at, x0, x1) in enumerate(CUTS):
        p = np.array(Image.open(SRC / f"tries/{n}-s3.png").convert("RGB")).astype(float)
        a[:, x0:x1] = p[:, x0 - at:x1 - at]
        # One wood: each piece's panels brought to the first piece's, the lightest.
        z = wood.copy()
        z[:, :x0] = z[:, x1:] = False
        mean = a[84:118, x0:x1].reshape(-1, 3).mean(0)
        first = mean if first is None else first
        a[z] *= first / mean
        pieces.append(p * first / mean)
    panelled(a, pieces[0])
    pillars(a, pieces[1])
    # One ceiling and one foot the whole way: the last piece's (its lights every 42 px), the first's.
    p = np.array(Image.open(SRC / "tries/2-s3.png").convert("RGB")).astype(float)
    for x in range(W):
        a[:14, x] = p[:14, 4 + (x - 420) % 42]
        a[124:, x] = a[123, x]
    im = Image.fromarray(a.clip(0, 255).round().astype(np.uint8))
    d = ImageDraw.Draw(im)
    roughs.board(d, 336, True)                              # (words by rule: a generator smears them)
    for t, m in (("PERFUME", 57), ("HANDBAGS", 615)):       # (the cabinets' white headers)
        roughs.word(d, m - roughs.width(t, roughs.S, 3) // 2, 21, t, roughs.S, (96, 52, 38), 3)
    return im


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    washed(room().convert("RGBA"), WASH).save(OUT / "room.png")
    json.dump(dict(width=W, height=H, wash=WASH, panes=[]), open(OUT / "tradewinds.json", "w"))
    print("wrote assets/ship/tradewinds/room.png, tradewinds.json")
