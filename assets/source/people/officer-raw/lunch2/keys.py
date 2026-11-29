"""F9, made again with care (the user, 2026-11-29, of the cut-down first clip: "He still has three hands while he's
eating ... His face changes a few times ... He has two heads at some point ... Can we just carefully generate a
normal-looking animation based on my 'Let's simplify' description?").

**Staged so that it cannot go wrong the same way:** the tray rests on ONE hand, his near one, from first to last; his
other hand, from behind his body, lifts the lid and carries it back behind him (so it is gone), then brings the
sandwich to his mouth: never more than two arms. **His head is his standing picture's own, pixel for pixel, in every
frame** (`head()`), so his face cannot change. Short clips, each pinned to a still at both ends.

The stills, on an 80 x 72 canvas, his middle on its middle column (40), his feet on row 70, the lunch where she holds
it out (its middle 14 px ahead of his, its foot 31 px up):

- `stand.png`: his standing picture;
- `rough.png`: the same with the game's lunch at his chest (the edit's source);
- `k1.png`: he holds the tray on one palm (`k1-raw.png`: `edit_image_pro_flash`; the game's lunch laid back, his head his own);
- `k2.png`: the lid off, a sandwich on the tray (by rule from `k1.png`; the sandwich from the first clip's frames);
- `k4.png`: the tray empty; `k5.png`: the tray gone, his palm as it held it.

    python assets/source/people/officer-raw/lunch2/keys.py        (from the repo's root)
"""
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
W, H, MID, FLOOR = 80, 72, 40, 70
HEAD_ROWS = (10, 28)            # his cap and face, down to under his chin


def load(p):
    return np.array(Image.open(p).convert("RGBA"))


def head(frame, stand):
    """His head from his standing picture laid over a frame's: row by row, from the canvas's left to his face's own
    last pixel in that row. What a frame has further right (a hand, a sandwich at his mouth) stays."""
    out = frame.copy()
    for y in range(*HEAD_ROWS):
        xs = np.where(stand[y, :, 3] > 0)[0]
        if len(xs):
            out[y, :xs.max() + 1] = stand[y, :xs.max() + 1]
    return out


def main():
    stand = load(HERE / "stand.png")
    lunch = load(HERE.parent / "lunch/tray.png")
    lh, lw = lunch.shape[:2]
    lx, ly = MID + 14 - lw // 2, FLOOR + 1 - 31 - lh
    raw = load(HERE / "k1-raw.png")
    # (His body ends at column 45 where the lunch stands: the edit's own lunch, redrawn in other colours, is cleared
    # from column 46 on, and the game's laid there.)
    k = raw.copy()
    k[ly - 1:ly + lh, 46:] = 0
    # (And the two columns of his front edge the edit's tray lay across: his standing picture's own.)
    k[ly + lh - 4:ly + lh, 44:46] = stand[ly + lh - 4:ly + lh, 44:46]
    bare = head(k, stand)
    k1 = bare.copy()
    sub = k1[ly:ly + lh, lx:lx + lw]
    sub[lunch[..., 3] > 0] = lunch[lunch[..., 3] > 0]
    Image.fromarray(k1).save(HERE / "k1.png")
    # The tray alone (its four rows), for the pictures with the lid off.
    tray = np.zeros_like(lunch)
    tray[lh - 4:] = lunch[lh - 4:]
    k4 = bare.copy()
    sub = k4[ly:ly + lh, lx:lx + lw]
    sub[tray[..., 3] > 0] = tray[tray[..., 3] > 0]
    Image.fromarray(k4).save(HERE / "k4.png")
    Image.fromarray(bare).save(HERE / "k5.png")
    # The sandwich: the first clip's own (`../lunch/try-1/13.png`, columns 35 to 49, rows 32 to 36), on the tray's middle.
    old = load(HERE.parent / "lunch/try-1/13.png")
    sw = old[32:37, 35:50]
    k2 = k4.copy()
    sy, sx = ly + lh - 4 - sw.shape[0], MID + 14 - sw.shape[1] // 2
    sub = k2[sy:sy + sw.shape[0], sx:sx + sw.shape[1]]
    sub[sw[..., 3] > 0] = sw[sw[..., 3] > 0]
    Image.fromarray(k2).save(HERE / "k2.png")
    Image.fromarray(sw).save(HERE / "sandwich.png")
    pics = [stand, k1, k2, k4, bare]
    s = Image.new("RGBA", (len(pics) * 56, 66), (236, 227, 207, 255))
    for i, a in enumerate(pics):
        s.alpha_composite(Image.fromarray(a).crop((22, 6, 78, 72)), (i * 56, 0))
    s.resize((s.width * 6, s.height * 6), Image.NEAREST).save(ROOT / "docs/part-11-round-3/f9/keys.png")
    print("ok", (lx, ly), (sx, sy))


if __name__ == "__main__":
    main()
