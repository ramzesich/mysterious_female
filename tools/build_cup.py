"""Deck 6's rolling cup (part 11's third round, 61; the user, 2026-12-02: "Roll a Coke cup with a straw in it (a look from
the top of the cup, it rolls on its side) here. Make it the tripping gag"; approved after eight rounds: "Take this entire
thing that I circled, and rotate it"): the chosen cup seen end-on, its lid with the straw on it turned as one picture
round the straw's hole, the cup's red side and its outline still, in `FRAMES` pictures over a whole turn (clockwise
rolling aft), into assets/source/things/drink-cup-NN.png, in their own colours, each on one canvas cut at the cup's
lowest row (tools/build_things.py keeps the canvas: `KEEP_CANVAS`). `Roller` (src/world/movers.js) shows the frame by the
px rolled over the cup's radius, as the gym's balls.

From assets/source/things/tries/deck6/cup-base.png (`cup_base.py` there: the chosen try, made even, its straw out, the
lid's pattern where it was) and the straw drawn by rule as the approved preview drew it
(docs/part-11-round-3/deck6_preview.py's `cup_at`, the same code).
    python tools/build_cup.py"""
import math
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
LID = Image.open(ROOT / "assets/source/things/tries/deck6/cup-base.png").convert("RGBA")
OUT = ROOT / "assets/source/things"
FRAMES = 32
LID_MID = (7.5, 8.0)          # (the straw's hole, in the base's px)
STRAW_RED, STRAW_WHITE, STRAW_TIP, STRAW_END = (198, 39, 30, 255), (250, 248, 244, 255), (65, 48, 35, 255), (167, 36, 26, 255)
PAD = 2                        # (room round the lid for the straw's tip at any angle)
LID_R = 6.6                    # (the lid's disc inside the outline, px from the hole)


def straw_px(row, side):
    if row == 0:
        return STRAW_TIP
    if row >= 7:
        return STRAW_END
    return STRAW_RED if row % 2 == side else STRAW_WHITE


def straw_up():
    """The cup at rest, its whole straw pointing up (dotted red, one each step, left and right in turn), padded."""
    im = Image.new("RGBA", (LID.width + 2 * PAD, LID.height + 2 * PAD))
    im.alpha_composite(LID, (PAD, PAD))
    cx = LID_MID[0] + PAD
    for row in range(0, 9):
        for side, x in ((0, int(cx - 0.5)), (1, int(cx + 0.5))):
            im.putpixel((x, row + PAD), straw_px(row, side))
    return im


def keep(c):
    """What stays when the lid turns: the cup's red side and the dark outline."""
    return c[3] and ((c[0] > 120 and c[1] < 110) or max(c[:3]) < 90)


REST = straw_up()
BASE = Image.new("RGBA", REST.size)
BASE.alpha_composite(LID, (PAD, PAD))


def cup_at(ang):
    """The lid with its straw turned by `ang` (radians, clockwise) round the hole, as one picture: each px's middle turned
    back round the hole's middle (a px corner) to where it was at rest; from the lid without its straw."""
    src, im = REST, BASE.copy()
    C = (LID_MID[0] + 0.5 + PAD, LID_MID[1] + PAD)
    ca, sa = math.cos(-ang), math.sin(-ang)
    tip_cols = (int(LID_MID[0] - 0.5) + PAD, int(LID_MID[0] + 0.5) + PAD)
    for y in range(im.height):
        for x in range(im.width):
            dx, dy = x + 0.5 - C[0], y + 0.5 - C[1]
            sx, sy = math.floor(C[0] + dx * ca - dy * sa), math.floor(C[1] + dx * sa + dy * ca)
            if not (0 <= sx < src.width and 0 <= sy < src.height):
                continue
            inside = dx * dx + dy * dy <= LID_R ** 2 and not keep(BASE.getpixel((x, y)))
            sdx, sdy = sx + 0.5 - C[0], sy + 0.5 - C[1]
            from_lid = sdx * sdx + sdy * sdy <= LID_R ** 2 and not keep(BASE.getpixel((sx, sy)))
            tip = sx in tip_cols and sy - PAD <= 1
            if (inside and from_lid) or (tip and not inside):
                im.putpixel((x, y), src.getpixel((sx, sy)))
    return im


def main():
    frames = [cup_at(2 * math.pi * i / FRAMES) for i in range(FRAMES)]
    # (One canvas for all, cut at the lowest row any frame draws: it stands on its outline, which never turns.)
    low = max(f.getbbox()[3] for f in frames)
    for i, f in enumerate(frames):
        f.crop((0, 0, f.width, low)).save(OUT / f"drink-cup-{i:02d}.png")
    print(f"{FRAMES} frames of {frames[0].width} x {low} into {OUT}/drink-cup-NN.png")


if __name__ == "__main__":
    main()
