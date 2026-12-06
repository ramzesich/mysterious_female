"""A free test (the user, 2026-12-06: "What if we generate a larger animated picture, but then shrink it ourselves,
frame by frame?"): his own approved art at game size (the still, his walk) shrunk to the photo's cat (15 px long), two
ways: by each output pixel's commonest colour (`majority`), and by a box average snapped to the frame's own colours
(`box`). Shown in the washed photo, 8x and 1x."""
from collections import Counter
from pathlib import Path
import importlib.util

import numpy as np
from PIL import Image

HERE = Path(__file__).parent
B = HERE.parents[3] / "bumbot/remake"
spec = importlib.util.spec_from_file_location("pv", HERE.parent / "preview.py"); pv = importlib.util.module_from_spec(spec); spec.loader.exec_module(pv)


def majority(im, k):
    a = np.array(im); h, w = a.shape[:2]
    H, W = round(h / k), round(w / k)
    out = np.zeros((H, W, 4), np.uint8)
    for y in range(H):
        for x in range(W):
            blk = a[int(y * k):max(int(y * k) + 1, int((y + 1) * k)), int(x * k):max(int(x * k) + 1, int((x + 1) * k))].reshape(-1, 4)
            opaque = blk[blk[:, 3] > 0]
            if len(opaque) * 2 < len(blk):
                continue
            out[y, x] = Counter(map(tuple, opaque)).most_common(1)[0][0]
    return Image.fromarray(out)


def box(im, k):
    a = np.array(im)
    cols = np.unique(a[a[:, :, 3] > 0][:, :3], axis=0).astype(int)
    sm = im.resize((round(im.width / k), round(im.height / k)), Image.BOX)
    s = np.array(sm).astype(int)
    out = np.zeros_like(s)
    m = s[:, :, 3] > 100
    d = ((s[m][:, None, :3] - cols[None]) ** 2).sum(2)
    out[m, :3] = cols[d.argmin(1)]
    out[m, 3] = 255
    return Image.fromarray(out.astype(np.uint8))


def main():
    still = Image.open(B / "still.png").convert("RGBA").crop((14, 30, 50, 56))          # 36 x 26
    k = 36 / 15
    walk = [Image.open(B / f"clips/walk/{i}.png").convert("RGBA") for i in (0, 4, 8, 12)]
    walk = [f.crop(f.getbbox()) for f in walk]
    S = 8
    rows = []
    for name, fn in (("majority", majority), ("box", box)):
        pics = [fn(still, k)] + [fn(f, k) for f in walk]
        row = []
        for p in pics:
            c = Image.new("RGBA", (20, 20)); c.alpha_composite(p, (2, 17 - p.height))
            row.append(pv.photo(c))
        rows.append((name, row))
    W = 26 * S + 10
    out = Image.new("RGBA", (5 * W + 40 * S, 2 * (25 * S + 45)), (255, 255, 255, 255))
    big = still.resize((36 * 8, 26 * 8), Image.NEAREST)
    out.alpha_composite(big, (5 * W + 10, 10))
    for r, (name, row) in enumerate(rows):
        for i, p in enumerate(row):
            out.alpha_composite(p.resize((26 * S, 25 * S), Image.NEAREST), (i * W, r * (25 * S + 45)))
            out.alpha_composite(p, (i * W + 90, r * (25 * S + 45) + 25 * S + 8))
    out.save(Path(pv.T) / "shrink-test.png")


if __name__ == "__main__":
    main()
