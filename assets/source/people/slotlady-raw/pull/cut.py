"""The slot lady's reach and pull (the chip machine, deck 7, 166.8 m): each raw frame of PixMiniMax on the game's own
set (set-bare.png, the pair by the jackpot's pieces) cut out by what differs from the set inside her zone (the largest
piece, its holes filled), into clip frames at game px on the set's canvas (96 x 64), and her fist measured in each."""
import sys, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
HERE = Path(__file__).parent
SETS = {"reach": "set-bare.png", "pull": "set-bare.png", "down": "set-nolever.png", "back": "set-nolever.png"}
ZONE = (30, 0, 86, 52)          # x0, y0, x1, y1 (the floor of the stool's seat is row 47)


def cut(path, on):
    bare = np.array(Image.open(HERE / on).convert("RGBA")).astype(int)
    p = np.array(Image.open(path).convert("RGBA")).astype(int)
    d = np.abs(p[:, :, :3] - bare[:, :, :3]).sum(axis=2) > 40
    z = np.zeros_like(d); z[ZONE[1]:ZONE[3], ZONE[0]:ZONE[2]] = True
    d &= z
    lab, n = ndimage.label(d)
    if not n:
        return None
    sizes = ndimage.sum(d, lab, range(1, n + 1))
    keep = ndimage.binary_fill_holes(lab == 1 + int(np.argmax(sizes)))
    out = np.zeros_like(p); out[keep] = p[keep]; out[keep, 3] = 255
    return out.astype(np.uint8)


def fist(a):
    """The fist: the skin pixels of her right arm, right of her middle, the highest-right group's middle."""
    r, g, b, al = (a[:, :, i].astype(int) for i in range(4))
    skin = (al > 0) & (r > 170) & (g > 100) & (g < 215) & (b < 180) & (r - b > 40)
    skin[:, :62] = False
    ys, xs = np.nonzero(skin)
    if not len(xs):
        return None
    lab, n = ndimage.label(skin)
    best = max(range(1, n + 1), key=lambda k: (np.nonzero(lab == k)[1].max()))
    yy, xx = np.nonzero(lab == best)
    return [int(round(xx.mean())), int(round(yy.mean())), int(xx.max()), int(yy.min())]


if __name__ == "__main__":
    res = {}
    for clip in ("reach", "down", "back"):
        raw = sorted((HERE / f"raw-{clip}").glob("*.png"), key=lambda q: int(q.stem))
        (HERE / clip).mkdir(exist_ok=True)
        res[clip] = []
        for i, q in enumerate(raw):
            a = cut(q, SETS[clip])
            Image.fromarray(a).save(HERE / clip / f"{i}.png")
            res[clip].append(fist(a))
    json.dump(res, open(HERE / "fists.json", "w"))
    for k, v in res.items():
        print(k, v)


def her_colours():
    """Her own colours: those of her standing picture and the two pins' cut-outs (hair, dress, skin, outline)."""
    cols = set()
    for pose, on in (("pin-start.png", "set-nolever.png"), ("pin-top.png", "set-nolever.png"), ("pin-bottom.png", "set-nolever.png")):
        a = cut(HERE / pose, on)
        for c in {tuple(int(v) for v in px[:3]) for px in a.reshape(-1, 4) if px[3]}:
            cols.add(c)
    return np.array(sorted(cols))


def clean(a, cols, box=(56, 14, 74, 34)):
    """Take out of the box beside her head what is not of her colours (the reels' pixels the generator moved)."""
    x0, y0, x1, y1 = box
    for y in range(y0, y1):
        for x in range(x0, x1):
            if a[y, x, 3] and np.abs(cols - a[y, x, :3].astype(int)).sum(axis=1).min() > 30:
                a[y, x] = 0
    return a


if __name__ == "__main__":
    cols = her_colours()
    print("her colours", len(cols))
    for clip in ("reach", "down", "back"):
        for q in sorted((HERE / clip).glob("*.png")):
            a = np.array(Image.open(q).convert("RGBA"))
            before = (a[:, :, 3] > 0).sum()
            a = clean(a, cols)
            # (then only her largest piece again: what the cleaning cut off her)
            m = a[:, :, 3] > 0
            lab, n = ndimage.label(m)
            if n > 1:
                sizes = ndimage.sum(m, lab, range(1, n + 1))
                a[(lab != 1 + int(np.argmax(sizes)))] = 0
            Image.fromarray(a).save(q)
            print(clip, q.stem, before - (a[:, :, 3] > 0).sum(), "px taken out")
