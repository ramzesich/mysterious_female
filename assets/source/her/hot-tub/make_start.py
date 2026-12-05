"""Her soak in deck 11's hot tub (the secrets' refinement 15, the user, 2026-12-05): the start picture for her clips. The
game's own picture of the spot after near-catch 5 (`spot-bare.png`: her hidden; `spot-her.png`: her standing at the foot
of the tub's steps, x 6826, facing aft; the camera's view at x 6566, y 395.5), and `spot-her-left.png`, the same facing
forward, for where her way out ends since she walks down the steps facing them, the user, 2026-12-05), cut to the 128 x
128 `BOX` (the floor on
row 112, the tub's middle on column 72); a green copy of it (lightness kept, so the shapes stay) with her laid over it in
her own colours, for cutting her out by colour."""
from pathlib import Path
import numpy as np
from scipy import ndimage
from PIL import Image

HERE = Path(__file__).parent
BOX = (224, 52, 352, 180)
HER = 6826 - 6566 - BOX[0]      # her middle in the crop (36)


def green(img):
    a = np.asarray(img.convert("RGB")).astype(int)
    l = (a[..., 0] * 299 + a[..., 1] * 587 + a[..., 2] * 114) // 1000
    return Image.fromarray(np.stack([l * 30 // 255, 60 + l * 195 // 255, l * 30 // 255], -1).astype(np.uint8))


def make(bare, name, out):
    her = Image.open(HERE / name).convert("RGB")
    # (Her own piece of the difference, in her sheet's own colours: the sea's glints move between the two shots.)
    sheet = np.asarray(Image.open(HERE.parents[2] / "sprites" / "her.png").convert("RGBA"))
    hc = {tuple(c) for c in sheet[sheet[..., 3] > 0][:, :3].tolist()}
    H = np.asarray(her)
    mine = np.array([[tuple(c) in hc for c in row] for row in H.tolist()])
    d = (np.abs(np.asarray(bare).astype(int) - H.astype(int)).sum(2) > 0) & mine
    lab, n = ndimage.label(d, np.ones((3, 3)))
    d = lab == 1 + int(np.argmax(ndimage.sum(d, lab, range(1, n + 1))))
    mask = Image.fromarray((d * 255).astype(np.uint8))
    place = bare.crop(BOX)
    g = green(place)
    h = her.crop(BOX); m = mask.crop(BOX)
    start = place.copy(); start.paste(h, (0, 0), m); start.save(HERE / f"{out}.png")
    gs = g.copy(); gs.paste(h, (0, 0), m); gs.save(HERE / f"{out}-green.png")
    ys, xs = np.nonzero(np.asarray(m))
    print(out, "her rows", ys.min(), ys.max(), "cols", xs.min(), xs.max(), "middle", HER)
    return place, g


if __name__ == "__main__":
    bare = Image.open(HERE / "spot-bare.png").convert("RGB")
    place, g = make(bare, "spot-her.png", "start")
    place.save(HERE / "set.png")
    g.save(HERE / "set-green.png")
    make(bare, "spot-her-left.png", "end-left")
