"""The chosen telescope (try 2, `tries/t11.png`: the user, 2026-12-05) cut out of its picture by what differs from the
bare spot (`set.png`) inside the box round the rough (`BOX`), its largest piece kept and what its outline encloses
filled where it is a pinhole (3 px or less); then cropped to what is drawn. Writes `telescope.png` (alpha snapped) and prints where its pedestal's middle
and its eyepiece are in it, for `tools/build_funnel_top.py`."""
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage

HERE = Path(__file__).parent
TRY = "t11"
BOX = (36, 52, 104, 113)        # x0, y0, x1, y1 in the 128 px picture: the rough's reach and a few px round it

if __name__ == "__main__":
    t = np.asarray(Image.open(HERE / f"tries/{TRY}.png").convert("RGB")).astype(int)
    s = np.asarray(Image.open(HERE / "set.png").convert("RGB")).astype(int)
    d = np.abs(t - s).sum(2) > 40
    m = np.zeros_like(d)
    x0, y0, x1, y1 = BOX
    m[y0:y1, x0:x1] = d[y0:y1, x0:x1]
    lab, n = ndimage.label(m)
    sizes = ndimage.sum(m, lab, range(1, n + 1))
    m = lab == 1 + int(np.argmax(sizes))
    # (Only pinholes filled: the gap between the yoke's arm and the tube is the sea seen through it.)
    holes = ndimage.binary_fill_holes(m) & ~m
    hl, hn = ndimage.label(holes)
    for k in range(1, hn + 1):
        if (hl == k).sum() <= 3:
            m |= hl == k
    out = np.zeros(t.shape[:2] + (4,), np.uint8)
    out[..., :3] = t
    out[..., 3] = m * 255
    im = Image.fromarray(out)
    bx = im.getbbox()
    im = im.crop(bx)
    im.save(HERE / "telescope.png")
    print("box", bx, "size", im.size)
