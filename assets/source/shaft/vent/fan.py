"""The fan's frames from its generated picture (tries/turned-3.png): its ring, hub and place are the picture's; what turns, the
blades, is drawn by rule at each angle on the ring's own oval, in the picture's tones, with the guard's wires over them.

    python assets/source/shaft/vent/fan.py      writes fan-slow-<n>.png (a quarter turn in 8) and fan-fast-<n>.png (4)
"""
import math
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
CX, CY, RX, RY = 17.5, 28.0, 9.4, 18.0          # the oval inside the ring
DARK, BLADE, EDGE, LIT = (20, 17, 26), (74, 82, 100), (46, 50, 66), (128, 142, 160)
WIRE, WIRE_LO = (150, 164, 180), (98, 110, 130)


def inside(x, y):
    u, v = (x + .5 - CX - .5) / RX, (y + .5 - CY - .5) / RY
    return u, v, math.hypot(u, v)


def wires(px, W, H):
    """The guard: two rings and four spokes, on the same oval."""
    for r in (0.5, 0.78):
        for k in range(400):
            a = k / 400 * 2 * math.pi
            x, y = round(CX + RX * r * math.cos(a)), round(CY + RY * r * math.sin(a))
            px[x, y] = WIRE if math.sin(a) < 0.2 else WIRE_LO
    for k in range(4):
        a = k * math.pi / 2
        for i in range(40):
            r = i / 40 * 0.98
            px[round(CX + RX * r * math.cos(a)), round(CY + RY * r * math.sin(a))] = WIRE if k in (1, 3) or math.sin(a) < 0 else WIRE_LO
    for x in range(16, 20):
        for y in range(25, 32):
            if abs(x - 17.5) + abs(y - 28) / 2 < 2.6:
                px[x, y] = (176, 188, 200) if y < 28 else (110, 122, 142)


def frame(turn, fast):
    im = Image.open(HERE / "tries" / "turned-3.png").convert("RGB")
    px = im.load()
    for y in range(8, 50):
        for x in range(6, 30):
            u, v, r = inside(x, y)
            if r > 0.93:
                continue
            a = math.atan2(v, u) - turn + 0.5 * r          # (the blades swept back)
            k = (a % (math.pi / 2)) / (math.pi / 2)
            if fast:
                # (a blur: the disc's even tone, its streaks going round)
                s = 0.5 + 0.5 * math.cos(2 * math.pi * k)
                px[x, y] = tuple(round(c0 + (c1 - c0) * (0.35 + 0.6 * s)) for c0, c1 in zip(DARK, BLADE))
            else:
                px[x, y] = LIT if k < 0.09 else BLADE if k < 0.45 else EDGE if k < 0.55 else DARK
    wires(px, *im.size)
    for x in range(28, 33):              # (a spoke's end the picture has past its ring)
        px[x, 28] = px[x, 27]
    return im


if __name__ == "__main__":
    for n in range(8):
        frame(n / 8 * math.pi / 2, False).save(HERE / f"fan-slow-{n}.png")
    for n in range(4):
        frame(n / 4 * math.pi / 2, True).save(HERE / f"fan-fast-{n}.png")
