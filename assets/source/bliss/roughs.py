"""Bliss's pieces drawn flat by rule at the game's size, for PixelLab to redraw in place (README.md).

The room: deck 6, 110 to 124 m, 672 px wide, 128 px from the ceiling to the floor. The stage's picture is 192 px wide, its
left edge at world x 6167. No star lights in its curtain and plain white lamps: the game draws the lights and colours the lamps.
"""
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).parent
H = 128


def stage():
    im = Image.new("RGB", (192, H), (58, 46, 74))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 191, 6), fill=(30, 26, 36))
    x0, x1 = 13, 178                                    # the stage's front, between the crew door's card reader and the bar
    d.rectangle((x0, 22, x1, H - 1), fill=(104, 86, 136))
    d.rectangle((x0, 22, x0, H - 1), fill=(72, 58, 98)), d.rectangle((x1, 22, x1, H - 1), fill=(72, 58, 98))
    # Two dark panels in copper frames.
    for a, b in ((x0 + 4, x0 + 14), (x1 - 14, x1 - 4)):
        d.rectangle((a, 32, b, 114), fill=(176, 104, 66)), d.rectangle((a + 1, 33, b - 1, 113), fill=(38, 28, 48))
    # The opening: a black velvet curtain in soft folds, a lit copper edge over it.
    a, b = x0 + 18, x1 - 18
    d.rectangle((a, 27, b, H - 8), fill=(22, 17, 33))
    for x in range(a, b, 9):
        d.rectangle((x, 30, x + 2, H - 9), fill=(32, 25, 47))
    d.rectangle((a - 1, 25, b + 1, 26), fill=(224, 168, 112))
    # Lilac curtains gathered to the sides with a tie-back.
    for s, e in ((a, 1), (b, -1)):
        for y in range(27, H - 7):
            n = 24 - (y - 27) * 17 / 46 if y < 73 else 7 + min(5, (y - 73) * .25)
            for k in range(int(n)):
                c = ((196, 178, 218), (172, 150, 200), (140, 118, 172))[int((k * 9 / max(6, n))) % 3]
                d.point((s + e * k, y), fill=c)
        t = (s, 72, s + e * 8, 74)
        d.rectangle((min(t[0], t[2]), 72, max(t[0], t[2]), 74), fill=(214, 160, 96))
    # The stage's low front with a lit edge.
    d.rectangle((x0, H - 8, x1, H - 1), fill=(38, 32, 48)), d.rectangle((x0, H - 8, x1, H - 8), fill=(150, 128, 178))
    # The black recess over it with its bar and lamps (a gap where the disco ball hangs, 44).
    d.rectangle((2, 0, 189, 21), fill=(17, 14, 22)), d.rectangle((2, 21, 189, 21), fill=(74, 64, 92))
    d.rectangle((4, 3, 187, 4), fill=(78, 74, 90))
    for i, x in enumerate((14, 70, 88, 106, 124, 142, 160, 178)):
        d.rectangle((x - 1, 5, x + 1, 7), fill=(78, 74, 90))
        lean = (-2, 0, 2)[i % 3]
        d.rectangle((x - 4 + lean // 2, 8, x + 4 + lean // 2, 15), fill=(62, 58, 74))
        d.rectangle((x - 3 + lean // 2, 8, x - 2 + lean // 2, 15), fill=(96, 92, 110))
        d.rectangle((x - 3 + lean, 16, x + 3 + lean, 18), fill=(240, 240, 246))
    return im

PLUM, SEAM = (58, 46, 74), (52, 41, 67)


def wall(d, w):
    """The plum wall: a dark ceiling band with small downlights, a skirting."""
    d.rectangle((0, 0, w - 1, H - 1), fill=PLUM)
    for x in range(0, w, 48):
        d.line((x, 10, x, H - 6), fill=SEAM)
    d.rectangle((0, 0, w - 1, 5), fill=(34, 30, 40)), d.rectangle((0, 6, w - 1, 9), fill=(26, 23, 28))
    for x in range(24, w, 48):
        d.rectangle((x - 2, 4, x + 2, 5), fill=(255, 226, 170))
    d.rectangle((0, H - 5, w - 1, H - 1), fill=(26, 23, 28))


def swirl(d, x0, y0, w, h, seed, bg, cols):
    d.rectangle((x0, y0, x0 + w - 1, y0 + h - 1), fill=(206, 200, 196)), d.rectangle((x0 + 2, y0 + 2, x0 + w - 3, y0 + h - 3), fill=bg)
    cx, cy = x0 + w / 2, y0 + h / 2
    for k in range(9):
        p = [(cx + (w / 2 - 6) * math.sin(t / 9 + k * .28 + seed), cy + (h / 2 - 5) * math.sin(t / 5.5 + k * .2 + seed * 2)) for t in range(26)]
        d.line(p, fill=cols[k % len(cols)], width=2 if k % 3 == 0 else 1)


def room():
    """A bay of the wall: a bronze column and the two paintings of swirling ribbons."""
    im = Image.new("RGB", (240, H))
    d = ImageDraw.Draw(im)
    wall(d, 240)
    for i in range(16):
        k = 1 - abs(i - 5) / 12
        d.line((16 + i, 10, 16 + i, H - 8), fill=tuple(int(a + (b - a) * k) for a, b in zip((38, 34, 38), (146, 128, 112))))
    d.rectangle((15, 8, 32, 12), fill=(24, 22, 26)), d.rectangle((15, H - 8, 32, H - 1), fill=(24, 22, 26))
    swirl(d, 60, 30, 50, 38, 1.0, (98, 74, 92), ((34, 26, 44), (206, 190, 204), (132, 104, 142)))
    swirl(d, 140, 30, 50, 38, 2.3, (228, 222, 216), ((50, 42, 66), (136, 112, 160), (30, 26, 40)))
    return im


def bar():
    """The bar's hatch in the wall, its shutter half up, and the counter before it."""
    im = Image.new("RGB", (96, H))
    d = ImageDraw.Draw(im)
    wall(d, 96)
    d.rectangle((10, 32, 85, 100), fill=(150, 124, 104)), d.rectangle((12, 34, 83, 100), fill=(30, 24, 34))
    for y in range(34, 48, 3):
        d.rectangle((12, y, 83, y + 1), fill=(184, 180, 190)), d.line((12, y + 2, 83, y + 2), fill=(112, 108, 122))
    for y, hs in ((72, (14, 17, 15, 17, 13, 16, 17, 14, 16, 15)), (94, (16, 13, 17, 15, 16, 14, 17, 16, 13, 16))):
        d.rectangle((14, y, 81, y + 1), fill=(172, 120, 72))
        for i, h in enumerate(hs):
            c = ((74, 128, 88), (196, 128, 52), (164, 186, 206), (146, 50, 58), (220, 200, 140))[(i * 3 + y) % 5]
            x = 16 + i * 7
            d.rectangle((x, y - h + 5, x + 3, y - 1), fill=c), d.rectangle((x + 1, y - h, x + 2, y - h + 5), fill=c)
    d.rectangle((8, 90, 87, 93), fill=(214, 206, 200)), d.rectangle((11, 94, 84, H - 1), fill=(58, 34, 38))
    for x in range(14, 84, 18):
        d.rectangle((x, 98, x + 14, 120), fill=(84, 48, 48)), d.rectangle((x + 2, 100, x + 12, 118), fill=(68, 40, 42))
    d.rectangle((11, 123, 84, 124), fill=(196, 148, 84))
    return im


def seats():
    """On transparency: the burgundy velvet sofa, the tub chair side-on (facing east) and the little round table."""
    im = Image.new("RGBA", (128, 40))
    d = ImageDraw.Draw(im)
    f = 37
    a, b, c = (70, 20, 32), (104, 32, 46), (136, 48, 60)
    d.rectangle((2, f - 30, 69, f - 3), fill=b), d.rectangle((2, f - 31, 69, f - 29), fill=c)
    for y in (f - 25, f - 20):
        for x in range(12 + (y % 2) * 4, 62, 8):
            d.point((x, y), fill=a)
    d.rectangle((9, f - 15, 62, f - 10), fill=c), d.rectangle((9, f - 9, 62, f - 3), fill=b), d.line((35, f - 15, 35, f - 10), fill=a)
    for x in (2, 62):
        d.rectangle((x, f - 22, x + 7, f - 3), fill=a), d.rectangle((x, f - 23, x + 7, f - 20), fill=c)
    for x in (5, 64):
        d.rectangle((x, f - 2, x + 2, f), fill=(30, 24, 28))
    g, h, k = (48, 46, 56), (70, 67, 80), (100, 96, 110)
    d.polygon([(76, f - 28), (80, f - 29), (83, f - 25), (97, f - 18), (98, f - 2), (77, f - 2)], fill=h)
    d.polygon([(83, f - 24), (96, f - 17), (96, f - 13), (83, f - 14)], fill=g)
    for x in range(78, 97, 3):
        for y in range(f - 12, f - 2, 3):
            d.point((x + y % 2, y), fill=k)
    d.rectangle((79, f - 1, 96, f), fill=(26, 24, 30))
    d.rectangle((102, f - 25, 125, f - 23), fill=(228, 224, 216)), d.rectangle((103, f - 22, 124, f - 22), fill=(120, 112, 112))
    d.rectangle((113, f - 21, 114, f - 2), fill=(62, 58, 68)), d.rectangle((107, f - 1, 120, f), fill=(62, 58, 68))
    return im


if __name__ == "__main__":
    for name in sys.argv[1:] or ("stage", "room", "bar", "seats"):
        im = globals()[name]()
        im.save(HERE / f"rough-{name}.png")
        im.resize((im.width * 4, im.height * 4), 0).save(Path(__import__("os").environ["TEMP"]) / f"bliss/rough-{name}-4x.png")
