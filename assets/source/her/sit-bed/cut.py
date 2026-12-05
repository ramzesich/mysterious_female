"""The sit-down clip's frames (raw/<try>/NN.png, PixMiniMax on the green set) cut out by colour: a pixel is the set's
when its green stands 12 over its red and blue; her largest piece inside her box kept, what her outline encloses
filled. Writes cut/<try>/NN.png (128 x 128, she alone) and a strip of her on the real room for review."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage

HERE = Path(__file__).parent
BOX = (54, 4, 112, 112)


def cut(path):
    a = np.asarray(Image.open(path).convert("RGBA")).astype(int)
    her = (a[..., 1] - np.maximum(a[..., 0], a[..., 2]) <= 12) & (a[..., 3] > 0)
    m = np.zeros_like(her)
    x0, y0, x1, y1 = BOX
    m[y0:y1, x0:x1] = her[y0:y1, x0:x1]
    lab, n = ndimage.label(m)
    if n:
        sizes = ndimage.sum(m, lab, range(1, n + 1))
        m = lab == (1 + int(np.argmax(sizes)))
    m = ndimage.binary_fill_holes(m)
    out = a.astype(np.uint8).copy()
    out[..., 3] = m * 255
    return Image.fromarray(out)


if __name__ == "__main__":
    for t in sys.argv[1:]:
        (HERE / "cut" / t).mkdir(parents=True, exist_ok=True)
        frames = sorted((HERE / "raw" / t).glob("*.png"))
        for f in frames:
            cut(f).save(HERE / "cut" / t / f.name)
