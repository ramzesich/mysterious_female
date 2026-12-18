"""Tradewinds' things cut out of their green (props.py's two sheets redrawn: tries/props-a-s3.png, props-b-s3.png), the green's tint taken off their edges, the jewellery case's glass
made warm again and its slanted top taken off (no fake depth), into assets/source/ship/tw-<name>/frame_0.png for tools/build_ship_art.py, in their own colours.
    python assets/source/tradewinds/cut.py, then tools/build_ship_art.py and tools/build_ship_map.py"""
from pathlib import Path
import numpy as np
from PIL import Image
HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "ship"
# name: (sheet, its columns there, the first row kept)
CUTS = dict(perfume=("a", 2, 62, 0), tees=("a", 64, 143, 0), mannequin=("a", 146, 175, 0), crates=("a", 183, 217, 0), glasses=("a", 224, 250, 0),
            checkout=("b", 3, 104, 0), showcase=("b", 106, 177, 18), luggage=("b", 183, 223, 0), hats=("b", 224, 252, 0))
def near(m):                                                    # the pixels beside a mask's, four ways
    n = np.zeros_like(m); n[1:] |= m[:-1]; n[:-1] |= m[1:]; n[:, 1:] |= m[:, :-1]; n[:, :-1] |= m[:, 1:]; return n
def cut(name):
    s, x0, x1, top = CUTS[name]
    a = np.array(Image.open(HERE / f"tries/props-{s}-s3.png").convert("RGB")).astype(int)
    if name == "luggage":                                       # the small case's handle: its second post, thin and lost in the green, the first one's twin
        a[24:33, 215], a[24:33, 216] = a[24:33, 210], a[24:33, 209]
    keep = np.zeros(a.shape[:2], bool)
    if name == "tees":                                          # the green stack, the ground's own colour nearly: kept whole, turned turquoise
        z = np.zeros_like(keep); z[20:34, 71:87] = True
        keep = z & (np.abs(a - np.median(a[:, :2].reshape(-1, 3), axis=0)).sum(-1) > 45)
        hole = np.zeros_like(keep); hole[22:33, 72:86] = True; hole &= ~keep; a[hole] = (28, 118, 72); keep |= hole        # (its shadows, the ground's green)
        r, g_, b = (a[..., k] for k in range(3)); hue = keep & (g_ > r + 8) & (g_ > b + 8)
        a[..., 2] = np.where(hue, b + (g_ - b) * 3 // 4, b); a[..., 1] = np.where(hue, g_ * 23 // 25, g_)
    a, keep = a[:, x0:x1], keep[:, x0:x1]
    g = np.median(a[:, :2].reshape(-1, 3), axis=0)
    gone = (np.abs(a - g).sum(-1) < 60) & ~keep
    gone[:top] = True
    gone[60:] = True                                            # (the sheet's foot, under the floor line)
    green = lambda p: (p[..., 1] > p[..., 0] + 14) & (p[..., 1] > p[..., 2] + 14)
    if name == "showcase":                                      # its glass: the green light through it made the case's own warm one
        z = green(a) & ~gone; z[48 - 8:] = False
        L = a.sum(-1, keepdims=True) / 3
        w = np.concatenate([L * 1.42, L * 1.30, L * 1.02], -1).clip(0, (255, 244, 210))
        a = np.where(z[..., None], w, a).astype(int)
    for _ in range(2):                                          # the edges: what is mostly ground goes, the rest loses its green
        e = near(gone) & ~gone & green(a) & ~keep
        gone |= e & (np.abs(a - g).sum(-1) < 150)
        e &= ~gone
        a[..., 1] = np.where(e, np.maximum(a[..., 0], a[..., 2]), a[..., 1])
    o = np.dstack([a, np.where(gone, 0, 255)]).astype(np.uint8); o[gone] = 0
    im = Image.fromarray(o, "RGBA")
    return im.crop(im.getbbox())
if __name__ == "__main__":
    for n in CUTS:
        d = OUT / f"tw-{n}"; d.mkdir(exist_ok=True); im = cut(n); im.save(d / "frame_0.png"); print(n, im.size)
