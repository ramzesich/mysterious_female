"""Her playing at the Spinnaker's piano (refinement 10, the user, 2026-12-05): the start picture for her clip. The
game's own picture of the spot (`spot-bare.png`: her and the old piano hidden; `spot-her.png`: her standing at the
keys, x 3025, facing aft; the camera's view at x 2773), cut to the 128 x 128 `BOX` (the floor on row 112); the chosen
piano (`piano.png`, try 1 of the second round, trimmed) set with its keys' end 8 px in front of her middle, its feet on
the floor; a green copy of it all (lightness kept, so the shapes stay) with her laid over it in her own colours, for
cutting her out by colour."""
from pathlib import Path
import numpy as np
from scipy import ndimage
from PIL import Image

HERE = Path(__file__).parent
BOX = (230, 52, 358, 180)
FLOOR = 112
HER = 3025 - 2773 - BOX[0]      # her middle in the crop (22)
KEYS = 8                        # the piano's left end, px in front of her middle


def green(img):
    a = np.asarray(img.convert("RGB")).astype(int)
    l = (a[..., 0] * 299 + a[..., 1] * 587 + a[..., 2] * 114) // 1000
    return Image.fromarray(np.stack([l * 30 // 255, 60 + l * 195 // 255, l * 30 // 255], -1).astype(np.uint8))


def piano():
    # (Trimmed, then a column of nothing on its right: an even width stands on whole px by its middle.)
    p = Image.open(HERE / "piano-try.png").convert("RGBA")
    p = p.crop(p.getbbox())
    out = Image.new("RGBA", (p.width + p.width % 2, p.height))
    out.paste(p, (0, 0))
    return out


if __name__ == "__main__":
    p = piano()
    p.save(HERE / "piano.png")
    bare = Image.open(HERE / "spot-bare.png").convert("RGB")
    her = Image.open(HERE / "spot-her.png").convert("RGB")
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
    place.paste(p, (HER + KEYS, FLOOR + 1 - p.height), p)
    place.save(HERE / "set-piano.png")
    g = green(place)
    g.save(HERE / "set-piano-green.png")
    h = her.crop(BOX); m = mask.crop(BOX)
    start = place.copy(); start.paste(h, (0, 0), m); start.save(HERE / "start.png")
    gs = g.copy(); gs.paste(h, (0, 0), m); gs.save(HERE / "start-green.png")
    print("piano", p.size, "at", HER + KEYS, FLOOR + 1 - p.height)
