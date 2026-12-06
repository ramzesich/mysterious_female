"""Her frames on the green set (the jackpot's lever, refinement 16; the hot tub's, refinement 15) cut out by colour: a pixel is the set's when its green stands 12 over its red and blue.
Her largest piece kept; holes not filled (filling left the set's green in her, the telescope's lesson)."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage

HERE = Path(__file__).parent


def cut(path):
    a = np.asarray(Image.open(path).convert("RGBA")).astype(int)
    her = (a[..., 1] - np.maximum(a[..., 0], a[..., 2]) <= 12) & (a[..., 3] > 0)
    lab, n = ndimage.label(her)
    if n:
        sizes = ndimage.sum(her, lab, range(1, n + 1))
        her = lab == 1 + int(np.argmax(sizes))
    out = a.astype(np.uint8).copy()
    out[..., 3] = her * 255
    return Image.fromarray(out)


if __name__ == "__main__":
    for p in sys.argv[1:]:
        p = Path(p)
        cut(p).save(p.with_name(p.stem + "-cut.png"))
