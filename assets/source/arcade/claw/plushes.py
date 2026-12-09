"""The claw machine's six plushes, each its own whole picture (the user, 2026-12-09: "all of the plushes shall be drawn
separately, in complete. And this will allow us to properly grab any of them"): cut from tries/row-1.png (generated in a row
with gaps, styled on the heap the user approved) by its empty columns, into plush-<name>.png. Laid into a heap by the game:
a back row on the floor's back line, a front row on its front line. python plushes.py"""
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
# The bear's right eye was a brown stroke above it (the user: "Fix the bear's eye"): fur there, a dark eye level with the left one,
# as far right of the snout's middle as the left is left of it.
FUR, EYE = (191, 112, 80), (35, 30, 30)
MENDS = {"bear": {(11, 6): FUR, (11, 7): FUR, (12, 8): EYE}}
NAMES = ["bear", "dolphin", "duck", "bunny", "frog", "octopus"]
row = Image.open(HERE / "tries" / "row-1.png").convert("RGBA")
cols = [any(row.getpixel((x, y))[3] for y in range(row.height)) for x in range(row.width)]
runs, a = [], None
for x, c in enumerate(cols + [False]):
    if c and a is None:
        a = x
    if not c and a is not None:
        runs.append((a, x))
        a = None
assert len(runs) == len(NAMES), runs
for name, (a, b) in zip(NAMES, runs):
    piece = row.crop((a, 0, b, row.height))
    piece = piece.crop(piece.getbbox())
    for (x, y), c in MENDS.get(name, {}).items():
        piece.putpixel((x, y), c + (255,))
    piece.save(HERE / f"plush-{name}.png")
    print(name, piece.size)
