"""Deck 7's Art Gallery (130 to 150 m) decorated (the user, 2026-12-18: "Let's generate and decorate it properly. But don't give it the dark wood tone as in the photos"; 7N): a salon, sage plaster in white
mouldings over a white dado, large pictures in gold, silver and black frames under brass lamps, two lit niches. Its back as one picture, 960 x 128, into assets/ship/artgallery/ with
artgallery.json (src/world/roompicture.js), as Tradewinds' (tools/build_tradewinds.py). The easels, the dancer, the bronze, the benches and the two carriers stand before it, as they did.
From four generated pieces in assets/source/artgallery/tries/ (its README has the jobs): the pictures, their lamps, the plate and the niche cut out of them; the wall itself by rule in the first piece's
plaster and whites, so that its tone and its panels are one the whole way.

    python tools/build_artgallery.py, then tools/build_ship_map.py"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from build_atrium import washed

ROOT = Path(__file__).resolve().parent.parent
SRC, OUT = ROOT / "assets/source/artgallery", ROOT / "assets/ship/artgallery"
sys.path.insert(0, str(SRC))
import roughs                                                                       # noqa: E402

W, H, WASH = 960, 128, 0.20
STARTS = (0, 232, 448, 704)
PANELS = [(80, 157), (165, 239), (246, 320), (328, 391), (452, 508), (515, 532), (539, 613), (621, 695), (702, 776), (784, 884)]     # (over the dado; the first has the plate forward of it)
NICHES = (422, 922)
# What is cut out of the pieces: (piece, its box in the room).
CUTS = ((0, (6, 29, 74, 61)), (0, (176, 22, 230, 86)), (1, (249, 22, 318, 83)), (1, (337, 22, 385, 86)), (2, (541, 22, 612, 85)), (2, (633, 21, 685, 85)), (3, (705, 21, 774, 84)), (3, (789, 25, 882, 60)))
BARE = (((30, 80), (86, 146)), ((30, 80), (226, 252)), ((30, 80), (10, 56)), ((62, 84), (88, 176)))      # each piece's own bare plaster, rows and columns
LIGHT, SHADE, DEEP = (250, 248, 242), (206, 202, 192), (176, 172, 162)


def piece(n):
    return np.array(Image.open(SRC / f"tries/{n}-s3.png").convert("RGB")).astype(float)


def spread(tile, h, w):
    """A patch over h x w, mirrored at each join."""
    row = np.concatenate([tile, tile[:, ::-1]], 1)
    t = np.concatenate([row, row[::-1]], 0)
    return np.tile(t, (h // t.shape[0] + 1, w // t.shape[1] + 1, 1))[:h, :w]


def room():
    p = [piece(n) for n in range(4)]
    a = np.zeros((H, W, 3))
    plaster = p[0][30:80, 86:146]
    inside = spread(plaster, H, W)
    outside = inside - plaster.reshape(-1, 3).mean(0) + p[0][64:88, 4:76].reshape(-1, 3).mean(0)
    a[:] = outside
    dado = p[0][104:114, 86:146]
    a[91:] = spread(dado, H - 91, W)
    for x in range(W):
        a[:16, x] = p[0][:16, 80 + x % 40]                          # one ceiling, a light every 40 px
    d_ = lambda y, c: a.__setitem__((slice(y, y + 1), slice(None)), c)
    for y, c in ((91, LIGHT), (92, LIGHT), (93, LIGHT), (94, SHADE), (95, DEEP), (120, SHADE), (121, LIGHT), (122, LIGHT)):
        d_(y, c)
    a[123:] = a[123:] * 0.4 + np.array(LIGHT) * 0.6

    def frame(x0, y0, x1, y1, fill=None):
        """A raised moulding: two lit px, a shaded one inside and under it."""
        if fill is not None:
            a[y0:y1 + 1, x0:x1 + 1] = fill[y0:y1 + 1, x0:x1 + 1]
        for k, c in ((0, LIGHT), (1, LIGHT if fill is not None else SHADE)):
            a[y0 + k, x0 + k:x1 + 1 - k] = a[y1 - k, x0 + k:x1 + 1 - k] = c
            a[y0 + k:y1 + 1 - k, x0 + k] = a[y0 + k:y1 + 1 - k, x1 - k] = c
        if fill is not None:
            a[y0 + 2, x0 + 2:x1 - 1] *= 0.8
            a[y0 + 2:y1 - 1, x0 + 2] = inside[y0 + 2:y1 - 1, x0 + 2] * 0.8
            a[y1 + 1, x0 + 1:x1 + 1] *= 0.86
        else:
            a[y1 + 1, x0 + 1:x1 + 2] = DEEP
    for x0, x1 in PANELS:
        frame(x0, 19, x1, 88, inside)
    for x0, x1 in [(6, 72)] + PANELS:
        frame(x0, 99, x1, 116)
    # The pictures: what differs from the plaster round them, their shadows with them.
    for n, (x0, y0, x1, y1) in CUTS:
        q = p[n][y0:y1, x0 - STARTS[n]:x1 - STARTS[n]]
        bare = p[0][64:88, 4:76] if x0 < 80 else p[n][slice(*BARE[n][0]), slice(*BARE[n][1])]
        ground = np.median(bare.reshape(-1, 3), axis=0)
        m = np.abs(q - ground).sum(-1) > 34
        keep = np.zeros_like(m)                                     # only what hangs together: its pieces of 60 px and more
        seen = ~m
        for sy in range(m.shape[0]):
            for sx in range(m.shape[1]):
                if seen[sy, sx]:
                    continue
                todo, comp = [(sy, sx)], []
                seen[sy, sx] = True
                while todo:
                    y, x = todo.pop()
                    comp.append((y, x))
                    for yy, xx in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
                        if 0 <= yy < m.shape[0] and 0 <= xx < m.shape[1] and not seen[yy, xx]:
                            seen[yy, xx] = True
                            todo.append((yy, xx))
                if len(comp) >= 60:
                    ys, xs = zip(*comp)
                    keep[ys, xs] = True
        # (What a frame encloses is its picture: only the ground reached from the box's edge is left out, past gaps of 2 px.)
        solid = keep.copy()
        for _ in range(2):
            z = np.pad(solid, 1)
            solid |= (z[1:-1, :-2] & z[1:-1, 2:]) | (z[:-2, 1:-1] & z[2:, 1:-1])
        free = np.zeros_like(solid)
        todo = [(y, x) for y in range(m.shape[0]) for x in range(m.shape[1]) if (y in (0, m.shape[0] - 1) or x in (0, m.shape[1] - 1)) and not solid[y, x]]
        while todo:
            y, x = todo.pop()
            if free[y, x]:
                continue
            free[y, x] = True
            todo += [(yy, xx) for yy, xx in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)) if 0 <= yy < m.shape[0] and 0 <= xx < m.shape[1] and not solid[yy, xx] and not free[yy, xx]]
        keep = ~free
        a[y0:y1, x0:x1][keep] = q[keep]
    # The niches, both the second piece's.
    s = Image.new("L", (55, 105), 0)
    d = ImageDraw.Draw(s)
    d.rectangle((0, 28, 54, 104), fill=255)
    d.pieslice((0, 0, 54, 54), 180, 360, fill=255)
    s = np.array(s) > 0
    n = p[1][16:121, 422 - 27 - 232:422 + 28 - 232].copy()
    n[:, 28:] = n[:, 26::-1]                                        # (one half twice: a speck on the other)
    n[92:, 5:50] = n[88:92, 5:50].mean(0)                           # (its light down to its foot: it ended on a step)
    for m in NICHES:
        a[16:121, m - 27:m + 28][s] = n[s]
    im = Image.fromarray(a.clip(0, 255).round().astype(np.uint8))
    d = ImageDraw.Draw(im)
    for t, g, y in (("ART", 3, 36), ("GALLERY", 2, 47)):            # (by rule: a generator smears words)
        roughs.word(d, 40 - roughs.width(t, g) // 2, y, t, (52, 50, 60), g)
    return im


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    washed(room().convert("RGBA"), WASH).save(OUT / "room.png")
    json.dump(dict(width=W, height=H, wash=WASH, panes=[]), open(OUT / "artgallery.json", "w"))
    print("wrote assets/ship/artgallery/room.png, artgallery.json")
