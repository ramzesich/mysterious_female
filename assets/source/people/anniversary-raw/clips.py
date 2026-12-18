"""The couple's frames mended and cut out of the green, into ../anniversary/: stand.png and hold/0.png (hand in hand), kiss/0..18.png
(up, the kiss held, down by the same frames), each cut to the two and their table. (Her laugh after the kiss, tries/laugh-s5, was
turned down: the user, 2026-12-18, "it looks terrible".)

By rule: the ground keyed; the chair's teal strewn over her hair and his suit taken from its neighbours; her open mouth, a black
hole, made dark red and no more than two rows; the glasses' green."""
import shutil
from pathlib import Path
import numpy as np
from PIL import Image
from clean import clean, key
H = Path(__file__).resolve().parent
KISS = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 12, 13, 5, 4, 3, 2, 1]
BOX = (9, 14, 78, 84)               # the chairs' outer edges; the floor at its foot


def mended(im):
    im, _ = clean(im); a = np.array(im).astype(int); ground = key(a)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    Y, X = np.mgrid[:88, :88]
    teal = ~ground & (b > r + 14) & (g > r + 10) & ((Y < 46) | ((X >= 24) & (X <= 67))) & ~((Y >= 48) & (Y <= 60) & (X >= 32) & (X <= 55) & (r > 120))
    for y, x in zip(*np.where(teal)):
        for d in ((0, -1), (0, 1), (-1, 0), (1, 0), (-1, -1), (1, 1), (0, -2), (0, 2)):
            q = y + d[0], x + d[1]
            if not teal[q] and not ground[q]: a[y, x] = a[q]; break
    # Her mouth: dark pixels under the nose's row, on skin.
    skin = (r > 150) & (r > b + 40) & (Y < 50) & (Y > 32) & (X < 40) & (X > 16)
    tip = [(x, -y) for y, x in zip(*np.where(skin))]
    n = 0
    if tip:
        nx = max(t[0] for t in tip); ny = min(-t[1] for t in tip if t[0] == nx)
        m = (a.max(2) < 60) & ~ground & (Y > ny) & (Y <= ny + 7) & (X > nx - 9) & (X <= nx)
        m &= (np.roll(skin, 1, 1) | np.roll(skin, 2, 1) | np.roll(skin, 1, 0) | np.roll(skin, -1, 0) | np.roll(skin, -1, 1))
        rows = sorted(set(np.where(m)[0]))
        for i, y in enumerate(rows):
            for x in np.where(m[y])[0]: a[y, x] = (132, 30, 40) if i < 2 else (206, 128, 98); n += 1
    out = np.zeros((88, 88, 4), np.uint8); out[..., :3] = a; out[..., 3] = np.where(ground, 0, 255); out[ground] = 0
    return Image.fromarray(out), int(teal.sum()), n


if __name__ == "__main__":
    out = H.parent / "anniversary"
    shutil.rmtree(out, ignore_errors=True)
    for clip, ks in (("hold", [0]), ("kiss", KISS)):
        (out / clip).mkdir(parents=True)
        for i, k in enumerate(ks):
            mended(Image.open(H / "tries" / "kiss-s5" / f"{k:02d}.png"))[0].crop(BOX).save(out / clip / f"{i}.png")
    shutil.copy(out / "hold" / "0.png", out / "stand.png")
