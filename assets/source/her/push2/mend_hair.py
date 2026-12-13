"""Her fringe in her push (the user, 2026-12-13: "glitches on her head/hair on most of the frames"): in six of the eight frames the front
of her hair had come apart, a hole in it and loose greys round it (the trolley cut out of the clip had been against it, `clean.py`).
Frame 0 has it whole: its fringe, columns 48 to 55, 10 rows from her head's top, on every frame at that frame's own height (her
head's, matched by her face). Run after `clean.py`; run again it changes nothing."""
from pathlib import Path
from PIL import Image
HERE = Path(__file__).resolve().parent
F = [Image.open(HERE / f"{i}.png").convert("RGBA") for i in range(8)]
X, Y = range(48, 56), range(26, 37)
def px(f, x, y): q = f.getpixel((x, y)); return q if q[3] else None
def height(f):
    """How much higher her head is than in frame 0: by her face and the back of her hair, none of the fringe."""
    return min((sum(px(F[0], x, y) != px(f, x, y + d) for x in range(38, 48) for y in range(27, 44)), abs(d), d) for d in range(-4, 5))[2]
fringe = {(x, y): F[0].getpixel((x, y)) for x in X for y in Y}
for i, f in enumerate(F):
    d = height(f); n = 0
    for (x, y), q in fringe.items():
        if f.getpixel((x, y + d)) != q and (q[3] or f.getpixel((x, y + d))[3]): n += 1
        f.putpixel((x, y + d), q)
    f.save(HERE / f"{i}.png"); print(i, "head", d, "px changed", n)
