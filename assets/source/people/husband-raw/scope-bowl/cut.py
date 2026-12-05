"""His frames (raw/<try>/NN.png, on the green set) cut out by colour: a pixel is the set's when its green stands 12 over
its red and blue. His largest piece inside BOX kept (the generator's loose drips and specks go), what his outline
encloses left empty (a gap in him shows what is behind; filled, the set's green stayed in him). Writes cut/<try>/NN.png; `walk` tries are on transparency, cut by alpha."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage

HERE = Path(__file__).parent
BOX = (40, 50, 110, 127)


def cut(path, box=BOX):
    a = np.asarray(Image.open(path).convert("RGBA")).astype(int)
    his = (a[..., 1] - np.maximum(a[..., 0], a[..., 2]) <= 12) & (a[..., 3] > 0)
    m = np.zeros_like(his)
    x0, y0, x1, y1 = box
    m[y0:y1, x0:x1] = his[y0:y1, x0:x1]
    lab, n = ndimage.label(m)
    if n:
        sizes = ndimage.sum(m, lab, range(1, n + 1))
        m = lab == 1 + int(np.argmax(sizes))
    out = a.astype(np.uint8).copy()
    out[..., 3] = m * 255
    return Image.fromarray(out)


if __name__ == "__main__":
    for t in sys.argv[1:]:
        (HERE / "cut" / t).mkdir(parents=True, exist_ok=True)
        for f in sorted((HERE / "raw" / t).glob("*.png")):
            cut(f).save(HERE / "cut" / t / f.name)
