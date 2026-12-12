"""10F's gag cut out of its green set: `tries/gag<P>-<seed>/` to `clips/gag-<P>/<i>.png` (to the place's last frame, 256 x 112, the loop's
canvas laid at column 64: the bedmaker's middle at 224, her feet and Bumbusik's on row 99). The set's green and floor band
cleared, its green fringe taken back to grey (as `../cut.py`); from the frame she has let go (`LET_GO`) the bedmaker's own
standing frame is laid back over hers (the end picture's, columns from 186), so that she hands back to the game's own
frame to the pixel. The drapes (`drape-<P>`) too.

    python assets/source/people/bedmaker-raw/sheet/gag/gag_cut.py
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from cut import cut   # noqa: E402  (the loop's own: green, floor band, fringe)

BEDMAKER_FROM = 186
# The four places along the sheet (her middle's column on the canvas): the frame the bedmaker has let go by, and the gag's
# last frame, the last she is wholly under the sheet (the user, 2026-12-12: "Make her respawn at the end of the
# sheet-wearing phase"; the pull-off and the sit after it are not used).
# (A fourth at 190, 0.8 m from the doorway, was dropped, the user, 2026-12-12: there the sheet is still in the bedmaker's
# hands at her waist and cut through Bumbusik's head, and the layering jumped. The catch ends about 1 m from the doorway:
# nearer it she passes in front of the held end, the sheet falling behind her. Its tries are kept, unused.)
PLACES = {108: (9, 17), 136: (8, 16), 164: (3, 15)}


def drape(P, seed="s7"):
    """The drape (the sheet falling over her, from the loop's frame 12 to the gag's first): `tries/drape<P>-<seed>/` to
    `clips/drape-<P>/<i>.png`, frames 1 to 7 (0 is the loop's frame 12 with her own frame, 8 the gag's frame 0)."""
    src, out = HERE / "tries" / f"drape{P}-{seed}", HERE / "clips" / f"drape-{P}"
    out.mkdir(parents=True, exist_ok=True)
    for i in range(1, 8):
        cut(Image.open(src / f"{i}.png")).save(out / f"{i}.png")


def despeck(a, least=12):
    """Loose bits of the generator's under `least` px taken out (white specks of the sheet left on the floor by the
    bedmaker's feet at place 190): nothing of the ghost or the sheet is that small."""
    lab, n = ndimage.label(a[..., 3] > 0, structure=np.ones((3, 3)))
    sizes = ndimage.sum(np.ones(lab.shape), lab, range(1, n + 1))
    for k, size in enumerate(sizes, 1):
        if size < least:
            a[lab == k, 3] = 0
    return a


if __name__ == "__main__":
    for P, (let_go, last) in PLACES.items():
        drape(P)
        src, out = HERE / "tries" / f"gag{P}-s19", HERE / "clips" / f"gag-{P}"
        out.mkdir(parents=True, exist_ok=True)
        for old in out.glob("*.png"):
            old.unlink()
        keep = np.array(cut(Image.open(HERE / f"end-{P}.png")))
        for i in range(last + 1):
            a = np.array(cut(Image.open(src / f"{i}.png")))
            a = despeck(a)
            if i >= let_go:
                # (her own frame laid back over the columns from 186; of the clip only the ghost and the sheet it drags,
                # its largest piece: a clump of the dropped end at her feet, cut by that column, read as nothing at 190)
                a[:, BEDMAKER_FROM:] = keep[:, BEDMAKER_FROM:]
                m = a[..., 3] > 0
                m[:, BEDMAKER_FROM:] = False
                lab, n = ndimage.label(m, structure=np.ones((3, 3)))
                if n > 1:
                    sizes = ndimage.sum(np.ones(lab.shape), lab, range(1, n + 1))
                    a[(lab > 0) & (lab != 1 + int(np.argmax(sizes))), 3] = 0
            Image.fromarray(a).save(out / f"{i}.png")
        print("wrote", out, last + 1, "frames")
