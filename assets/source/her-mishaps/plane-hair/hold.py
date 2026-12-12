"""Her gag when a paper plane strikes her head (SZ; the user: only at head level): her own character's clip
`assets/source/her/plane-hair` (skeleton-v3 by poses, so her face holds: the PixMiniMax tries UM, UN distorted it), with
the game's plane (UI, `../../people/cadets-raw/plane-ui.png`, nose into her hair) put in by rule, drawn over her hand
as the cadets' is:
- frames 0 to 5: stuck nose first in the front of the top of her hair, moving with her head (her head's back edge on
  row 30 and its top row against frame 0's);
- frames 6 to 9: in her hand, pinched by its nose at her hand's top-front, so it runs on away from her face;
- from 10 her hand is empty (the game drops the plane from where frame 9 held it).
The lock of hair the generator pulled out with her hand in frames 6 to 9 is taken out first (hair-coloured pixels in
front of her face, x >= 56, and the outline left with nothing but them). -> held/0..11.png."""
from pathlib import Path
import numpy as np
from PIL import Image

D = Path(__file__).resolve().parent
SRC = D / "../../her/plane-hair"
OUT = D / "held"
OUT.mkdir(exist_ok=True)
ui = Image.open(D / "../../people/cadets-raw/plane-ui.png").convert("RGBA")
UI = np.array(ui.crop(ui.getbbox()).transpose(Image.FLIP_LEFT_RIGHT))     # nose to the left
uy, ux = np.nonzero(UI[..., 3] > 0)
NOSE = (int(ux.min()), int(uy[ux == ux.min()].mean()))


def kind(p):
    r, g, b, a = (int(v) for v in p)
    if not a:
        return "."
    if r + g + b < 90:
        return "k"
    if r < 110 and g < 90 and b < 90:
        return "h"
    return "x"


def head(a):
    """(back edge on row 30, top row) of her head."""
    back = int(np.nonzero(a[30, :, 3] > 0)[0].min())
    top = int(np.nonzero(a[:, back:back + 18, 3].any(axis=1))[0].min())
    return back, top


def hand(a):
    """Her near hand's top-front: the frontmost skin pixel in front of her face (x >= 54), its row."""
    best = None
    for y in range(18, 50):
        for x in range(54, 80):
            r, g, b, al = (int(v) for v in a[y, x])
            if al and r > 150 and g > 80 and r > b + 30:
                if best is None or x > best[0] or (x == best[0] and y < best[1]):
                    best = (x, y)
    return best


MASK = None                          # where the plane is in the frame being made (`own-<i>.png`: her sheet keeps its colours)


def paste(a, x, y):
    for j in range(UI.shape[0]):
        for i in range(UI.shape[1]):
            if UI[j, i, 3] and 0 <= x + i < a.shape[1] and 0 <= y + j < a.shape[0]:
                a[y + j, x + i] = UI[j, i]
                MASK[y + j, x + i] = 255


# Frames 7 to 9 (her look at the plane) drew her face with dark lines over the eyes and a flat profile: her head from
# frame 11 (nearly the same angle) instead, set by the back of her head on row 30 and its top row; what is in front of
# her face (her hand, from x 58) is kept.
HEAD_FROM = {7: 11, 8: 11, 9: 11}
HEAD_ROWS = 14


def swap_head(a, src):
    bt, tt = head(a)
    bs, ts = head(src)
    out = a.copy()
    for y in range(tt, tt + HEAD_ROWS):
        for x in range(bt - 2, bt + 22):
            if x >= 58:              # her hand (from x 58, rows 31 down) and nothing of her head beyond her nose (56)
                continue
            sy, sx = y - tt + ts, x - bt + bs
            out[y, x] = src[sy, sx] if 0 <= sy < 96 and 0 <= sx < 96 else 0
    return out


fr = [np.array(Image.open(SRC / f"{i}.png").convert("RGBA")) for i in range(12)]
b0, t0 = head(fr[0])
HAIR = (47, 20)                      # the nose's tip in frame 0 (as the start picture had it on her sheet's frame)
for i, a in enumerate(fr):
    a = a.copy()
    MASK = np.zeros(a.shape[:2], np.uint8)
    if 6 <= i <= 9:                  # the lock of hair out
        k = np.array([[kind(a[y, x]) for x in range(a.shape[1])] for y in range(a.shape[0])])
        for y in range(a.shape[0]):
            for x in range(56, a.shape[1]):
                if k[y, x] == "h":
                    a[y, x] = 0
        for y in range(1, a.shape[0] - 1):
            for x in range(56, a.shape[1] - 1):
                if kind(a[y, x]) == "k" and not any(kind(a[y + dy, x + dx]) == "x" for dy in (-1, 0, 1) for dx in (-1, 0, 1)):
                    a[y, x] = 0
    if i in HEAD_FROM:               # her head made again from a frame where it is right (the user: "Fix her head here")
        a = swap_head(a, fr[HEAD_FROM[i]])
    if i <= 5:
        b, t = head(fr[i])
        x, y = HAIR[0] + (b - b0) - NOSE[0], HAIR[1] + (t - t0) - NOSE[1]
        hair = fr[i].copy()
        paste(a, x, y)
        nx = HAIR[0] + (b - b0)
        a[:, nx:nx + 3] = np.where(hair[:, nx:nx + 3, 3:4] > 0, hair[:, nx:nx + 3], a[:, nx:nx + 3]) if i <= 3 else a[:, nx:nx + 3]
    elif i <= 9:
        hx, hy = hand(a)             # pinched by its nose, so the plane runs on away from her face
        paste(a, hx - 1 - NOSE[0], hy - NOSE[1])
    if 6 <= i <= 9:                  # specks the lock left, in front of her (pieces under 8 px)
        from scipy import ndimage
        lab, n = ndimage.label(a[..., 3] > 0, structure=np.ones((3, 3)))
        for j in range(1, n + 1):
            m = lab == j
            if m.sum() < 8:
                a[m] = 0
    # (her hair drawn back over its nose in frames 0 to 3: those px are hers, not the plane's)
    MASK[(a[..., 3] == 0)] = 0
    for y in range(a.shape[0]):
        for x in range(a.shape[1]):
            if MASK[y, x] and not (a[y, x, :3] == UI[..., :3][UI[..., 3] > 0]).all(axis=1).any():
                MASK[y, x] = 0
    Image.fromarray(a).save(OUT / f"{i}.png")
    Image.fromarray(MASK, "L").save(OUT / f"own-{i}.png")
print("done")
