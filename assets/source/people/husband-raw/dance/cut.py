"""The couple's dance at Bliss (the user, 2026-12-02: her husband joins her dance after his book, "Partner moves"): the
three together-parts, PixMiniMax from `start-green-built.png` (her built front frame and his front still, side by side
on green, 132 x 100, the floor at row 93) back to the same picture, seed 3 (`twirl-c`, `disco-c`, `hands-c`; the first
tries `-a`/`-b` from her source still and the `-d` ones not used: the source's colours are not the game's, and `-b`, `-d`
flickered their ground). Cut by the green, every frame, into `clips/<part>/<n>.png`.

    python assets/source/people/husband-raw/dance/cut.py
"""
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
PARTS = {"twirl": "twirl-c", "disco": "disco-c", "hands": "hands-c"}


def cut(im):
    a = np.array(im.convert("RGBA")).astype(int)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    # (Its fringe too: neither of them has any green; a pixel where green leads is the ground or blended with it.)
    ground = g - np.maximum(r, b) > 12
    a[ground, 3] = 0
    # (The outline's pixels blended with the green, green still a little ahead: the darkest neighbour that is not, its
    # outline's colour; none such, gone. Left green-grey they showed as pale specks round her on Bliss's dark floor: the
    # user, 2026-12-02, "There are stray pixels, mostly around her".)
    op = a[..., 3] > 0
    tinge = op & (a[..., 1] - np.maximum(a[..., 0], a[..., 2]) > 3)      # (white and greys have green level: not them)
    for y, x in zip(*np.nonzero(tinge)):
        best = None
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                yy, xx = y + dy, x + dx
                if (dy or dx) and 0 <= yy < a.shape[0] and 0 <= xx < a.shape[1] and op[yy, xx] and not tinge[yy, xx]:
                    c = a[yy, xx, :3]
                    if best is None or c.sum() < best.sum():
                        best = c
        if best is None:
            a[y, x, 3] = 0
        else:
            a[y, x, :3] = best
    return Image.fromarray(a.astype(np.uint8))


# (Tried and turned down, 2026-12-02: the user, "carefully inspect every frame of their dance and look for: 1. Stray
# pixels. 2. Pixels that suddenly change color"; every pixel snapped to their own colours, a lone pixel's colour by its
# neighbours, one material alone in another, a pixel changing for one or two frames set back: "No, doesn't work. It's
# worse in some parts now." The user mends the frames by hand: `couple-by-hand.png`, magenta empty, written once from
# these clips; tools/build_couple.py builds from it. No tool writes it.)


def main():
    for part, src in PARTS.items():
        out = HERE / "clips" / part
        out.mkdir(parents=True, exist_ok=True)
        for i in range(33):
            cut(Image.open(HERE / src / "raw" / f"{i}.png")).save(out / f"{i}.png")
    print("ok")


if __name__ == "__main__":
    main()
