"""The sit-down clip (the user, 2026-12-05), from try b5 (seed 5, toward the end pose moved 11 px aft so that she sits
where she squats): frame 1 left out (the same as frame 0, her stand), frames 13 to 16 left out (the leg 3 px longer
than the approved pose, then held), and the last frame the approved end pose itself (end-cut.png). Strays the cut
kept are cleared by rule: a green pixel; once she is down (frame 9 on), anything under her seat behind her leg (the
bed's top redrawn); anything not dark right of her hair (the picture's frame redrawn). Writes clip/NN.png, 13
frames, 128 x 128 as they stand in the room facing left; and east/NN.png, her sheet's sources: turned to face east
and cut to her 84 px cell, its columns those of her standing frame's cell (make_start.py's CELL_AT) and its rows
from canvas row 9 to row 92, her hanging foot's lowest, on the cell's bottom row: her standing feet (canvas 80) are
then 12 rows up, and the game draws the clip 12 px lower (`BED_SIT.under` in src/world/finale.js)."""
from pathlib import Path
import numpy as np
from PIL import Image

HERE = Path(__file__).parent
TRY = "b5"
CELL_X = 164 - 112                              # her standing cell's left column in the canvas (make_start.py)
ROW0, FOOT = 9, 92                              # the cell's top row in the canvas, and its bottom (her hanging foot)
SOURCE = [0, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12]


def mended(i):
    a = np.asarray(Image.open(HERE / f"cut/{TRY}/{i:02d}.png").convert("RGBA")).copy()
    if i == 0:
        return Image.fromarray(a), 0
    c = a[..., :3].astype(int)
    on = a[..., 3] > 0
    stray = on & (c[..., 1] > c[..., 0] + 5) & (c[..., 1] > c[..., 2] + 5)
    light = c.sum(2) >= 200
    stray[:, 101:] |= on[:, 101:] & light[:, 101:]
    if i >= 9:
        stray[80:, 88:] |= on[80:, 88:]
    a[stray] = 0
    return Image.fromarray(a), int(stray.sum())


if __name__ == "__main__":
    out = HERE / "clip"
    for f in out.glob("*.png"):
        f.unlink()
    out.mkdir(exist_ok=True)
    for k, i in enumerate(SOURCE):
        img, n = mended(i)
        img.save(out / f"{k:02d}.png")
        if n:
            print("frame", i, "strays cleared", n)
    Image.open(HERE / "end-cut.png").save(out / f"{len(SOURCE):02d}.png")
    east = HERE / "east"
    east.mkdir(exist_ok=True)
    x0 = 127 - (CELL_X + 83)                    # her cell's left column once turned
    for k in range(len(SOURCE) + 1):
        img = Image.open(out / f"{k:02d}.png").transpose(Image.FLIP_LEFT_RIGHT)
        assert not np.asarray(img)[:ROW0, :, 3].any() and not np.asarray(img)[FOOT + 1:, :, 3].any()
        img.crop((x0, ROW0, x0 + 84, FOOT + 1)).save(east / f"{k:02d}.png")
    print(len(SOURCE) + 1, "frames")
