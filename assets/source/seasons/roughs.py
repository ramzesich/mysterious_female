"""The Four Seasons' pieces drawn flat by rule at the game's size, for PixelLab to redraw in place (README.md).

The room: deck 5, 168 to 194 m, 1248 px wide, 128 px from the ceiling to the floor. Direction 5B: cherry wood and big windows at
the ends, the middle open into the round dining room behind its etched glass. `bay` (0 to 256): the wall with its painting, one
window, one column; the other windows and columns are its own again. `round` (the middle's forward half, 440 to 672, from the
column's middle to the room's middle): the aft half is it mirrored. `aft` (1056 to 1248): the last column and the pantry's wall.
`chair`: the grey velvet armchair, side-on, on transparency. The glass is one flat blue (GLASS): the game shows the live sea.

    python assets/source/seasons/roughs.py"""
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).parent
H = 128
GLASS = (140, 206, 244)
CH, CHD, CHL, CHH = (128, 54, 38), (88, 34, 30), (158, 76, 50), (196, 112, 74)
BR, BRD, BRL = (214, 164, 82), (142, 96, 48), (246, 214, 140)
WH, WHD, WHDD = (240, 240, 236), (206, 208, 208), (160, 166, 172)
TAU, TAUD = (146, 120, 98), (112, 88, 74)
FLOOR, FLOORL = (52, 40, 56), (96, 78, 84)
GREY, GREYD, GREYL = (158, 150, 142), (112, 104, 102), (190, 184, 176)


def ceiling(d, w, off):
    d.rectangle((0, 0, w - 1, 9), fill=(222, 222, 218)), d.line((0, 0, w, 0), fill=(150, 150, 152))
    for x in range(w):
        q = (x + off - 34) % 44
        if q == 0:
            d.line((x, 0, x, 9), fill=(120, 122, 126))
        if q == 22:
            d.rectangle((x - 2, 7, x + 2, 8), fill=BRD), d.rectangle((x - 1, 7, x + 1, 8), fill=(255, 240, 190))
    d.rectangle((0, 10, w - 1, 13), fill=CHD), d.line((0, 10, w, 10), fill=CHL), d.line((0, 13, w, 13), fill=BR)


def panels(d, a, b, step=36):
    d.rectangle((a, 14, b - 1, H - 1), fill=CH)
    n = max(1, round((b - a) / step))
    for i in range(1, n):
        x = a + (b - a) * i // n
        d.line((x, 14, x, H - 5), fill=CHD)
        if i % 2 == 0:
            d.line((x + 1, 14, x + 1, H - 5), fill=BRD)
    d.line((a, H - 34, b - 1, H - 34), fill=BR)
    d.rectangle((a, H - 5, b - 1, H - 1), fill=CHD), d.line((a, H - 5, b - 1, H - 5), fill=CHL)


def column(d, cx, w=20, top=14, foot=H):
    x0 = cx - w // 2
    for i in range(w):
        t = i / (w - 1)
        c = CHD if t < .06 or t > .94 else CHL if .18 < t < .3 else CHH if .3 <= t < .38 else (106, 42, 34) if t > .72 else CH
        d.line((x0 + i, top, x0 + i, foot - 1), fill=c)
    for y, h in ((top, 5), (foot - 9, 3)):
        d.rectangle((x0 - 1, y, x0 + w, y + h - 1), fill=BR), d.line((x0 - 1, y + h - 1, x0 + w, y + h - 1), fill=BRD)
    d.rectangle((x0 - 1, foot - 6, x0 + w, foot - 1), fill=CHD)


def window(d, cx, w=104, y0=26, y1=88):
    a, b = cx - w // 2, cx + w // 2
    d.rounded_rectangle((a - 7, y0 - 6, b + 6, y1 + 7), 13, fill=WH)
    d.rounded_rectangle((a - 2, y0 - 2, b + 1, y1 + 1), 11, fill=WHDD), d.rounded_rectangle((a - 1, y0 - 1, b, y1), 10, fill=(58, 60, 70))
    d.rounded_rectangle((a + 1, y0 + 1, b - 2, y1 - 2), 8, fill=GLASS)
    d.rectangle((a - 9, y1 + 5, b + 8, y1 + 8), fill=(250, 250, 246)), d.line((a - 9, y1 + 9, b + 8, y1 + 9), fill=WHDD)
    for s in (-1, 1):
        x = a - 12 if s < 0 else b + 3
        for i in range(9):
            d.line((x + i, y0 - 9, x + i, 107), fill=(TAU, TAUD, TAU)[i % 3])
        for i in range(12):
            q = a - 5 + i if s < 0 else b + 4 - i
            d.line((q, y0 - 8, q, 105), fill=(252, 252, 252) if i % 4 in (0, 1) else (222, 228, 234))
    d.rectangle((a - 14, y0 - 12, b + 13, y0 - 9), fill=BR), d.line((a - 14, y0 - 9, b + 13, y0 - 9), fill=BRD)


