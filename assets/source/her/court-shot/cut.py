"""Her shot's frames (raw/<try>/NN.png, PixMiniMax on the green set) cut out by colour: a pixel is the set's when its
green stands 12 over its red and blue. Kept: inside BOX, every piece of 20 px or more that touches her largest piece
or the ball's spot at her toes (the ball lying there, or in her hands); the ball once it is in the air, apart from her,
is left out (the game's ball flies from her hands). What her outline encloses is filled. Writes cut/<try>/NN.png."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage

HERE = Path(__file__).parent
BOX = (14, 30, 100, 128)
BALL_SPOT = (59, 105, 72, 118)                  # the ball lying at her toes (make_start.py)


def cut(path):
    a = np.asarray(Image.open(path).convert("RGBA")).astype(int)
    her = (a[..., 1] - np.maximum(a[..., 0], a[..., 2]) <= 12) & (a[..., 3] > 0)
    m = np.zeros_like(her)
    x0, y0, x1, y1 = BOX
    m[y0:y1, x0:x1] = her[y0:y1, x0:x1]
    lab, n = ndimage.label(m)
    keep = np.zeros_like(m)
    if n:
        sizes = ndimage.sum(m, lab, range(1, n + 1))
        big = 1 + int(np.argmax(sizes))
        keep = lab == big
        bx0, by0, bx1, by1 = BALL_SPOT
        for k in set(np.unique(lab[by0:by1, bx0:bx1])) - {0, big}:
            if sizes[k - 1] >= 20:
                keep |= lab == k
    keep = ndimage.binary_fill_holes(keep)
    out = a.astype(np.uint8).copy()
    out[..., 3] = keep * 255
    return Image.fromarray(out)


if __name__ == "__main__":
    for t in sys.argv[1:]:
        (HERE / "cut" / t).mkdir(parents=True, exist_ok=True)
        for f in sorted((HERE / "raw" / t).glob("*.png")):
            cut(f).save(HERE / "cut" / t / f.name)
