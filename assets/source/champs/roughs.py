"""Champs Bar's looks drawn flat by rule at the game's size, for the user's choice and then for PixelLab to redraw in place.

The room: deck 12, 82 to 102 m, 960 px wide, 128 px from the ceiling to the floor. From the photos of the real bar (a public
gallery, reference/champs/, not in the repository): navy penny mosaic with CHAMPS in white, a pale mosaic strip under a wooden
counter's top, honey planks with steel lines, white shutters in wooden frames, round wooden stools, a cream sailcloth over it.

    python assets/source/champs/roughs.py <folder to write into>"""
import random
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H = 960, 128
GLASS = (140, 206, 244)
HON, HOND, HONL, HONDD = (190, 116, 56), (150, 84, 42), (216, 146, 80), (104, 56, 34)
MAH, MAHD, MAHL = (122, 56, 36), (84, 36, 28), (160, 82, 50)
NAVY, NAVYL, NAVYD = (48, 62, 108), (92, 110, 162), (34, 42, 76)
PALE, PALEL, PALED = (196, 208, 222), (232, 238, 244), (156, 172, 194)
WH, WHD, WHDD = (240, 240, 236), (208, 212, 212), (164, 172, 178)
CREAM, CREAMD = (240, 228, 206), (206, 190, 164)
STEEL, STEELD = (176, 184, 192), (112, 120, 132)
TOP = 91                   # the counter's top: 37 px over the floor, her waist
GOLD, GOLDD = (236, 186, 72), (176, 120, 48)
DARK = (36, 28, 36)


def mosaic(d, a, y0, b, y1, c, light, dark):
    d.rectangle((a, y0, b, y1), fill=c)
    for j, y in enumerate(range(y0 + 1, y1, 3)):
        for x in range(a + 1 + (j % 2) * 2, b, 4):
            d.point((x, y), fill=light), d.point((x + 1, y), fill=light), d.point((x + 1, y + 1), fill=dark)


