"""CB's clips, their start pictures (2026-12-06): on a green copy of the bay (the stack as the world shows it, CJ, its
corner as the world's flutter frame at the hit), she in her own built sheet's run frame (assets/sprites/her.png), her
front at the flap's reach (flutter-1's tip), feet on the floor row. Canvas 256 x 96: the tarp's canvas at (64, 16), so
the floor is row 95 and the stack's front x 164. One picture per phase of her run (`run` frames 0, 2, 4, 6) and the
set alone (`set.png`: green, the stack with no corner) that the clips are cut against.

    python assets/source/things/tarp/gag/start.py"""
import json
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
TARP = HERE.parent
ROOT = HERE.parents[4]
GREEN = (0, 200, 0)
OX, OY = 64, 16
W, H = 256, 96
TIP = OX + 2                     # flutter-1's reach in this canvas
meta = json.load(open(ROOT / "assets/sprites/her.json"))
sheet = Image.open(ROOT / "assets/sprites/her.png").convert("RGBA")
CELL, COLS = meta["cell"], meta["cols"]


def her(clip, i):
    n = meta["anims"][clip][i]
    return sheet.crop(((n % COLS) * CELL, (n // COLS) * CELL, (n % COLS + 1) * CELL, (n // COLS + 1) * CELL))


def front_of(cell):
    """Her front: the right-most column with her pixels at her chest's rows (she faces east)."""
    px = cell.load()
    xs = [x for x in range(CELL) for y in range(30, 55) if px[x, y][3]]
    return max(xs)


def main():
    bare = Image.open(TARP / "board-bare.png").convert("RGBA")
    flap = Image.open(TARP / "frames" / "flutter-1.png").convert("RGBA")
    st = Image.new("RGBA", (W, H), GREEN + (255,))
    st.alpha_composite(bare, (OX, OY))
    st.convert("RGB").save(HERE / "set.png")
    for i in (0, 2, 4, 6):
        f = her("run", i)
        left = TIP - front_of(f)
        im = Image.new("RGBA", (W, H), GREEN + (255,))
        im.alpha_composite(flap, (OX, OY))
        im.alpha_composite(f, (left, H - CELL))
        im.convert("RGB").save(HERE / f"start-run{i}.png")
        print(i, "her cell left", left)


if __name__ == "__main__":
    main()
