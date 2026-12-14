"""Her book dressed as the eighth's real cover (the user, 2026-12-14: "The cover should match the real cover"; `assets/ship/covers/cover-8.png`: black, a
teal band across its middle, the author's teal box over it at the right). The clips were made with the book plain blue (it cuts out cleanly); here, after the
cleaning, its blues become the cover's blacks and the band is laid across it at the angle the book has in each frame. Used by tools/build_oldlady.py."""
import numpy as np
from PIL import Image
from scipy import ndimage

FACE, SHADE, LINE = (50, 50, 60), (33, 33, 42), (12, 12, 18)
TEAL, DEEP, FOLD = (86, 168, 190), (58, 122, 146), (36, 80, 100)      # (the cover's own teal; in the cover's shade; over the spine's folds)
BLUES = {(0x45, 0x62, 0x97): FACE, (0x50, 0x69, 0x9c): FACE, (0x48, 0x63, 0x97): FACE, (0x37, 0x4e, 0x7a): SHADE, (0x41, 0x56, 0x84): SHADE,
         (0x36, 0x4d, 0x77): SHADE, (0x1b, 0x29, 0x45): LINE, (0x13, 0x19, 0x28): LINE, (0x19, 0x1f, 0x29): LINE}
# Which way the book's top points in a frame, degrees clockwise from straight up (0 where not named); None: lying flat, the band straight across it.
TURN = {"look": {1: -18, 2: -52, 3: -55, 4: -55, 5: -55, 6: -55}, "take": {2: -8, 3: -62}, "give": {4: 80, 5: 38, 6: 15},
        "upread": {1: 4, 2: 3, 3: 8}}
FLAT = {"take": range(4, 99), "give": range(0, 4), "back": range(99), "sip": range(99), "sip2": range(99)}
BAND, AT = 2.7, 0.49                                   # (its width, px; how far down the cover its middle is)
# Where the band stays from frame to frame while the book does not move: its middle's row, upright; its column, lying flat.
ROW = {"read": (range(99), 36.5), "look": ([0], 36.5), "take": ([0, 1], 36.5), "upread": ([0], 56.5)}
COL = {"take": (range(5, 99), 58.5), "give": (range(0, 4), 58.5), "back": (range(99), 58.5), "sip": (range(99), 58.5), "sip2": (range(99), 58.5)}


def dressed(im, clip, k):
    a = np.array(im.convert("RGBA")).astype(int); on = a[..., 3] > 0
    key = {c: np.all(a[..., :3] == c, -1) & on for c in BLUES}
    blue = np.any(list(key.values()), 0)
    if not blue.any(): return im
    lab, n = ndimage.label(blue, np.ones((3, 3)))
    sz = ndimage.sum(blue, lab, range(1, n + 1)); book = lab == int(np.argmax(sz)) + 1
    whole = sz.max() >= 20
    out = a.copy()
    for c, to in BLUES.items():
        if c != (0x19, 0x1f, 0x29) or whole: out[key[c] if c != (0x19, 0x1f, 0x29) else key[c] & book, :3] = to
    if whole:
        y, x = np.where(book)
        label = np.zeros_like(book)
        if clip == "give" and k >= 4:                  # (the plain label the clip was made with: cover again)
            near = ndimage.binary_dilation(book, np.ones((3, 3)))
            r, g, b = a[..., 0], a[..., 1], a[..., 2]
            lab2, m = ndimage.label(on & ~blue & (r + g + b > 520) & (b >= r - 4), np.ones((3, 3)))
            for i in range(1, m + 1):
                q = lab2 == i
                if (ndimage.binary_dilation(q) & ~q & near).sum() >= 6: label |= q
            out[label, :3] = FACE; book = book | label; y, x = np.where(book)
        light = label.copy()
        for c, to in BLUES.items(): light |= key[c] if to is FACE else False
        shade = book & ~light & ~np.any([key[c] for c, to in BLUES.items() if to is LINE], 0)
        w = np.radians(TURN.get(clip, {}).get(k, 0)); across = x * np.cos(w) + y * np.sin(w)
        down = -(x * np.sin(w) - y * np.cos(w)); top, tall = down.min(), down.max() - down.min()
        if k in FLAT.get(clip, ()):
            t = x - (COL[clip][1] if k in COL[clip][0] else (x.min() + x.max()) / 2)
        elif clip in ROW and k in ROW[clip][0]: t = y - ROW[clip][1]
        else: t = down - (top + tall * AT)
        on_band = abs(t) <= BAND / 2
        if clip == "give" and k >= 4:                  # (the author's box, at the right over the band)
            on_band |= (abs(down - (top + tall * 0.19)) <= 0.6) & (across > (across.min() + across.max()) / 2 - 0.6) & (across < across.max() - 0.6)
        band = np.zeros_like(book); band[y[on_band], x[on_band]] = True
        out[band, :3] = FOLD; out[band & light, :3] = TEAL; out[band & shade, :3] = DEEP
    return Image.fromarray(out.astype("uint8"))


# Shut, as it is in her hand at the end of `give` (it flies to Bumbusik from there), and lying on the lounger.
SHUT = ["OOOOOOOOO", "OffffffsO", "OffffffsO", "OffttttsO", "OffffffsO", "OttttttdO", "OttttttdO", "OttttttdO", "OffffffsO", "OffffffsO", "OffffffsO",
        "OpppppppO", "OOOOOOOOO"]
LYING = ["OOOOOOOOOOOOO", "OffffttfffffO", "OssssddsssssO", "OpppppppppppO", "OOOOOOOOOOOOO"]


def art(rows):
    c = dict(O=LINE, f=FACE, s=SHADE, t=TEAL, d=DEEP, p=(237, 235, 229))
    im = Image.new("RGBA", (len(rows[0]), len(rows)))
    for y, r in enumerate(rows):
        for x, k in enumerate(r): im.putpixel((x, y), c[k] + (255,))
    return im
