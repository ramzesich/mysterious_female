"""La Cucina's wheel of parmesan, rolling (part 11's third round, 36; the user, 2026-11-29: "A wheel of parmesan";
of the first clip, "rolling, its dark grey label changes forms"; of the candidates, "Use W3 as a base, add a cut out
triangle, like a cheese wheel has").

The disc is one generated picture (`assets/source/things/tries/step3/cheese.png`, 20 x 19; its job in
docs/part-11-round-3-log.md). In every frame its outline, rim and light stay as they are: a wheel rolling in a side
view turns in the picture's own plane, and the light does not turn (as the gym's balls, tools/build_gym_ball.py). Its
own stamped ring and label are taken off the face, and drawn on it at each of FRAMES angles of a whole turn:

- two rings of dots, each dot one px **moved** round the middle, never redrawn (a mark redrawn at each angle was another
  shape each time: the first clip's label);
- a slice cut out from the middle to the rim, the same angle in every frame, its two sides in the outline's colour.

Writes `assets/source/things/cheese-wheel-<nn>.png` (the things build takes them as they are, `OWN_COLOURS`).
    python tools/build_cheese_wheel.py
Then `python tools/build_things.py`. Played by `Roller` with `thing: "wheel"` (`Roller.WHEEL` in src/world/movers.js).
"""
import math
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "assets/source/things/tries/step3/cheese.png"
OUT = ROOT / "assets/source/things"
FRAMES = 16
FACE, SHADE = (0xd6, 0xb6, 0x6b), (0xcd, 0xa9, 0x66)
DOT, BROWN, EDGE = (0x7a, 0x49, 0x47), (0x95, 0x6a, 0x5a), (0x46, 0x38, 0x2c)
# (The generated disc's own marks, by their colours: its dotted ring 5 to 8 px out, its label.)
RING_COLOURS = {(0x7a, 0x49, 0x47), (0xac, 0x87, 0x67), (0x85, 0x56, 0x4e), (0x95, 0x6a, 0x5a)}
LABEL_COLOURS = {(0xa3, 0x98, 0x8f), (0xda, 0xd1, 0xc3), (0x61, 0x61, 0x6a), (0x50, 0x51, 0x5b), (0xcb, 0xc0, 0xb4), (0xb3, 0xa7, 0x9c), (0xb3, 0xa1, 0x85)}
RINGS = ((9, 6.6, DOT), (5, 3.2, BROWN))        # dots, px from the middle, colour
SLICE = math.radians(27)                        # half the cut's angle: a slice of 54 degrees
SLICE_AT = -math.pi / 2                         # where the cut points in frame 0: up


def bare():
    im = Image.open(SRC).convert("RGBA")
    im = im.crop(im.getbbox())
    px = im.load()
    w, h = im.size
    cx, cy = (w - 1) / 2, (h - 1) / 2
    for y in range(h):
        for x in range(w):
            p = px[x, y]
            r = math.hypot(x - cx, y - cy)
            if p[3] and ((p[:3] in RING_COLOURS and 4.5 < r < 8.2) or p[:3] in LABEL_COLOURS):
                px[x, y] = (SHADE if x > cx + 3 and r > 5 else FACE) + (255,)
    return im


def frame(base, i):
    a = 2 * math.pi * i / FRAMES
    f = base.copy()
    q = f.load()
    w, h = f.size
    cx, cy = (w - 1) / 2, (h - 1) / 2
    for n, r, colour in RINGS:
        for k in range(n):
            t = a + 2 * math.pi * k / n
            x, y = round(cx + r * math.cos(t)), round(cy + r * math.sin(t))
            if 0 <= x < w and 0 <= y < h and q[x, y][3]:
                q[x, y] = colour + (255,)
    gone = set()
    for y in range(h):
        for x in range(w):
            dx, dy = x - cx, y - cy
            if not q[x, y][3] or math.hypot(dx, dy) < 0.8:
                continue
            d = (math.atan2(dy, dx) - a - SLICE_AT + math.pi) % (2 * math.pi) - math.pi
            if abs(d) <= SLICE:
                gone.add((x, y))
    for x, y in gone:
        q[x, y] = (0, 0, 0, 0)
    for x, y in gone:
        for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if 0 <= nx < w and 0 <= ny < h and q[nx, ny][3]:
                q[nx, ny] = EDGE + (255,)
    return f


def main():
    base = bare()
    for i in range(FRAMES):
        # (Each on the disc's own canvas, `KEEP_CANVAS` in tools/build_things.py: trimmed to what is left of it, the
        # wheel would hop as its slice comes round to the floor.)
        frame(base, i).save(OUT / f"cheese-wheel-{i:02d}.png")
    print(f"wrote {FRAMES} pictures, {base.width} x {base.height}, to {OUT}")


if __name__ == "__main__":
    main()
