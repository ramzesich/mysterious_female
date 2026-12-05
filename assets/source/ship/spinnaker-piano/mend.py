"""Her playing clip (try k1): the generator left a few stray pixels of skin on her sleeve as it redrew her arms. A patch
of skin of 6 px or fewer lying mostly among her blouse's pixels takes the blouse colour commonest round it."""
import numpy as np
from scipy import ndimage



def is_skin(a):
    r, g, b = a[..., 0].astype(int), a[..., 1].astype(int), a[..., 2].astype(int)
    return (a[..., 3] > 0) & (r > 200) & (r - b > 40) & (g > 90)


def is_blouse(a):
    r, g, b = a[..., 0].astype(int), a[..., 1].astype(int), a[..., 2].astype(int)
    # (white, its light grey and the sleeve's purple-grey shade)
    return (a[..., 3] > 0) & (np.minimum(np.minimum(r, g), b) > 100) & (np.abs(r - b) < 40)


def mend(a):
    a = a.copy()
    skin, blouse = is_skin(a), is_blouse(a)
    lab, n = ndimage.label(skin, np.ones((3, 3)))
    fixed = 0
    for k in range(1, n + 1):
        c = lab == k
        if c.sum() > 6:
            continue
        ring = ndimage.binary_dilation(c, np.ones((3, 3))) & ~c & (a[..., 3] > 0)
        if ring.sum() and (ring & blouse).sum() / ring.sum() >= 0.5:
            cols = [tuple(x) for x in a[ring & blouse][:, :3].tolist()]
            best = max(set(cols), key=cols.count)
            a[c, :3] = best
            fixed += int(c.sum())
    return a, fixed


PINK = (246, 129, 129)


def unpink(a):
    """The user (2026-12-05): "Clear the pinkish pixels she gets at her arms right under the sleeve". Her skin's darkest
    shade on her arms (rows 72 to 90 of the cell, between her shoulders and her knees: her own standing frame has it
    only on her cheeks and knees, which keep theirs) takes the commonest other skin colour round it, her far hand
    keeping its darker peach."""
    a = a.copy()
    pink = (a[..., :3] == PINK).all(-1) & (a[..., 3] > 0)
    pink[:72] = False
    pink[91:] = False
    hit = pink
    skin = is_skin(a) & ~((a[..., :3] == PINK).all(-1))
    done = 0
    for y, x in zip(*np.nonzero(hit)):
        win = (slice(max(0, y - 2), y + 3), slice(max(0, x - 2), x + 3))
        cols = [tuple(c) for c in a[win][skin[win]][:, :3].tolist()]
        a[y, x, :3] = max(set(cols), key=cols.count) if cols else (253, 203, 176)
        done += 1
    return a, done