def drum(d, cx, w=48, y=14, tiers=2):
    d.rectangle((cx - w // 2 - 3, y, cx + w // 2 + 3, y + 1), fill=BR)
    yy = y + 2
    for t in range(tiers):
        ww = int(w * (1 - .34 * t))
        h = 9 if t == 0 else 7
        for i in range(-ww // 2, ww // 2 + 1):
            q = abs(i) / (ww / 2)
            c = ((255, 244, 206) if i % 3 else (226, 176, 96)) if q <= .8 else ((232, 196, 130) if i % 3 else (190, 138, 74))
            d.line((cx + i, yy, cx + i, yy + h - (1 if i % 2 else 0)), fill=c)
        d.line((cx - ww // 2, yy + 3, cx + ww // 2, yy + 3), fill=BR)
        yy += h


def painting(d, cx, y, w, h):
    a = cx - w // 2
    d.rectangle((a - 2, y - 2, a + w + 1, y + h + 1), fill=(196, 190, 180)), d.rectangle((a, y, a + w - 1, y + h - 1), fill=(26, 24, 30))
    for k, (x0, y0, x1, y1, c, n) in enumerate(((4, 22, 16, 5, (238, 234, 226), 5), (14, 24, 30, 13, (214, 208, 200), 4), (22, 5, 27, 18, (238, 234, 226), 3),
                                                (3, 8, 10, 5, (120, 112, 112), 3), (28, 22, 36, 8, (238, 234, 226), 4))):
        for i in range(n):
            d.line((a + x0 + i, y + y0, a + min(w - 2, x1 + i), y + y1), fill=c)
    d.ellipse((a + 17, y + 4, a + 21, y + 8), fill=(168, 66, 56))


def bay():
    im = Image.new("RGB", (256, H), CH)
    d = ImageDraw.Draw(im)
    panels(d, 0, 256), ceiling(d, 256, 0), painting(d, 43, 42, 40, 30), window(d, 144), column(d, 238), drum(d, 144)
    return im


def guest(d, x, y, hair, top, face):
    """A small diner sat side-on, `face` 1 to the right; `y` the seat."""
    d.rectangle((x - 2, y - 8, x + 2, y), fill=top), d.rectangle((x + (2 if face > 0 else -5), y - 5, x + (5 if face > 0 else -2), y - 4), fill=top)
    d.rectangle((x - 2, y - 13, x + 2, y - 9), fill=(226, 172, 140)), d.rectangle((x - 2, y - 14, x + 2, y - 12), fill=hair)
    d.rectangle((x - 3 if face > 0 else x + 2, y - 13, x - 2 if face > 0 else x + 3, y - 10), fill=hair)


def round_half():
    """440 to 672: its left edge the middle of the big column, its right edge the middle of the round room. The glass is left
    plain: its etching is drawn by rule over the whole width (`tools/build_seasons.py`)."""
    w, mid = 232, 232
    im = Image.new("RGB", (w, H), (188, 184, 178))
    d = ImageDraw.Draw(im)
    # The ceiling's rounded steps, each with a lit lip and a shade under it, up into the dome.
    for k, (c, r, y0, y1) in enumerate((((232, 230, 222), 216, 4, 44), ((204, 200, 192), 186, 8, 39), ((244, 240, 226), 178, 8, 36), ((196, 188, 176), 146, 11, 33), ((255, 240, 200), 138, 11, 30), ((222, 206, 172), 118, 12, 28))):
        d.ellipse((mid - r, y0, mid + r, y1), fill=c)
    # The far wall: cherry wood under a lit cream band, wide windows of two panes with sheer curtains, dark piers.
    d.rectangle((0, 44, w, 46), fill=CHL), d.line((0, 46, w, 46), fill=BR), d.rectangle((0, 47, w, 82), fill=CH)
    for x in (18, 70, 130, 182):
        d.rectangle((x - 2, 48, x + 41, 52), fill=(250, 226, 176)), d.rectangle((x - 2, 53, x + 41, 77), fill=WH)
        d.rounded_rectangle((x + 5, 54, x + 34, 75), 3, fill=GLASS), d.line((x + 19, 54, x + 19, 75), fill=WHD), d.line((x + 20, 54, x + 20, 75), fill=WH)
        for q in (x, x + 2, x + 37, x + 39):
            d.line((q, 53, q, 77), fill=WHD)
    d.rectangle((0, 80, w, H - 1), fill=FLOOR)
    r = random.Random(2)
    for _ in range(150):
        x, y = r.randrange(0, w), r.randrange(82, H)
        d.line((x, y, x + 2, y), fill=FLOORL)
    column(d, 121, 12, 44, 95)
    people = {44: (((206, 200, 196), (96, 120, 150), 1), ((120, 70, 44), (190, 170, 120), -1)), 208: (None, ((60, 44, 44), (150, 70, 80), -1))}
    for x in (44, 94, 156, 208):
        for s in (-1, 1):
            q = x + s * 15
            d.rounded_rectangle((q - 5, 80, q + 5, 96), 3, fill=GREY), d.line((q + 5 * s, 82, q + 5 * s, 95), fill=GREYD)
            d.line((q - 3, 97, q - 3, 112), fill=(112, 78, 54)), d.line((q + 3, 97, q + 3, 112), fill=(112, 78, 54))
        for s, g in zip((-1, 1), people.get(x, ())):
            if g:
                guest(d, x + s * 12, 93, *g)
        d.rectangle((x - 8, 85, x + 8, 106), fill=(244, 242, 238)), d.line((x - 4, 88, x - 4, 106), fill=WHD), d.line((x + 4, 88, x + 4, 106), fill=WHD)
        d.rectangle((x - 1, 81, x, 84), fill=(255, 226, 150))
    drum(d, mid, 104, 14, 2)
    g = Image.new("RGBA", im.size)
    ImageDraw.Draw(g).rectangle((12, 97, w, H - 7), fill=(84, 100, 112, 150))
    im = Image.alpha_composite(im.convert("RGBA"), g).convert("RGB")
    d = ImageDraw.Draw(im)
    d.rectangle((12, 94, w, 96), fill=BR), d.line((12, 94, w, 94), fill=BRL), d.line((12, 96, w, 96), fill=BRD)
    d.rectangle((12, H - 6, w, H - 1), fill=BRD), d.line((12, H - 6, w, H - 6), fill=BR)
    for x in (66, 121, 176, 231):
        d.line((x, 97, x, H - 7), fill=(206, 224, 228))
    d.rectangle((0, 0, w, 13), fill=WH), ceiling(d, w, 440)
    column(d, 0, 24)
    return im


def aft():
    im = Image.new("RGB", (192, H), CH)
    d = ImageDraw.Draw(im)
    panels(d, 0, 192), ceiling(d, 192, 1056), column(d, 20)
    return im


def chair():
    """The tub armchair side-on, its back to the left: the seat's top 17 px up, as the beige one's."""
    im = Image.new("RGBA", (48, 48))
    d = ImageDraw.Draw(im)
    x, f = 10, 44
    d.rounded_rectangle((x, f - 33, x + 7, f - 8), 3, fill=GREY), d.line((x, f - 30, x, f - 9), fill=GREYD), d.line((x + 6, f - 31, x + 6, f - 18), fill=GREYL)
    d.rounded_rectangle((x + 3, f - 17, x + 25, f - 8), 3, fill=GREY), d.line((x + 6, f - 17, x + 23, f - 17), fill=GREYL), d.line((x + 5, f - 8, x + 24, f - 8), fill=GREYD)
    d.polygon([(x + 5, f - 24), (x + 14, f - 23), (x + 19, f - 20), (x + 20, f - 17), (x + 5, f - 17)], fill=GREY), d.line((x + 6, f - 24, x + 14, f - 23), fill=GREYL)
    for q in (x + 4, x + 22):
        d.rectangle((q, f - 7, q + 1, f - 1), fill=(112, 78, 54))
    return im


if __name__ == "__main__":
    for name, f in (("bay", bay), ("round", round_half), ("aft", aft), ("chair", chair)):
        f().save(HERE / f"rough-{name}.png")
