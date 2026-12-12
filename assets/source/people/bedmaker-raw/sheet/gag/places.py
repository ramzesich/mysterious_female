"""10F's gag at the other places along the sheet: the approved place's lump and heap (`start-136.png`, `end-136.png`, the
redraws kept only where they differ from their roughs) moved along to `P`, over the same roughs at `P` (`gag_rough.py`),
so the start is still the loop's frame 15 to the pixel round the lump and the end still has her own sit and the
bedmaker's own frame. Writes `start-<P>.png`, `end-<P>.png`, `drape-start-<P>.png`.

    python assets/source/people/bedmaker-raw/sheet/gag/places.py 108 164 190
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from gag_rough import start, end, drape, her   # noqa: E402

BASE = 136


def moved(done, rough_done, rough_new, dx, keep_out=None):
    """`rough_new` with the pixels where `done` differs from `rough_done`, moved `dx` px along."""
    a, r, n = (np.array(i.convert("RGBA")).astype(int) for i in (done, rough_done, rough_new))
    diff = np.abs(a - r).sum(-1) > 0
    if keep_out is not None:
        diff &= ~keep_out
    out = n.copy()
    ys, xs = np.nonzero(diff)
    xs2 = xs + dx
    ok = (xs2 >= 0) & (xs2 < out.shape[1])
    out[ys[ok], xs2[ok]] = a[ys[ok], xs[ok]]
    return Image.fromarray(out.astype("uint8"))


if __name__ == "__main__":
    s0 = Image.open(HERE / f"start-{BASE}.png")
    e0 = Image.open(HERE / f"end-{BASE}.png")
    for P in map(int, sys.argv[1:]):
        dx = P - BASE
        moved(s0, start(BASE), start(P), dx).save(HERE / f"start-{P}.png")
        # (the end: the heap moved, her own sit and the bedmaker's own frame as the rough at P lays them)
        her_px = np.zeros((112, 256), bool)
        sit = np.array(her("dazed-sit-plain", 1))[..., 3] > 0
        sx = BASE - 40 - 42
        her_px[100 - 84:100, sx:sx + 84] = sit
        e = moved(e0, end(BASE), end(P), dx, keep_out=her_px)
        e.alpha_composite(her("dazed-sit-plain", 1), (P - 40 - 42, 100 - 84))
        e.save(HERE / f"end-{P}.png")
        drape(P).save(HERE / f"drape-start-{P}.png")
        print("wrote", P)
