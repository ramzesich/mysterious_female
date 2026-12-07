"""Look D in the centred layout (2026-12-07): the pieces of look D's first redraw (tries/first-layout/D.png, the old layout:
the best drawn, softly lit), each group by its own shape, moved to its place (flat.PLACE), on the plain matte walls of the
redraw E (seed 6, the new layout). Writes D-composed.png and looks-D.png (3x: her and the pieces not in the picture laid in roughly)."""
from pathlib import Path

import numpy as np
from PIL import Image

import flat

H = Path(__file__).resolve().parent
NEW = dict(flat.PLACE)


def off(x):
    return -1000


def mask(group, place):
    """The rough's pixels of one group of pieces, drawn at `place`, a px round them too."""
    flat.PLACE.update({k: off for k in NEW})
    bare = np.array(flat.draw("D").im.convert("RGB")).astype(int)
    flat.PLACE[group] = place
    m = (np.array(flat.draw("D").im.convert("RGB")).astype(int) != bare).any(2)
    flat.PLACE.update(NEW)
    g = m.copy()
    g[1:] |= m[:-1]; g[:-1] |= m[1:]; g[:, 1:] |= m[:, :-1]; g[:, :-1] |= m[:, 1:]
    g[flat.F:] = False
    return m, g


def main():
    src = np.array(Image.open(H / "tries/first-layout/D.png").convert("RGB"))
    out = np.array(Image.open(H / "E.png").convert("RGB"))
    for group, f in NEW.items():
        m, g = mask(group, lambda x: x)
        # (Of the px round a piece, none that is only the old wall: its bare columns, its panels' joints, its boards.)
        wall = np.zeros_like(m)
        for c in (79, 82, 86, 144, 145, 146, 148, 175, 168):
            wall |= np.abs(src.astype(int) - src[:, c:c + 1].astype(int)).max(2) < 48
        ys, xs = np.nonzero((m | (g & ~wall)) & (np.arange(144) < flat.F)[:, None])
        nx = np.array([f(int(x)) for x in xs], int)
        ok = (nx >= 0) & (nx < 384)
        out[ys[ok], nx[ok]] = src[ys[ok], xs[ok]]
    im = Image.fromarray(out)
    im.save(H / "D-composed.png")
    im = im.convert("RGBA")
    flat.pieces(im)
    flat.her(im, *flat.HER)
    im.resize((1152, 432), 0).convert("RGB").save(H / "looks-D.png")


main()
