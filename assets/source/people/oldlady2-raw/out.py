"""Her clips cut out of their sets. The generator lets the ground's colour drift from frame to frame, so it is taken from the picture's edge inwards (her
outline stops it), then the lounger's flat shape by its colour; what is left touching the ground's tone at her edge goes; her largest piece and what it
holds stay.   cut_set(im) -> im"""
import numpy as np
from PIL import Image
from scipy import ndimage
from rough import bed, LX, HT


def cut_set(im, colour, at=(0, 0), tol=70):
    a = np.array(im.convert("RGB")).astype(int)
    h, w = a.shape[:2]
    edge = np.concatenate([a[0], a[-1], a[:, 0], a[:, -1]])
    ground = np.median(edge, axis=0)
    dark = np.array((0, 190, 0) if colour == "g" else (0, 20, 190))
    near = lambda c, t: np.abs(a - c).sum(-1) < t
    open_ = near(ground, tol) | near(dark, 90)
    if colour == "g":
        open_ |= (a[..., 1] > a[..., 0] + 50) & (a[..., 1] > a[..., 2] + 50) & (a[..., 1] > 120)
    else:
        open_ |= (a[..., 2] > 120) & (a[..., 2] > a[..., 0] + 70) & (a[..., 0] < 75) & (a[..., 2] - a[..., 1] > 50)
    lab, n = ndimage.label(open_)
    out = np.zeros((h, w), bool)
    bedm = np.zeros((h, w), bool)
    al = np.array(bed)[..., 3] > 99
    y0, x0 = at[1] + HT - bed.height, at[0] + LX
    bedm[y0:y0 + bed.height, x0:x0 + bed.width] = al
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    for i in range(1, n + 1):
        m = lab == i
        if i in border or (m & bedm).sum() > 0.5 * m.sum(): out |= m
        # (A pocket the ground shows through: between her chin and her arm. Not where the ground has drifted to the book's own blue.)
        elif colour == "g" or (near(ground, 45)[m].mean() > 0.6 and m.sum() >= 5 and np.abs(ground - (72, 99, 151)).sum() > 80): out |= m
    on = ~out
    lab, n = ndimage.label(on, np.ones((3, 3)))
    sz = ndimage.sum(on, lab, range(1, n + 1))
    on = np.isin(lab, [i + 1 for i in range(n) if sz[i] >= 60])       # (her, and what is in the air: the book, the hat, the glass)
    r = np.dstack([a, np.where(on, 255, 0)]).astype("uint8"); r[~on] = 0
    return Image.fromarray(r)


def barefoot(im, below):
    """The sandals of her standing figure in her skin's tones (she lies barefoot): the browns under row `below`."""
    a = np.array(im.convert("RGBA")).astype(int)
    r, g, b, al = (a[..., i] for i in range(4))
    m = (al > 0) & (r > 90) & (r - b > 55) & (g * 100 > r * 58) & (g * 100 < r * 78) & (r < 185) & (b < 95)
    m[:below] = False
    L = r[m]
    t = np.where(L[:, None] > 140, [[222, 152, 118]], np.where(L[:, None] > 115, [[200, 126, 96]], [[168, 96, 72]]))
    a[m, 0:3] = t
    return Image.fromarray(a.astype("uint8"))
