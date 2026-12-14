"""Her clips made clean, by rule: cut out of their sets (out.py), every colour brought to one of her stills' (the generator drifts), specks and green or
pink bits at her edge off, her outline closed; the first frame of a clip that starts on a still is that still. clean/<clip>/<nn>.png and a strip of each.

    read    the page turned, round to the still            look   the glare (its way back is the same frames backwards)
    take    the book down, the glass off the tray          sip    to her lips and back; `sip2` the same, the glass emptied
    back    the glass set back on the tray (take's end, backwards, emptied)        give   the book held out
    nod     her hands folded, a yawn, asleep               doze   a breath
    upread, updoze   off the lounger at Bumbot's leap (132 x 96, the lounger's picture at x 18, y 20)        hurry   away, barefoot, 8 frames"""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
from scipy.spatial import cKDTree
from out import cut_set, barefoot
from sets import S, TRAY
from poses import glass, book
H = Path(__file__).resolve().parent
AT = (18, 20)


def colours(*ims):
    c = np.concatenate([np.array(i.convert("RGBA")).reshape(-1, 4) for i in ims]); c = c[c[:, 3] > 0][:, :3]
    u, n = np.unique(c, axis=0, return_counts=True)
    return u[n >= 2]


up = Image.open(H / "stills/up.png")
BASE = colours(S("read"), S("doze"), S("give"), up, book())
WET = np.concatenate([BASE, colours(S("hold"), glass())])


def snap(im, pal):
    a = np.array(im.convert("RGBA")); m = a[..., 3] > 0
    w = np.array([1.0, 1.3, 1.0])
    a[m, :3] = pal[cKDTree(pal * w).query(a[m, :3].astype(float) * w)[1]]
    return Image.fromarray(a)


def tidy(im, wet=False):
    a = np.array(im).astype(int); on = a[..., 3] > 0
    k = np.ones((3, 3)); k[1, 1] = 0
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    dark = a[..., :3].sum(-1) < 140
    for _ in range(3):
        edge = on & ndimage.binary_dilation(~on)
        n = ndimage.convolve(on.astype(int), k.astype(int), mode="constant")
        bad = edge & ((n <= 2) | (~dark & (n <= 4) & (((r > 190) & (g < 130) & (b > 90)) | ((g > r + 25) & (g > b) & (not wet)))))
        on &= ~bad
    lab, c = ndimage.label(on, np.ones((3, 3)))
    if c > 1:
        sz = ndimage.sum(on, lab, range(1, c + 1)); on = np.isin(lab, [i + 1 for i in range(c) if sz[i] >= 40])
    if wet:                                             # (green only in the glass: bits of the ground elsewhere go)
        gr = on & (g > r + 15) & (g > b)
        lab, c = ndimage.label(gr, np.ones((3, 3)))
        xx = np.indices(on.shape)[1]
        for i in range(1, c + 1):
            m = lab == i
            if xx[m].max() < 40 and m.sum() < 8 or (np.indices(on.shape)[0][m].min() > 50): on &= ~m
    light = on & ~dark
    rim = ndimage.binary_dilation(light, np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]])) & ~on
    a[rim] = (13, 1, 3, 255); a[~(on | rim)] = 0
    return Image.fromarray(a.astype("uint8"))


def emptied(im):
    """The mojito drunk: its greens go, a little mint and the ice left at the bottom."""
    a = np.array(im).astype(int); r, g, b, al = (a[..., i] for i in range(4))
    green = (al > 0) & (g > r + 20) & (g > b + 4) & (g > 60)
    if green.any():
        ys = np.where(green)[0]; low = ys.max() - 1
        yy = np.indices(g.shape)[0]
        m = green & (yy < low) & ~((g < 110))
        a[m, :3] = (199, 220, 208)
    return Image.fromarray(a.astype("uint8"))


def raw(c): return [Image.open(p) for p in sorted((H / "raw" / c).glob("*.png"))]


def drop(im, box):
    a = np.array(im); x0, y0, x1, y1 = box; a[y0:y1, x0:x1] = 0; return Image.fromarray(a)


def make():
    G = lambda c, wet=False, col="g", at=(0, 0): [tidy(snap(cut_set(i, col, at), WET if wet else BASE), wet) for i in raw(c)]
    out = {}
    out["read"] = G("read-s1")[:12]; out["read"][0] = S("read")
    out["look"] = [S("read")] + G("look-s3")[1:7]
    take = G("take-s1", True, "b"); take[0] = S("read")
    take = [drop(f, (TRAY[0] - 1, TRAY[1] - 2, TRAY[0] + 10, TRAY[1] + 14)) if i < 10 else f for i, f in enumerate(take) if i != 4]      # (4: the ground the book's own blue)
    # (Her head does not move in it: the still's own, the generator frayed the hat.)
    head = S("read").crop((0, 0, 37, 39))
    for k in range(1, len(take)):
        a = np.array(take[k]); a[:39, :37] = np.array(head); take[k] = Image.fromarray(a)
    take[-1] = S("hold"); out["take"] = take[1:]
    sip = G("sip-s1", True, "b"); sip[0] = sip[-1] = S("hold"); out["sip"] = sip[1:]
    out["sip2"] = [f if i < 8 else emptied(f) for i, f in enumerate(sip[1:])]
    out["back"] = [emptied(f) for f in take[-2:-6:-1]]
    g = G("give-s1"); g[0] = S("empty"); g[-1] = S("give"); out["give"] = [g[i] for i in (0, 1, 2, 3, 4, 5, 6, 7, 12)]
    n = G("nod-s1"); n[0] = S("given"); n[-1] = S("doze"); out["nod"] = n
    d = G("doze-s1"); d[0] = S("doze"); out["doze"] = d[:8]
    for c, src, still in (("upread", "upread-s1", "read"), ("updoze", "updoze-s1", "doze")):
        f = G(src, at=AT)
        big = Image.new("RGBA", (132, 96), (0, 0, 0, 0)); big.alpha_composite(S(still), AT); f[0] = big
        out[c] = [f[i] for i in ((0, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15) if c == "upread" else (0, 5, 6, 7, 8, 9, 10, 11, 12, 14, 15))]      # (13: her face to us, a mouth like a moustache)
    out["upread"][11] = tidy(drop(out["upread"][11], (58, 73, 67, 79)))        # (a grey bit of the book in the air)
    out["hurry"] = [snap(barefoot(i, 62), np.concatenate([BASE, colours(up)])).transpose(Image.FLIP_LEFT_RIGHT) for i in raw("walk-hurry-skeleton")]
    return out


if __name__ == "__main__":
    for n, fs in make().items():
        d = H / "clean" / n; d.mkdir(parents=True, exist_ok=True)
        w, h = fs[0].size; Z = 4; cols = 5 if w < 100 else 4
        s = Image.new("RGBA", (cols * (w * Z + 4), -(-len(fs) // cols) * (h * Z + 4)), (120, 170, 205, 255)); g = ImageDraw.Draw(s)
        strip = Image.new("RGBA", (w * len(fs), h), (0, 0, 0, 0))
        for k, f in enumerate(fs):
            f.save(d / f"{k:02d}.png"); strip.alpha_composite(f, (k * w, 0))
            x, y = k % cols * (w * Z + 4), k // cols * (h * Z + 4); s.alpha_composite(f.resize((w * Z, h * Z), 0), (x, y)); g.text((x + 4, y + 2), str(k), fill=(0, 0, 0))
        strip.save(H / "clean" / f"{n}.png"); s.save(H / "clean" / f"{n}-sheet.png"); print(n, len(fs), fs[0].size)
