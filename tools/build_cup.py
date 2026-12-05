"""Deck 6's rolling cup (part 11's third round, 61; the user, 2026-12-02: "Roll a Coke cup with a straw in it (a look from
the top of the cup, it rolls on its side) here. Make it the tripping gag"; approved after eight rounds: "Take this entire
thing that I circled, and rotate it"): the chosen cup seen end-on, its lid with the straw on it turned as one picture
round the straw's hole, the cup's red side and its outline still, in `FRAMES` pictures over a whole turn (clockwise
rolling aft), into assets/source/things/drink-cup-NN.png, in their own colours, each on one canvas cut at the cup's
lowest row (tools/build_things.py keeps the canvas: `KEEP_CANVAS`). `Roller` (src/world/movers.js) shows the frame by the
px rolled over the cup's radius, as the gym's balls.

From assets/source/things/tries/deck6/cup-base-14.png and the straw drawn by rule as the approved preview drew it
(docs/part-11-round-3/deck6_preview.py's `cup_at`, the same code). **A little smaller since 2026-12-05** (the user: "shrink
a little bit the rolling coke, it is too large"): 14 px across, not 16; the lid PixelLab's clean-up of the old one
(`cup-base.png`, `cup_base.py` there) shrunk by majority (`cup-edit-14.png`), an outline row put back under its red side;
the straw 7 rows, not 9 (docs/part-11-round-3/deck6/leftovers/cup_preview.py).

**The user's touches: assets/source/things/drink-cup-by-hand.png**, the frames in one row at 1x, each in a cell of the
frames' canvas with a 2 px magenta gap, magenta (#FF00FF) empty: while it is there its frames are the ones written. Never
write it (`--write-by-hand` wrote it once, from the frames by rule, for the user to edit).
    python tools/build_cup.py"""
import math
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
LID = Image.open(ROOT / "assets/source/things/tries/deck6/cup-base-14.png").convert("RGBA")
BY_HAND = ROOT / "assets/source/things/drink-cup-by-hand.png"
MAGENTA, GAP = (255, 0, 255), 2
OUT = ROOT / "assets/source/things"
FRAMES = 32
LID_MID = (6.5, 7.0)          # (the straw's hole, in the base's px)
STRAW_ROWS = 7
STRAW_RED, STRAW_WHITE, STRAW_TIP, STRAW_END = (198, 39, 30, 255), (250, 248, 244, 255), (65, 48, 35, 255), (167, 36, 26, 255)
PAD = 2                        # (room round the lid for the straw's tip at any angle)
LID_R = 5.6                    # (the lid's disc inside the outline, px from the hole)


def straw_px(row, side):
    if row == 0:
        return STRAW_TIP
    if row >= STRAW_ROWS - 2:
        return STRAW_END
    return STRAW_RED if row % 2 == side else STRAW_WHITE


def straw_up():
    """The cup at rest, its whole straw pointing up (dotted red, one each step, left and right in turn), padded."""
    im = Image.new("RGBA", (LID.width + 2 * PAD, LID.height + 2 * PAD))
    im.alpha_composite(LID, (PAD, PAD))
    cx = LID_MID[0] + PAD
    for row in range(STRAW_ROWS):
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


def by_rule():
    frames = [cup_at(2 * math.pi * i / FRAMES) for i in range(FRAMES)]
    # (One canvas for all, cut at the lowest row any frame draws: it stands on its outline, which never turns.)
    low = max(f.getbbox()[3] for f in frames)
    return [f.crop((0, 0, f.width, low)) for f in frames]


def from_hand(w, h):
    """The user's frames, cut from their row (magenta empty)."""
    im = Image.open(BY_HAND).convert("RGBA")
    frames = []
    for i in range(FRAMES):
        f = im.crop((i * (w + GAP), 0, i * (w + GAP) + w, h))
        f.putdata([(0, 0, 0, 0) if c[:3] == MAGENTA else c for c in f.getdata()])
        frames.append(f)
    # (Set on the canvas's bottom row, all by one shift: the user's cups are a row shorter, "they have all to be shifted
    # one pixel down in order to make it look like it rolls on the ground level", 2026-12-05.)
    down = h - max(f.getbbox()[3] for f in frames)
    if down:
        moved = []
        for f in frames:
            g = Image.new("RGBA", f.size)
            g.alpha_composite(f.crop((0, 0, w, h - down)), (0, down))
            moved.append(g)
        frames = moved
    return frames


def main():
    frames = by_rule()
    w, h = frames[0].size
    if "--write-by-hand" in sys.argv:
        if BY_HAND.exists():
            sys.exit(f"{BY_HAND} is the user's: never written")
        sheet = Image.new("RGBA", (FRAMES * (w + GAP) - GAP, h), MAGENTA + (255,))
        for i, f in enumerate(frames):
            sheet.alpha_composite(f, (i * (w + GAP), 0))
        sheet.save(BY_HAND)
        print(f"wrote {BY_HAND} ({FRAMES} frames of {w} x {h}, {GAP} px apart)")
        return
    if BY_HAND.exists():
        frames = from_hand(w, h)
        print(f"(from the user's {BY_HAND.name})")
    for i, f in enumerate(frames):
        f.save(OUT / f"drink-cup-{i:02d}.png")
    print(f"{FRAMES} frames of {w} x {h} into {OUT}/drink-cup-NN.png")


if __name__ == "__main__":
    main()
