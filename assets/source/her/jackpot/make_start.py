"""Her pull at the jackpot machine's lever (deck 7, the casino; the secrets' refinement 16, the user, 2026-12-06: "the
lever has to be on the side of the machine, she has to stand close to it, pull it"): the start picture for her clip.
The game's own picture of the spot (`spot-bare.png`: her hidden; `spot-her.png`: her standing 44 px aft of the
jackpot pair's middle, facing forward, the machine's lever 18 px ahead of her middle; the camera's view at x 7589, y 971.5,
the pair's middle at x 7829), its old lever (dark on the dark wall) painted out with the wall above it and the new one
laid in at rest (tools/build_jackpot.py's `lever`, washed as the pair), cut to the 128 x 128 `BOX` (the floor on row 112, the lever's knob on column 72); a green
copy of it (lightness kept, so the shapes stay) with her laid over it in her own colours, for cutting her out by colour."""
import sys
from pathlib import Path
import numpy as np
from scipy import ndimage
from PIL import Image

HERE = Path(__file__).parent
BOX = (194, 52, 322, 180)
PAIR = (212, 103)            # the pair's picture's top left in the shots (its middle at x 240 of the view)
sys.path.insert(0, str(HERE.parents[3] / "tools"))
import build_jackpot as J


def relever(img):
    """The old lever painted out (each column's wall from the row over it), the new one laid in at rest."""
    img = img.convert("RGBA")
    x0, y0, x1, y1 = J.OLD_LEVER
    px = img.load()
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            px[PAIR[0] + x, PAIR[1] + y] = px[PAIR[0] + x, PAIR[1] + y0 - 1]
    img.alpha_composite(J.wash(J.lever(0)), PAIR)
    return img.convert("RGB")


def green(img):
    a = np.asarray(img.convert("RGB")).astype(int)
    l = (a[..., 0] * 299 + a[..., 1] * 587 + a[..., 2] * 114) // 1000
    return Image.fromarray(np.stack([l * 30 // 255, 60 + l * 195 // 255, l * 30 // 255], -1).astype(np.uint8))


if __name__ == "__main__":
    bare = Image.open(HERE / "spot-bare.png").convert("RGB")
    her = Image.open(HERE / "spot-her.png").convert("RGB")
    d0 = (np.abs(np.asarray(bare).astype(int) - np.asarray(her).astype(int)).sum(2) > 0)
    sheet = np.asarray(Image.open(HERE.parents[2] / "sprites" / "her.png").convert("RGBA"))
    hc = {tuple(c) for c in sheet[sheet[..., 3] > 0][:, :3].tolist()}
    H = np.asarray(her)
    mine = np.array([[tuple(c) in hc for c in row] for row in H.tolist()])
    d = (np.abs(np.asarray(bare).astype(int) - H.astype(int)).sum(2) > 0) & mine
    lab, n = ndimage.label(d, np.ones((3, 3)))
    d = lab == 1 + int(np.argmax(ndimage.sum(d, lab, range(1, n + 1))))
    mask = Image.fromarray((d * 255).astype(np.uint8))
    bare, her = relever(bare), relever(her)
    place = bare.crop(BOX); place.save(HERE / "set.png")
    g = green(place); g.save(HERE / "set-green.png")
    h = her.crop(BOX); m = mask.crop(BOX)
    start = place.copy(); start.paste(h, (0, 0), m); start.save(HERE / "start.png")
    gs = g.copy(); gs.paste(h, (0, 0), m); gs.save(HERE / "start-green.png")
    ys, xs = np.nonzero(np.asarray(m))
    print("her rows", ys.min(), ys.max(), "cols", xs.min(), xs.max())
