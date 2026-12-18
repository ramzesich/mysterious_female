"""Le Bistro and Los Lobos (deck 12, 202 to 208 and 208 to 214 m) drawn flat by rule at the game's size after the real rooms (a
public gallery, reference/restaurants-12/, not in the repository): for the user's choice, then for PixelLab to redraw in place.
Each 288 x 128 px, the ceiling to the floor, and 4 rows of its floor under it.

    python assets/source/restaurants/roughs.py <folder to write into>"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

W, H, U = 288, 128, 4
CUT = 16                    # what is sent is 256 px wide: from here
GLASS = (143, 204, 242)
# Le Bistro
PAN, PANL, PAND, PANDD = (206, 206, 202), (228, 228, 224), (176, 178, 178), (142, 146, 150)
TEAL, TEALL, TEALD = (28, 96, 110), (52, 130, 142), (16, 62, 76)
BLK, BLKL = (34, 34, 42), (70, 72, 84)
MIR, MIRL, MIRLL = (72, 84, 96), (90, 104, 116), (112, 126, 138)
BRASS, BRASSD, BRASSL = (206, 162, 72), (140, 102, 44), (244, 214, 136)
CLOTH, CLOTHD, CLOTHDD = (246, 242, 234), (218, 212, 204), (186, 180, 176)
BULB, BULBD = (255, 246, 214), (246, 216, 150)
# Los Lobos
WOOD, WOODL, WOODD, WOODDD = (104, 76, 60), (126, 96, 76), (82, 58, 48), (58, 40, 36)
WHT, WHTL, WHTD = (236, 230, 218), (246, 242, 234), (210, 202, 190)
MUS, MUSL, MUSD, MUSDD = (178, 142, 48), (208, 176, 80), (138, 104, 34), (98, 72, 28)
TILE, TILEL, TILED = (70, 78, 86), (98, 108, 116), (44, 48, 56)
PINK, PINKD = (206, 84, 130), (150, 54, 96)
STEEL, STEELD = (160, 168, 176), (104, 110, 120)
TOP, TOPL, TOPD = (112, 66, 46), (148, 92, 62), (74, 42, 34)
MAT = ((214, 70, 60), (240, 150, 50), (250, 214, 90), (70, 160, 130), (60, 110, 180))


def canvas():
    im = Image.new("RGB", (W, H + U), (0, 0, 0))
    return im, ImageDraw.Draw(im)


R = lambda d, a, y0, b, y1, c: d.rectangle((a, y0, b, y1), fill=c)
L = lambda d, a, y0, b, y1, c: d.line((a, y0, b, y1), fill=c)


# ---- Le Bistro ------------------------------------------------------------------------------------
def panelling(d, a, b):
    R(d, a, 0, b, H - 1, PAN)
    R(d, a, 0, b, 7, PANL), L(d, a, 8, b, 8, PAND), L(d, a, 9, b, 9, PANDD), R(d, a, 10, b, 10, PANL)        # the ceiling's lip
    for x in range(a + 14, b - 6, 34):
        R(d, x, 5, x + 5, 6, BULB), L(d, x, 7, x + 5, 7, BULBD)
    L(d, a, 92, b, 92, PANL), L(d, a, 93, b, 93, PAND), L(d, a, 94, b, 94, PANDD)                             # the dado's rail
    R(d, a, 122, b, 127, PANDD), L(d, a, 121, b, 121, PANL)


def frame(d, a, y0, b, y1):
    L(d, a, y0, b, y0, PAND), L(d, a, y0, a, y1, PAND), L(d, a, y1, b, y1, PANL), L(d, b, y0, b, y1, PANL)


def curtain(d, a, b, y0, y1, side):
    """Teal, gathered at two thirds of its height to its own side (-1: the left)."""
    tie, w = y0 + (y1 - y0) * 2 // 3, b - a
    for y in range(y0, y1 + 1):
        k = abs(y - tie) / (tie - y0 if y < tie else (y1 - tie) * 1.6)
        n = max(5, round(w * (0.42 + 0.58 * min(1, k) ** 1.6)))
        x0 = a if side < 0 else b - n
        for x in range(n + 1):
            f = int(x * (w / n)) % 6
            d.point((x0 + x, y), fill=TEALL if f == 1 else TEALD if f in (4, 5) else TEAL)
    x0 = a if side < 0 else b - round(w * 0.42)
    R(d, x0, tie, x0 + round(w * 0.42), tie + 1, BRASS)


def window(d, a, b, y0=20, y1=88):
    R(d, a - 3, y0 - 3, b + 3, y1 + 3, PANL), R(d, a - 1, y0 - 1, b + 1, y1 + 1, PANDD), R(d, a, y0, b, y1, GLASS)
    m = (a + b) // 2
    R(d, m - 1, y0, m + 1, y1, PANL), L(d, m + 1, y0, m + 1, y1, PAND)
    R(d, a - 5, y1 + 3, b + 5, y1 + 5, PANL), L(d, a - 5, y1 + 6, b + 5, y1 + 6, PANDD)
    R(d, a - 9, y0 - 5, b + 9, y0 - 4, BRASS), L(d, a - 9, y0 - 3, b + 9, y0 - 3, BRASSD)
    curtain(d, a - 7, a + 13, y0 - 3, y1 + 22, -1), curtain(d, b - 13, b + 7, y0 - 3, y1 + 22, 1)


def globes(d, x, y, n=2):
    """A pair of round globes on a brass holder."""
    R(d, x - 1, y + 5, x + 1, y + 11, BRASS), R(d, x - 4, y + 5, x + 4, y + 6, BRASSD), R(d, x - 2, y + 11, x + 2, y + 12, BRASSD)
    for q in ((-4, 4) if n == 2 else (0,)):
        d.ellipse((x + q - 4, y - 4, x + q + 4, y + 4), fill=BULB), d.arc((x + q - 4, y - 4, x + q + 4, y + 4), 0, 130, fill=BULBD), d.point((x + q - 2, y - 2), fill=(255, 255, 255))


def mirrors(d, a, b, y0=18, y1=86):
    """The smoked mirror in black frames: wide panes and bundles of thin bars between them, on a low pale wall."""
    R(d, a - 2, y0 - 2, b + 2, y1 + 2, BLK), L(d, a - 2, y0 - 2, b + 2, y0 - 2, BLKL)
    R(d, a, y0, b, y1, MIR)
    for x in range(a - 60, b, 46):                             # (a plain sheen, no room in it)
        for k in range(0, 9):
            for y in range(y0, y1 + 1):
                q = x + k + (y1 - y) // 2
                if a <= q <= b: d.point((q, y), fill=MIRL if k < 6 else MIRLL if k == 8 else MIR)
    n = max(2, round((b - a) / 42)); step = (b - a) / n
    for i in range(1, n):
        x = round(a + step * i)
        for q in (-6, -3, 0, 3, 6): L(d, x + q, y0, x + q, y1, BLK)
        L(d, x - 12, y0, x - 6, y0 + 16, BLK), L(d, x + 12, y1, x + 6, y1 - 16, BLK)
    R(d, a - 4, y1 + 3, b + 4, y1 + 4, PANL), L(d, a - 4, y1 + 5, b + 4, y1 + 5, PANDD)
    return [round(a + step * (i + 0.5)) for i in range(n)]


def chair(d, x, face):
    """Black frame, teal seat and back, strict profile: its back at x, the seat toward `face`."""
    f = face
    r = lambda p, y0, q, y1, c: R(d, min(x + f * p, x + f * q), y0, max(x + f * p, x + f * q), y1, c)
    r(0, 91, 2, 111, TEAL), r(-1, 90, -1, 112, BLK), r(0, 89, 2, 90, BLK), r(3, 92, 3, 110, TEALD)
    r(1, 111, 17, 113, TEAL), r(1, 111, 17, 111, TEALL), r(0, 114, 17, 115, BLK)
    r(0, 115, 1, 127, BLK), r(15, 115, 16, 127, BLK), r(-1, 123, -1, 127, BLK)


def table(d, x, w=32, top=104):
    """A round table under a white cloth to near the floor, laid for two, a candle."""
    a, b = x - w // 2, x + w // 2
    R(d, a, top, b, top + 1, CLOTH), R(d, a + 1, top + 2, b - 1, 121, CLOTH)
    for q in range(a + 1, b, 6): L(d, q + 2, top + 4, q + 1, 121, CLOTHD), L(d, q + 3, top + 8, q + 3, 121, CLOTHDD if (q // 6) % 2 else CLOTHD)
    L(d, a + 1, 122, b - 1, 122, CLOTHDD), R(d, x - 2, 123, x + 2, 125, BRASSD), R(d, x - 9, 126, x + 9, 127, BRASS)
    for q in (-11, 8): R(d, x + q - 4, top - 1, x + q + 6, top - 1, PANDD), R(d, x + q, top - 3, x + q + 3, top - 2, (255, 255, 255))
    for q in (-5, 5): L(d, x + q, top - 4, x + q, top - 1, PANDD), R(d, x + q - 1, top - 8, x + q + 1, top - 5, (214, 232, 240))
    R(d, x - 1, top - 4, x + 1, top - 1, BRASS), d.point((x, top - 6), fill=(255, 200, 90)), d.point((x, top - 5), fill=(255, 240, 170))


def plate(im, x, y, s="Le Bistro"):
    """The gold name plate with its points, from the glass door."""
    d = ImageDraw.Draw(im); f = ImageFont.truetype("C:/Windows/Fonts/georgiab.ttf", 10)
    g = Image.new("L", (120, 24)); ImageDraw.Draw(g).text((2, 2), s, font=f, fill=255); g = g.crop(g.getbbox()).point(lambda v: 255 if v > 120 else 0)
    w, h = g.width + 14, g.height + 8
    d.rounded_rectangle((x, y, x + w, y + h), 4, fill=BRASSD), d.rounded_rectangle((x + 1, y + 1, x + w - 1, y + h - 1), 3, fill=BRASS)
    m = x + w // 2
    for k in range(4): L(d, m - 3 + k, y - k, m + 3 - k, y - k, BRASSD), L(d, m - 3 + k, y + h + k, m + 3 - k, y + h + k, BRASSD)
    d.rounded_rectangle((x + 3, y + 3, x + w - 3, y + h - 3), 2, outline=(40, 76, 66)), im.paste((70, 40, 24), (x + 7, y + 4), g)


def diamonds(d):
    """The carpet's front edge."""
    for x in range(W):
        for y in range(U):
            k = (x + y) % 12, (x - y) % 12
            d.point((x, H + y), fill=BLK if 0 in k or 1 in k else TEALD if (x // 12) % 2 else (150, 142, 126))


def bistro(look, words=True):
    im, d = canvas(); panelling(d, 0, W - 1)
    if look == "a":                         # the couple before the mirrors, a laid table at the window
        window(d, 86, 138)
        lamps = mirrors(d, 166, 266)
        frame(d, 10, 98, 148, 117), frame(d, 156, 98, 276, 117)
        chair(d, 84, 1), chair(d, 140, -1), table(d, 112)
        for x in lamps[:1] + lamps[-1:]: globes(d, x, 40)
        globes(d, 155, 48, 1)
    else:                                   # the couple at the window, a laid table before the mirrors
        lamps = mirrors(d, 80, 148)
        window(d, 176, 236)
        frame(d, 10, 98, 148, 117), frame(d, 156, 98, 276, 117)
        chair(d, 86, 1), chair(d, 142, -1), table(d, 114)
        for x in lamps: globes(d, x, 40)
        globes(d, 159, 48, 1), globes(d, 258, 48, 1)
    if words: plate(im, 9, 20)
    diamonds(d)
    return im


# ---- Los Lobos ------------------------------------------------------------------------------------
def boards(d, a, b, y0=11, y1=127, step=11):
    R(d, a, y0, b, y1, WOOD)
    for i, x in enumerate(range(a, b + 1, step)):
        L(d, x, y0, x, y1, WOODDD), L(d, x + 1, y0, x + 1, y1, WOODL)
        for k in range(3):
            q = x + 3 + (i * 5 + k * 3) % 7; s = y0 + (i * 37 + k * 41) % (y1 - y0 - 24)
            if q < min(b, x + step): L(d, q, s, q, s + 16, WOODD if k else WOODL)


def coffers(d):
    R(d, 0, 0, W - 1, 10, WHTL)
    for y in (2, 4, 6): L(d, 0, y, W - 1, y, WHTD)
    for x in range(0, W, 72): R(d, x, 0, x + 9, 7, WHTL)
    R(d, 0, 8, W - 1, 9, WHTL), L(d, 0, 10, W - 1, 10, STEELD)


def basket(d, x, y, c, cd):
    """A wire-basket lamp on its rod: a cloth cone, a wire skirt, light under it."""
    R(d, x, 11, x + 1, y, STEELD)
    for k in range(9): L(d, x - 3 - k // 3, y + k, x + 4 + k // 3, y + k, (92, 88, 86) if k % 8 else (60, 56, 58))
    for k in range(5):
        for q in range(-6 - k, 8 + k, 3): d.point((x + q, y + 9 + k), fill=c)
    L(d, x - 6, y + 9, x + 7, y + 9, cd), L(d, x - 11, y + 13, x + 12, y + 13, c), L(d, x - 11, y + 14, x + 12, y + 14, cd)
    R(d, x - 2, y + 9, x + 3, y + 11, BULB)


def skull(d, x, y, c, dots, horn=(54, 44, 46)):
    """A bull's skull, its horns out and up."""
    for s in (-1, 1):
        for k, (q, r) in enumerate(((5, 3), (7, 2), (9, 2), (11, 1), (13, 0), (14, -2), (15, -4))): R(d, x + s * q - (s < 0), y + r, x + s * q + (s > 0), y + r + (2 if k < 4 else 1), horn)
    rows = (4, 5, 5, 5, 5, 4, 4, 3, 3, 3, 2, 2, 2, 3, 3, 2)
    for yy, w in enumerate(rows): L(d, x - w - 1, y + yy, x + w + 1, y + yy, horn)
    L(d, x - 3, y - 1, x + 3, y - 1, horn), L(d, x - 2, y + 16, x + 2, y + 16, horn)
    for yy, w in enumerate(rows): L(d, x - w, y + yy, x + w, y + yy, c)
    for s in (-1, 1): R(d, x + s * 3 - (s < 0), y + 5, x + s * 3 + (s > 0), y + 6, (48, 36, 40)), d.point((x + s, y + 14), fill=(48, 36, 40))
    for i, (q, r) in enumerate(((0, 1), (-2, 2), (2, 2), (0, 3), (0, 6), (-1, 8), (1, 8), (0, 10), (-3, 1), (3, 1))): d.point((x + q, y + r), fill=dots[i % len(dots)])


def catrina(d, a, y):
    """The skeleton lady in purple with flowers in her hair, in a dark frame."""
    R(d, a, y, a + 33, y + 58, WOODDD), R(d, a + 1, y + 1, a + 32, y + 57, (30, 26, 34)), R(d, a + 3, y + 3, a + 30, y + 55, (226, 178, 96))
    x = a + 17
    d.ellipse((x - 9, y + 8, x + 9, y + 34), fill=(36, 28, 38))                        # hair
    d.polygon([(x - 4, y + 28), (x + 4, y + 28), (x + 13, y + 38), (x + 13, y + 55), (x - 13, y + 55), (x - 13, y + 38)], fill=(104, 54, 128))
    d.polygon([(x - 3, y + 28), (x + 3, y + 28), (x, y + 44)], fill=(236, 228, 214))
    d.ellipse((x - 6, y + 12, x + 6, y + 27), fill=(240, 234, 222)), R(d, x - 3, y + 26, x + 3, y + 29, (240, 234, 222))
    for s in (-1, 1): R(d, x + s * 3 - 1, y + 17, x + s * 3 + 1, y + 19, (40, 60, 90))
    d.point((x, y + 21), fill=BLK), L(d, x - 3, y + 24, x + 3, y + 24, BLK)
    for q, r, c in ((-8, 9, (214, 60, 70)), (-3, 6, (240, 150, 50)), (3, 6, (214, 84, 140)), (8, 9, (250, 214, 90)), (-11, 14, (70, 160, 130)), (11, 14, (214, 60, 70))): d.ellipse((x + q - 2, y + r - 2, x + q + 2, y + r + 2), fill=c), d.point((x + q, y + r), fill=(255, 240, 200))
    for k in range(4): L(d, x - 11, y + 41 + 4 * k, x - 4, y + 43 + 4 * k, (240, 234, 222)), L(d, x + 11, y + 41 + 4 * k, x + 4, y + 43 + 4 * k, (240, 234, 222))


def bar(d, a, b):
    """The dark tiled bar, its wood top, pink stools before it; bottles behind under a steel shutter."""
    R(d, a, 30, b, 84, WOODDD), R(d, a + 2, 32, b - 2, 52, STEEL)
    for y in range(32, 53, 2): L(d, a + 2, y, b - 2, y, STEELD)
    R(d, a + 2, 53, b - 2, 84, (44, 32, 34)), L(d, a + 2, 53, b - 2, 53, BULBD)
    cols = [(86, 140, 90), (180, 110, 50), (220, 200, 130), (60, 100, 160), (200, 210, 220), (190, 70, 60)]
    for k, y in enumerate((66, 81)):
        for i, x in enumerate(range(a + 5, b - 5, 6)):
            c = cols[(i * 5 + k * 2) % 6]; h = 7 + (i * 3 + k) % 4
            R(d, x, y - h + 3, x + 3, y, c), R(d, x + 1, y - h, x + 2, y - h + 3, c), d.point((x, y - h + 4), fill=(255, 255, 255))
        L(d, a + 2, y + 1, b - 2, y + 1, TOPL)
    R(d, a - 4, 89, b + 4, 92, TOP), L(d, a - 4, 89, b + 4, 89, TOPL), L(d, a - 4, 93, b + 4, 93, TOPD)
    R(d, a, 94, b, 124, TILE)
    for y in range(94, 124, 8):
        L(d, a, y, b, y, TILED)
        for x in range(a, b, 8): L(d, x, y, x, y + 7, TILED), d.point((x + 2, y + 2), fill=TILEL), d.point((x + 3, y + 2), fill=TILEL)
    R(d, a, 125, b, 127, TILED)
    for x in range(a + 10, b - 4, 22):
        R(d, x - 7, 100, x + 7, 102, PINK), L(d, x - 7, 103, x + 7, 103, PINKD), R(d, x - 8, 104, x + 8, 105, TOPL)
        for q in (-7, 6): R(d, x + q, 106, x + q + 1, 127, TOP)
        R(d, x - 6, 117, x + 6, 118, TOP)


def booth(d, a, face):
    """A mustard leather bench in profile: its back at a, the seat toward `face`; 26 px deep."""
    f = face; r = lambda p, y0, q, y1, c: R(d, min(a + f * p, a + f * q), y0, max(a + f * p, a + f * q), y1, c)
    r(0, 84, 2, 127, WOODD), r(3, 83, 8, 112, MUS), r(4, 81, 7, 82, MUSL), r(9, 85, 9, 110, MUSD), r(3, 84, 3, 112, MUSD), r(5, 84, 5, 108, MUSL)
    r(3, 110, 25, 121, MUS), r(9, 110, 25, 110, MUSL), r(3, 119, 25, 121, MUSD), r(25, 112, 25, 120, MUSD), r(4, 122, 23, 127, MUSDD)


def lobos_table(d, x, w=38, top=102):
    a, b = x - w // 2, x + w // 2
    R(d, a, top, b, top + 2, TOP), L(d, a, top, b, top, TOPL), L(d, a, top + 3, b, top + 3, TOPD)
    R(d, x - 2, top + 4, x - 1, 125, STEEL), R(d, x + 1, top + 4, x + 2, 125, STEELD), R(d, x - 9, 126, x + 9, 127, STEELD)
    for q in (-16, 4):
        for i in range(13): d.point((x + q + i, top), fill=MAT[(i // 2) % 5]), d.point((x + q + i, top + 1), fill=MAT[(i // 2) % 5])
        R(d, x + q + 2, top - 1, x + q + 9, top - 1, (60, 90, 160)), R(d, x + q + 4, top - 3, x + q + 8, top - 2, (250, 250, 246))
    for q in (-4, 3): R(d, x + q, top - 7, x + q + 2, top - 3, (214, 232, 240)), R(d, x + q, top - 2, x + q + 2, top - 1, (40, 60, 170))
    R(d, x - 1, top - 4, x + 1, top - 1, (40, 30, 34)), d.point((x, top - 3), fill=(255, 200, 90))


def name(im, x, y, lines=("LOS LOBOS",)):
    """White letters on the wood, as on the real sign's board."""
    f = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 9)
    for i, s in enumerate(lines):
        g = Image.new("L", (90, 16)); e = ImageDraw.Draw(g); q = 1
        for ch in s: e.text((q, 1), ch, font=f, fill=255); q += round(e.textlength(ch, font=f)) + 1
        g = g.crop(g.getbbox()).point(lambda v: 255 if v > 120 else 0); im.paste((246, 242, 234), (x, y + 10 * i), g)


def painting(d, a, y, w=26, h=28):
    R(d, a, y, a + w, y + h, (34, 30, 34)), R(d, a + 3, y + 3, a + w - 3, y + h - 3, (240, 234, 222)); m, c = a + w // 2, y + h // 2
    for q in range(-7, 8):
        for r in range(-7, 8):
            if q * q + r * r < 50 and not (q > 2 and abs(r) < q - 2): d.point((m + q, c + r), fill=((206, 96, 56), (60, 110, 130), (236, 178, 90), (60, 44, 48))[((q + abs(r)) // 2) % 4])


def lobos(look, words=True):
    im, d = canvas(); R(d, 0, 0, W - 1, H - 1, WHT)
    for y in range(13, 122, 4):
        for x in range((y // 4) % 2 * 4, W, 8): d.point((x, y), fill=WHTD)
    if look == "a":
        boards(d, 0, 71), boards(d, 238, W - 1)
        catrina(d, 35, 36), bar(d, 78, 116), name(im, 9, 20)
        booth(d, 150, 1), booth(d, 230, -1), lobos_table(d, 190)
        skull(d, 164, 34, (70, 90, 160), ((240, 150, 50), (250, 214, 90), (214, 70, 60))), skull(d, 216, 34, (242, 236, 224), ((200, 190, 176),))
        basket(d, 190, 42, (120, 190, 186), (70, 130, 130))
        for x, y, c, cd in ((85, 14, (60, 56, 58), (30, 28, 32)), (109, 14, (222, 206, 50), (160, 140, 30))): basket(d, x, y, c, cd)
    else:
        boards(d, 0, W - 1); R(d, 106, 11, 148, 121, WHT)
        bar(d, 46, 98)
        for x in (104, 147): R(d, x, 11, x + 2, 127, WOODL), L(d, x + 2, 11, x + 2, 127, WOODDD)          # the plain panel's posts
        R(d, 107, 122, 146, 127, WOODD), L(d, 107, 121, 146, 121, WHTL)
        if words: name(im, 8, 22, ("LOS", "LOBOS"))
        a, b = 160, 222
        R(d, a - 3, 22, b + 3, 78, WOODDD), R(d, a, 25, b, 75, GLASS), R(d, 190, 25, 192, 75, WOODD), L(d, a - 4, 79, b + 4, 79, WOODL)
        booth(d, 150, 1), booth(d, 230, -1), lobos_table(d, 190)
        skull(d, 254, 24, (70, 90, 160), ((240, 150, 50), (250, 214, 90), (214, 70, 60)))
        basket(d, 190, 42, (222, 206, 50), (160, 140, 30))
        for x, y, c, cd in ((59, 14, (60, 56, 58), (30, 28, 32)), (85, 14, (240, 200, 180), (190, 150, 130))): basket(d, x, y, c, cd)
    for q in ((121, 149), (233, 237)) if look == "a" else ():
        R(d, q[0], 122, q[1], 127, WOODD), L(d, q[0], 121, q[1], 121, WHTL)
    coffers(d)
    for x in range(W):                      # the herringbone's front edge
        for y in range(U): d.point((x, H + y), fill=WOODDD if y == 0 or x % 14 == 0 else TOPL if (x // 14) % 2 else TOP)
    return im


def couple():
    """What stands round Le Bistro's couple, on its own: the chairs behind them, the table before them."""
    out = []
    for part in ("chairs", "table"):
        im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im)
        (chair(d, 172, 1), chair(d, 240, -1)) if part == "chairs" else table(d, 206, 28)
        out.append(im)
    return out


if __name__ == "__main__":
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    for n, im in zip(("couple-chairs", "couple-table"), couple()): im.save(out / f"{n}.png")
    for n, f in (("bistro", bistro), ("lobos", lobos)): f("b", False).crop((CUT, 0, CUT + 256, H)).save(out / f"in-{n}.png")     # (PixelLab's input)
    for k in "ab": bistro(k).save(out / f"bistro-{k}.png"), lobos(k).save(out / f"lobos-{k}.png")
