"""10F's gag: its two pinned pictures made from the redraws (`tries/start-<P>-s4.png`, `tries/end-<P>-s4.png`), keeping
the redraw only where the rough drew something new (the lump, the heap) and the rough's own pixels everywhere else, so
that the start is the loop's frame 15 to the pixel round the lump and the end has the bedmaker's own standing frame and
Bumbusik's own dizzy sit (the hand-over into and out of the clip). Writes `start-<P>.png`, `end-<P>.png`.

    python assets/source/people/bedmaker-raw/sheet/gag/pins.py [P]
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from gag_rough import start, end, set_, W, H   # noqa: E402

WHITE = np.array([246, 246, 240])


def keep_new(rough, tried, region):
    """The rough's pixels, the redraw's inside `region` (a bool mask) where the redraw is not the set's green."""
    r, t = np.array(rough.convert("RGBA")), np.array(tried.convert("RGBA"))
    tr, tg, tb = (t[..., i].astype(int) for i in range(3))
    green = (tg > tr + 40) & (tg > tb + 40)
    floor = np.zeros(green.shape, bool)
    floor[100:, :] = True
    take = region & ~green & ~floor
    out = r.copy()
    out[take] = t[take]
    # (inside the region, where the redraw is green, the set's green: the rough's white there is gone)
    clear = region & green
    out[clear] = np.array(set_())[clear]
    return Image.fromarray(out)


def region_of(rough, grow):
    """Where the rough drew its new shape: its pure white and its edge grey, grown by `grow` px."""
    a = np.array(rough.convert("RGB")).astype(int)
    new = (np.abs(a - WHITE).sum(-1) < 4) | (np.abs(a - np.array([170, 178, 190])).sum(-1) < 4)
    m = Image.fromarray((new * 255).astype("uint8")).filter(ImageFilter.MaxFilter(2 * grow + 1))
    return np.array(m) > 0


if __name__ == "__main__":
    P = int(sys.argv[1]) if len(sys.argv) > 1 else 136
    rs, re = start(P), end(P)
    # (the start: the lump's own region only, the loop's flat sheet left as the loop drew it)
    lump = region_of(rs, 4)
    lump[:, :P - 30] = False
    lump[:, P + 30:] = False
    keep_new(rs, Image.open(HERE / "tries" / f"start-{P}-s4.png"), lump).save(HERE / f"start-{P}.png")
    heap = region_of(re, 4)
    heap[:, 200:] = False                      # (not the bedmaker's apron)
    out = keep_new(re, Image.open(HERE / "tries" / f"end-{P}-s4.png"), heap)
    # (Bumbusik's own sit laid again over the heap's edge, so her shoe is her own)
    from gag_rough import her
    out.alpha_composite(her("dazed-sit-plain", 1), (P - 40 - 42, 100 - 84))
    out.save(HERE / f"end-{P}.png")
    print("wrote", f"start-{P}.png", f"end-{P}.png")