def planks(d, a, y0, b, y1, step=9, c=HON, dk=HONDD, lt=HONL, steel=True):
    d.rectangle((a, y0, b, y1), fill=c)
    r = random.Random(a + y0)
    for y in range(y0, y1 + 1, step):
        d.line((a, y, b, y), fill=STEELD if steel else dk), d.line((a, y + 1, b, y + 1), fill=lt)
        for _ in range((b - a) // 26):
            x = r.randrange(a, max(a + 1, b - 14)); q = y + r.randrange(3, step)
            if q <= y1:
                d.line((x, q, min(b, x + r.randrange(5, 14)), q), fill=HOND if c == HON else dk)


def window(d, a, y0, b, y1, panes, frame=MAH, hi=MAHL):
    d.rectangle((a - 4, y0 - 4, b + 4, y1 + 4), fill=frame), d.rectangle((a - 4, y0 - 4, b + 4, y0 - 4), fill=hi)
    d.rectangle((a, y0, b, y1), fill=GLASS)
    for i in range(1, panes):
        x = a + (b - a) * i // panes
        d.rectangle((x - 1, y0, x + 2, y1), fill=frame), d.line((x - 1, y0, x - 1, y1), fill=hi)
    d.rectangle((a - 7, y1 + 4, b + 7, y1 + 7), fill=hi), d.line((a - 7, y1 + 7, b + 7, y1 + 7), fill=MAHD)


def word(im, cx, y, s, size, fill=WH):
    f = ImageFont.truetype("C:/Windows/Fonts/georgiab.ttf", size)
    g = Image.new("L", (400, 60)); e = ImageDraw.Draw(g); x = 4
    for ch in s:
        e.text((x, 4), ch, font=f, fill=255); x += round(e.textlength(ch, font=f)) + 2
    g = g.crop(g.getbbox()).point(lambda v: 255 if v > 130 else 0)
    im.paste(fill, (cx - g.width // 2, y), g)


def bottles(d, a, y, b, seed):
    r = random.Random(seed); x = a
    cols = [(86, 140, 90), (180, 110, 50), (210, 180, 110), (120, 60, 50), (190, 210, 220), (70, 100, 150), (200, 80, 70)]
    while x < b - 3:
        h, c = r.randrange(8, 13), r.choice(cols)
        d.rectangle((x, y - h + 4, x + 3, y), fill=c), d.rectangle((x + 1, y - h, x + 2, y - h + 4), fill=c), d.point((x, y - h + 5), fill=WH)
        d.rectangle((x + 1, y - 4, x + 2, y - 2), fill=(236, 226, 200)); x += r.choice((5, 6))


def shelves(d, a, y0, b, y1, rows, seed=1):
    d.rectangle((a, y0, b, y1), fill=DARK)
    d.rectangle((a, y0, b, y0 + 1), fill=(255, 226, 150))
    for k, y in enumerate(rows):
        bottles(d, a + 3, y, b - 1, seed + k), d.rectangle((a, y + 1, b, y + 2), fill=STEEL)


def shutter(d, a, y0, b, y1):
    d.rectangle((a, y0, b, y1), fill=MAH), d.line((a, y0, a, y1), fill=MAHL), d.line((b, y0, b, y1), fill=MAHD)
    d.rectangle((a + 3, y0 + 3, b - 3, y1 - 3), fill=WH), d.line((a + 3, y1 - 3, b - 3, y1 - 3), fill=WHD)


def screen(d, a, y0, b, y1):
    d.rectangle((a - 2, y0 - 2, b + 2, y1 + 2), fill=(26, 28, 34)), d.rectangle((a, y0, b, y1), fill=(52, 140, 84))
    for i in range(0, b - a, 14):
        d.rectangle((a + i, y0, min(b, a + i + 6), y1), fill=(62, 156, 94))
    m = (a + b) // 2
    d.line((m, y0, m, y1), fill=WH), d.ellipse((m - 7, (y0 + y1) // 2 - 7, m + 7, (y0 + y1) // 2 + 7), outline=WH)
    for s in (a, b):
        d.rectangle((s if s == a else s - 8, (y0 + y1) // 2 - 8, s + 8 if s == a else s, (y0 + y1) // 2 + 8), outline=WH)
    for x, y, c in ((a + 18, y0 + 8, (220, 70, 60)), (a + 30, y0 + 20, (250, 220, 80)), (m + 12, y0 + 10, (220, 70, 60)), (m + 24, y0 + 24, (250, 220, 80))):
        d.rectangle((x, y, x + 1, y + 2), fill=c)
    d.rectangle((a + 2, y0 + 2, a + 18, y0 + 6), fill=NAVYD), d.rectangle((a + 4, y0 + 3, a + 7, y0 + 5), fill=(220, 70, 60)), d.rectangle((a + 12, y0 + 3, a + 15, y0 + 5), fill=GOLD)


def counter(d, a, b, top=TOP):
    d.rectangle((a - 5, top, b + 5, top + 3), fill=MAHL), d.line((a - 5, top, b + 5, top), fill=HONL), d.line((a - 5, top + 3, b + 5, top + 3), fill=MAHD)
    mosaic(d, a - 2, top + 4, b + 2, top + 10, PALE, PALEL, PALED)
    d.rectangle((a - 4, top + 11, b + 4, top + 12), fill=MAHL), d.line((a - 4, top + 13, b + 4, top + 13), fill=MAHD)
    planks(d, a, top + 14, b, H - 5, 9)
    d.rectangle((a, H - 5, b, H - 1), fill=STEELD), d.line((a - 3, H - 9, b + 3, H - 9), fill=STEEL), d.line((a - 3, H - 8, b + 3, H - 8), fill=STEELD)
    for x in range(a + 20, b, 60):
        d.line((x, H - 8, x, H - 5), fill=STEEL)


def taps(d, x, top):
    d.rectangle((x - 1, top - 12, x + 1, top - 1), fill=GOLD), d.rectangle((x - 9, top - 14, x + 9, top - 12), fill=GOLD), d.line((x - 9, top - 12, x + 9, top - 12), fill=GOLDD)
    for q, c in ((-8, (200, 60, 50)), (0, NAVY), (8, (60, 130, 80))):
        d.rectangle((x + q - 1, top - 20, x + q, top - 15), fill=c), d.line((x + q, top - 11, x + q, top - 9), fill=GOLDD)


def stool(d, x):
    d.rectangle((x - 8, 101, x + 8, 103), fill=MAHL), d.line((x - 8, 101, x + 8, 101), fill=HONL), d.line((x - 7, 104, x + 7, 104), fill=WH), d.rectangle((x - 7, 105, x + 7, 107), fill=MAHD)
    d.rectangle((x - 1, 107, x + 1, 125), fill=STEEL), d.line((x + 1, 107, x + 1, 125), fill=STEELD), d.rectangle((x - 6, 117, x + 6, 118), fill=STEELD), d.rectangle((x - 6, 125, x + 6, 127), fill=STEELD)


def cup(d, x, y, s=1):
    d.rectangle((x - 4 * s, y - 12 * s, x + 4 * s, y - 6 * s), fill=GOLD), d.rectangle((x - 2 * s, y - 6 * s, x + 2 * s, y - 4 * s), fill=GOLD), d.rectangle((x - s, y - 4 * s, x, y - 2 * s), fill=GOLDD)
    d.rectangle((x - 3 * s, y - 2 * s, x + 3 * s, y), fill=MAHD), d.line((x - 6 * s, y - 11 * s, x - 6 * s, y - 8 * s), fill=GOLDD), d.line((x + 6 * s, y - 11 * s, x + 6 * s, y - 8 * s), fill=GOLDD)
    d.line((x - 2 * s, y - 11 * s, x - 2 * s, y - 8 * s), fill=(255, 240, 190))


def niche(d, a, y0, b, y1, rows):
    d.rectangle((a - 3, y0 - 3, b + 3, y1 + 3), fill=MAH), d.line((a - 3, y0 - 3, b + 3, y0 - 3), fill=MAHL), d.rectangle((a, y0, b, y1), fill=NAVYD)
    n = 0
    for y in rows:
        d.rectangle((a, y - 17, b, y - 17), fill=(255, 226, 150)), d.rectangle((a, y + 1, b, y + 2), fill=STEEL)
        for x in range(a + 10, b - 5, 19):
            if n % 4 == 2:
                d.ellipse((x - 5, y - 10, x + 5, y), fill=WH), d.rectangle((x - 1, y - 6, x + 1, y - 4), fill=DARK), d.point((x - 4, y - 8), fill=DARK), d.point((x + 4, y - 3), fill=DARK)
            else:
                cup(d, x, y)
            n += 1


def jersey(d, a, y, c, c2, num):
    d.rectangle((a, y, a + 33, y + 37), fill=MAH), d.rectangle((a + 2, y + 2, a + 31, y + 35), fill=WH)
    d.rectangle((a + 10, y + 8, a + 23, y + 31), fill=c), d.polygon([(a + 10, y + 8), (a + 4, y + 14), (a + 7, y + 18), (a + 10, y + 15)], fill=c), d.polygon([(a + 23, y + 8), (a + 29, y + 14), (a + 26, y + 18), (a + 23, y + 15)], fill=c)
    d.rectangle((a + 14, y + 8, a + 19, y + 9), fill=c2), d.line((a + 10, y + 30, a + 23, y + 30), fill=c2)
    for k, ch in enumerate(num):
        x = a + 12 + k * 6
        d.rectangle((x, y + 15, x + 3, y + 23), outline=c2) if ch != "1" else d.rectangle((x + 1, y + 15, x + 2, y + 23), fill=c2)


def pennants(d, a, b, y):
    cs = [(200, 66, 58), WH, (70, 130, 190), GOLD, (70, 140, 90)]
    for i, x in enumerate(range(a, b - 10, 14)):
        s = 2 if i % 8 in (2, 3, 4, 5) else 0
        d.line((x, y + s, x + 14, y + s), fill=WHDD), d.polygon([(x + 2, y + 1 + s), (x + 11, y + 1 + s), (x + 6, y + 11 + s)], fill=cs[i % 5])


def sofa(d, cx, c=(54, 74, 128), dk=(36, 48, 92), lt=(88, 112, 168)):
    a, b, f = cx - 41, cx + 41, 125
    d.rounded_rectangle((a + 6, f - 35, b - 6, f - 12), 3, fill=c), d.line((a + 9, f - 35, b - 9, f - 35), fill=lt)
    for x in (cx - 12, cx + 12):
        d.line((x, f - 33, x, f - 5), fill=dk)
    d.rectangle((a + 4, f - 18, b - 4, f - 12), fill=lt), d.rectangle((a + 4, f - 12, b - 4, f - 3), fill=dk)
    for s in (a, b - 10):
        d.rounded_rectangle((s, f - 24, s + 10, f - 2), 3, fill=c), d.line((s + 2, f - 24, s + 8, f - 24), fill=lt)
    for x in (a + 3, b - 5):
        d.rectangle((x, f - 2, x + 2, f + 2), fill=HONDD)


def awning(d, a, b, y0, y1):
    """The sailcloth over the bar, seen from the front: cream bays between dark ribs, a white edge."""
    d.polygon([(a + 10, y0), (b - 10, y0), (b, y1), (a, y1)], fill=CREAM)
    n = max(2, (b - a) // 60)
    for i in range(1, n):
        d.line((a + 10 + (b - a - 20) * i // n, y0, a + (b - a) * i // n, y1), fill=CREAMD)
    d.rectangle((a, y1, b, y1 + 2), fill=WH), d.line((a, y1 + 3, b, y1 + 3), fill=WHDD)


def lamps(d, a, b, y, step=40):
    for x in range(a, b, step):
        d.rectangle((x - 2, y, x + 2, y), fill=(255, 240, 190)), d.point((x, y + 1), fill=(255, 240, 190))


BAR = (352, 540)           # the counter, from the seated fan forward of it to the one aft (its aft end where the old one's was)
SCREEN = (584, 660)        # the screen the fan with the foam finger watches


def panelling(d, a, b, y0, y1):
    """Cream wainscot in raised panels, a wooden skirting."""
    d.rectangle((a, y0, b, y1), fill=CREAM)
    for x in range(a, b, 40):
        d.rectangle((x + 4, y0 + 4, x + 35, y1 - 4), outline=CREAMD), d.line((x + 5, y1 - 4, x + 35, y1 - 4), fill=WH), d.line((x + 35, y0 + 5, x + 35, y1 - 4), fill=WH)


def look_j(wide=True):
    """The real Champs, brought inside: the navy band runs round the whole room, the bar under its sailcloth."""
    im = Image.new("RGB", (W, H), WH); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 5), fill=CREAM), d.line((0, 5, W, 5), fill=CREAMD)
    d.rectangle((0, 6, W, 8), fill=MAHL), mosaic(d, 0, 9, W, 19, NAVY, NAVYL, NAVYD), d.rectangle((0, 20, W, 22), fill=MAHL), d.line((0, 22, W, 22), fill=MAHD)
    for x in range(0, W, 12):
        d.line((x, 23, x, 84), fill=WHD)
    d.rectangle((0, 84, W, 85), fill=MAHL), mosaic(d, 0, 86, W, 92, PALE, PALEL, PALED), d.rectangle((0, 93, W, 94), fill=MAHL), d.line((0, 95, W, 95), fill=MAHD)
    panelling(d, 0, W, 96, H - 5), d.rectangle((0, H - 4, W, H), fill=MAH), d.line((0, H - 4, W, H - 4), fill=MAHL)
    a, b = BAR[0] - 22, BAR[1] + 22
    d.rectangle((a, 8, b, H - 1), fill=MAH), d.rectangle((a, 8, a + 2, H - 1), fill=MAHL), d.rectangle((b - 2, 8, b, H - 1), fill=MAHD)
    awning(d, a - 9, b + 9, 0, 7)
    d.rectangle((a - 6, 11, b + 6, 13), fill=MAHL), mosaic(d, a - 6, 14, b + 6, 29, NAVY, NAVYL, NAVYD), d.rectangle((a - 6, 30, b + 6, 33), fill=MAHL), d.line((a - 6, 33, b + 6, 33), fill=MAHD)
    word(im, (a + b) // 2, 16, "\u00b7 CHAMPS \u00b7", 15)
    for x in (a + 5, b - 5 - 36):
        shutter(d, x, 37, x + 36, 88)
    shelves(d, a + 45, 36, b - 45, 90, (52, 69, 86), 3), lamps(d, a + 20, b, 34, 32)
    d.rectangle((a + 3, 91, b - 3, H - 1), fill=MAHD)
    screen(d, SCREEN[0], 34, SCREEN[1], 76), counter(d, *BAR), taps(d, 384, TOP)
    for x in (404, 446, 488):
        stool(d, x)
    sofa(d, 782)
    return im, d


def finish_j():
    im, d = look_j()
    window(d, 112, 34, 300, 74, 4), window(d, 690, 34, 934, 74, 5)
    return im


def finish_l():
    im, d = look_j()
    niche(d, 110, 38, 204, 78, (56, 77)), window(d, 686, 34, 866, 74, 4)
    for x, c, c2, n in ((230, (196, 62, 56), WH, "10"), (274, (54, 74, 128), WH, "23"), (896, (238, 190, 70), (40, 110, 70), "10")):
        jersey(d, x, 36, c, c2, n)
    return im


def look_k():
    """The club of champions: navy walls over honey wood, lit trophies, framed jerseys, pennants, a big screen over the bar."""
    im = Image.new("RGB", (W, H), NAVY); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 6), fill=MAHD), d.line((0, 7, W, 7), fill=HONL)
    for x in range(0, W, 24):
        d.line((x, 8, x, 84), fill=NAVYD)
    d.rectangle((0, 84, W, 86), fill=HONL), d.line((0, 87, W, 87), fill=HONDD)
    planks(d, 0, 88, W, H - 4, 10, steel=False), d.rectangle((0, H - 4, W, H), fill=MAHD)
    pennants(d, 106, 322, 10), pennants(d, 682, 950, 10)
    niche(d, 110, 34, 204, 74, (52, 73)), window(d, 690, 34, 820, 74, 3, HON, HONL)
    for x, c, c2, n in ((230, (196, 62, 56), WH, "10"), (274, WH, NAVY, "23"), (846, (238, 190, 70), (40, 110, 70), "10"), (890, (70, 130, 190), WH, "7")):
        jersey(d, x, 36, c, c2, n)
    a, b = BAR[0] - 22, 664
    d.rectangle((a, 8, b, H - 1), fill=MAH), d.rectangle((a, 8, a + 3, H - 1), fill=HONL), d.rectangle((b - 3, 8, b, H - 1), fill=HONL)
    shelves(d, a + 10, 34, 462, 90, (51, 68, 85), 5), screen(d, 478, 16, b - 10, 74)
    word(im, (a + 10 + 462) // 2, 14, "CHAMPS", 15, GOLD)
    d.rectangle((a + 4, 91, b - 4, H - 1), fill=MAHD)
    counter(d, *BAR), taps(d, 384, TOP)
    for x in (404, 446, 488):
        stool(d, x)
    sofa(d, 782, (160, 62, 52), (110, 40, 40), (200, 96, 78))
    return im


LOOKS = {"12J": finish_j, "12K": look_k, "12L": finish_l}

# What PixelLab redraws, cut out of 12J (the user's choice): name, from, to.
PIECES = {"bar": (318, 574), "wall": (60, 316), "screen": (572, 700)}

if __name__ == "__main__":
    out = Path(sys.argv[1])
    for n, f in LOOKS.items():
        f().save(out / f"look-{n}.png")
    room = finish_j()
    for n, (a, b) in PIECES.items():
        (room if n != "screen" else look_j()[0]).crop((a, 0, b, H)).save(Path(__file__).parent / f"rough-{n}.png")
