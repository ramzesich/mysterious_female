"""The tug (tries/tug2.png) with its pole of a towel replaced by the flat shape of a real one: gathered in their fists, spread to
15 px between them, its top straight, its stripes along it, drawn together to the fists. towel-rough-<colour>.png, for the redraw.

    python assets/source/people/towelwar-raw/towel_rough.py"""
import math
from pathlib import Path
from PIL import Image
HERE = Path(__file__).resolve().parent
X0, X1, TOP = 38, 90, 32
COLS = {"yellow": ((250, 196, 50), (255, 250, 235)), "navy": ((52, 66, 130), (248, 248, 255)), "red": ((206, 56, 62), (255, 248, 244))}
LINE = (30, 24, 38, 255)
# The ship's own deck towel, from the user's photo (2026-12-13): mint-green and white stripes along it, white borders.
MINT, WHITE = (72, 182, 154), (250, 252, 250)
SHIP = [WHITE] * 2 + [MINT] * 3 + [WHITE] * 3 + [MINT] * 3 + [WHITE] * 2
src = Image.open(HERE / "tries/tug2.png").convert("RGBA")
for y in range(30, 40):
    for x in range(X0, X1 + 1):
        src.putpixel((x, y), (0, 0, 0, 0))
for n, (c1, c2) in COLS.items():
    im = src.copy()
    for x in range(X0, X1 + 1):
        e = min(x - X0, X1 - x)
        h = 5 + round(10 * math.sin(min(1, e / 12) * math.pi / 2))      # its depth at this column
        for k in range(h):
            s = int(k / h * 7)
            c = LINE if k in (0, h - 1) else (c1 if s % 2 == 0 else c2) + (255,)
            im.putpixel((x, TOP + 1 + k), c)
    im.save(HERE / f"towel-rough-{n}.png")

im = src.copy()
for x in range(X0, X1 + 1):
    e = min(x - X0, X1 - x)
    h = 5 + round(10 * math.sin(min(1, e / 12) * math.pi / 2))
    for k in range(h):
        c = LINE if k in (0, h - 1) else SHIP[round((k - 1) * 12 / max(1, h - 3))] + (255,)
        im.putpixel((x, TOP + 1 + k), c)
im.save(HERE / "towel-rough-ship.png")
