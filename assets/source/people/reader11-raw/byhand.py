"""The user's own touches on frames 5 to 10 of tab-3 (cover-by-hand.png, numbered 2 to 7 there): the bluish specks between her back and the chair's
taken off. `user(f)` one of their frames, her alone; `fringe(her, dx)` the same by rule for the clip's other frames: what of the flat chair's edge is left
on her within a px of the game's backrest."""
from pathlib import Path
import numpy as np
from PIL import Image
from rough import piece
from sets import CHAIR, FLOOR, W, H
HERE = Path(__file__).resolve().parent
FRAMES, BOX, TOP, STEP = [5, 6, 7, 8, 9, 10], (46, 34, 106, 94), 14, 62


def user(f, built):
    """A frame of theirs: the built one, with what they changed."""
    from cover_sheet import sheet
    i = FRAMES.index(f)
    box = (i * STEP, TOP, i * STEP + 60, TOP + 60)
    theirs = np.array(Image.open(HERE / "cover-by-hand.png").convert("RGB").crop(box))
    ours = np.array(Image.open(HERE / "cover-sheet.png").convert("RGB").crop(box))
    a = np.array(built)
    for y, x in zip(*np.where((theirs != ours).any(-1))):
        c = tuple(int(v) for v in theirs[y, x])
        a[y + BOX[1], x + BOX[0]] = (0, 0, 0, 0) if c == (255, 0, 255) else (*c, 255)
    return Image.fromarray(a)


def fringe(her, dx):
    a = np.array(her)
    p = np.array(piece("patio-chair"))[..., 3] > 127
    x0, y0 = CHAIR + dx - p.shape[1] // 2, FLOOR - p.shape[0]
    back = np.zeros((H, W), bool)
    for y in range(17):                                  # (the backrest: above the arm)
        for x in range(p.shape[1]):
            if p[y, x] and x < 9:
                back[y0 + y, x0 + x] = True
    out = a.copy()
    for y in range(y0 - 2, y0 + 9):
        for x in range(max(x0 - 2, 1), x0 + 10):
            if a[y, x, 3] and not back[y, x] and back[y - 1:y + 2, x - 1:x + 2].any():
                r, g, b = [int(v) for v in a[y, x, :3]]
                if 130 < r + g + b < 520 and b >= r - 4:
                    out[y, x] = 0
    return Image.fromarray(out)


if __name__ == "__main__":          # (the rule against their hand)
    for f in FRAMES:
        b = Image.open(HERE / f"clips/tab-3/{f:02d}.png")
        u, r = np.array(user(f, b)), np.array(fringe(b, 0))
        o = np.array(b)
        print(f, "theirs", int((u != o).any(-1).sum()), "rule", int((r != o).any(-1).sum()), "differ", [(int(x), int(y)) for y, x in zip(*np.where((u != r).any(-1)))])
