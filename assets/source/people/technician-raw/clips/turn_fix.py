"""The technician's swivel mended by rule (row 83, 2026-12-03), after the user's two notes on typing ("His hands are
inside his table"; "his chair's legs have moving pixels. That shouldn't happen"):
  - the chair's base (rows 57 on, x 12 to 45) is frame 0's in every frame and in his forward picture: his forward
    picture was his aft one mirrored, so its five-star base was the mirror and swapped in over the last frames;
  - his hands are never lower than the keyboard's top row (31) over the desk (x 37 on): where a frame has them lower,
    his hand's pixels there go up by the difference (the generator's frames 1 to 4, by 1 to 2 px).

    python turn_fix.py turn-5        (from this folder; also writes start-fwd-v3.png)
    python turn_fix.py turn-6 --base (the base only: his hands go down to his knees, under the desk, as he turns)
"""
import sys
from pathlib import Path
from PIL import Image

import cut

HERE = Path(__file__).resolve().parent
BASE = (12, 57, 46, 64)
KEYS, DESK_X = 31, 37


def navy(c):
    r, g, b, a = c
    return a and b > r + 15 and b > 60


def skin(c):
    r, g, b, a = c
    return a and r > 140 and r > b + 40 and g < r


def lift(im):
    px = im.load()
    pts = [(x, y) for y in range(22, 40) for x in range(DESK_X, 50) if skin(px[x, y])]
    low = max((y for _, y in pts), default=KEYS)
    d = low - KEYS
    if d <= 0:
        return im, 0
    out = im.copy()
    op = out.load()
    hand = {(x, y): px[x, y] for y in range(22, low + 2) for x in range(DESK_X - 1, 50)
            if px[x, y][3] and not navy(px[x, y]) and any(skin(px[x + i, y + j]) for i in (-1, 0, 1) for j in (-1, 0, 1)
                                                           if 0 <= x + i < 64 and 0 <= y + j < 64)}
    for p in hand:
        op[p] = (0, 0, 0, 0)
    for (x, y), c in hand.items():
        k = d if x >= DESK_X else max(0, d - 1)
        op[x, y - k] = c
    # (What his hand left uncovered there: the frame's own pixels under it, if any were his trousers, stay.)
    for (x, y) in hand:
        if not op[x, y][3] and (x, y + 1) in hand and False:
            pass
    return out, d


if __name__ == "__main__":
    clip = HERE / sys.argv[1]
    f0 = Image.open(clip / "0.png").convert("RGBA")
    base = f0.crop(BASE)
    for f in sorted(clip.glob("*.png"), key=lambda p: int(p.stem)):
        im = Image.open(f).convert("RGBA")
        im, d = (im, 0) if "--base" in sys.argv else lift(im)
        im.paste(Image.new("RGBA", base.size), BASE[:2])
        im.alpha_composite(base, BASE[:2])
        im.save(f)
        print(f.stem, "hands up", d)
    if "--base" in sys.argv:
        sys.exit()
    fwd = cut.cut(Image.open(HERE / "start-fwd-v2.png"))
    fwd.paste(Image.new("RGBA", base.size), BASE[:2])
    fwd.alpha_composite(base, BASE[:2])
    fwd.save(HERE / "start-fwd-v3.png")
