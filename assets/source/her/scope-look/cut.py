"""Her look's frames (raw/<try>/NN.png, PixMiniMax on the green set) cut out by colour: a pixel is the set's when its
green stands 12 over its red and blue. Her largest piece inside BOX kept, what her outline encloses filled where it is
3 px or less. Writes cut/<try>/NN.png."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage

HERE = Path(__file__).parent
BOX = (20, 30, 100, 128)


def cut(path):
    a = np.asarray(Image.open(path).convert("RGBA")).astype(int)
    her = (a[..., 1] - np.maximum(a[..., 0], a[..., 2]) <= 12) & (a[..., 3] > 0)
    m = np.zeros_like(her)
    x0, y0, x1, y1 = BOX
    m[y0:y1, x0:x1] = her[y0:y1, x0:x1]
    lab, n = ndimage.label(m)
    if n:
        sizes = ndimage.sum(m, lab, range(1, n + 1))
        m = lab == 1 + int(np.argmax(sizes))
    holes = ndimage.binary_fill_holes(m) & ~m
    hl, hn = ndimage.label(holes)
    for k in range(1, hn + 1):
        if (hl == k).sum() <= 3:
            m |= hl == k
    out = a.astype(np.uint8).copy()
    out[..., 3] = m * 255
    return Image.fromarray(out)


if __name__ == "__main__":
    for t in sys.argv[1:]:
        (HERE / "cut" / t).mkdir(parents=True, exist_ok=True)
        for f in sorted((HERE / "raw" / t).glob("*.png")):
            cut(f).save(HERE / "cut" / t / f.name)


def east(t):
    """Her sheet's cells (84 px, feet on the bottom row) from a cut try: the cell she was laid at, (7, 29)."""
    (HERE / "east").mkdir(exist_ok=True)
    for f in sorted((HERE / "cut" / t).glob("*.png")):
        Image.open(f).crop((7, 29, 91, 113)).save(HERE / "east" / f.name)
