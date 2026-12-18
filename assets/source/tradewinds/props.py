"""What stands on Tradewinds' floor (the user, 2026-12-18: "Let's repopulate it with the props that make sense both visually and in terms of placement"), drawn flat by rule at the
game's size (her 59 px), each under the cabinet it belongs to, for the user's choice, then for PixelLab to redraw in place. The photos: r=3745 (roughs.py).
    python props.py <folder>: each piece, transparent; sheet-a.png, sheet-b.png on green, the generator's inputs."""
import sys
from PIL import Image, ImageDraw
from roughs import (MAH, MAHL, MAHD, MAHDD, BRASS, BRASSL, BLACK, PERF, BOTT, CLOTH, LIT, GLOWL, R, bottle, flacon)
GREEN = (0, 177, 64)
NAVY, NAVYL, GLASS, GLASSL, STEEL, STEELD, CREAM, STRAW, STRAWD, SKIN = (44, 54, 96), (66, 80, 134), (206, 226, 224), (240, 250, 248), (170, 178, 188), (104, 110, 124), (244, 238, 224), (232, 204, 140), (190, 152, 88), (226, 206, 184)
LAQ, LAQL, LAQD, LAQDD = (238, 230, 214), (252, 248, 238), (206, 194, 172), (120, 104, 92)        # (cream lacquer, as the real counters: cherry ones are lost against the cherry wall)
STONE, STONEL = (70, 62, 72), (112, 102, 112)
def new(w, h): im = Image.new("RGBA", (w, h)); return im, ImageDraw.Draw(im)

def perfume():
    """The testers' table: two steps of bottles."""
    im, d = new(46, 44); R(d, 1, 24, 44, 43, LAQ); R(d, 0, 22, 45, 24, STONE); R(d, 0, 22, 45, 22, STONEL); R(d, 1, 25, 44, 25, LAQD); d.rectangle((5, 29, 40, 39), outline=LAQD); R(d, 1, 42, 44, 43, LAQDD)
    R(d, 12, 14, 33, 21, CREAM); R(d, 11, 13, 34, 14, BRASSL)
    for k, x in enumerate((1, 36, 41 - 2)): flacon(d, x + (k > 0), 21, PERF[k], 6)
    for k, x in enumerate((13, 21, 27)): flacon(d, x, 12, PERF[(k + 2) % 5], 6)
    return im
def tees():
    """Folded T-shirts in stacks on a clothed table."""
    im, d = new(66, 38); R(d, 0, 14, 65, 37, NAVY); R(d, 0, 14, 65, 15, NAVYL)
    for x in range(5, 64, 9): R(d, x, 17, x, 37, (34, 42, 78))
    for k, (x, n) in enumerate(((2, 4), (18, 3), (34, 5), (50, 3))):
        for j in range(n): R(d, x, 13 - j * 3, x + 13, 12 - j * 3 + 1, CLOTH[(k * 2 + j) % 6]); R(d, x, 11 - j * 3, x + 13, 11 - j * 3, tuple(min(255, c + 24) for c in CLOTH[(k * 2 + j) % 6]))
    return im
def mannequin():
    """A shop's figure in a sundress and a straw hat."""
    im, d = new(26, 60); R(d, 12, 46, 13, 57, STEEL); R(d, 6, 57, 19, 59, STEELD)
    R(d, 11, 9, 14, 13, SKIN); d.ellipse((8, 2, 17, 11), fill=SKIN); d.ellipse((2, 4, 23, 8), fill=STRAW); d.pieslice((7, 0, 18, 10), 180, 360, fill=STRAW); R(d, 7, 4, 18, 5, CLOTH[4])
    R(d, 7, 13, 18, 16, SKIN); d.polygon([(8, 15), (17, 15), (16, 27), (22, 47), (3, 47), (9, 27)], fill=CLOTH[0]); R(d, 8, 27, 17, 28, CREAM); R(d, 5, 16, 6, 30, SKIN); R(d, 19, 16, 20, 30, SKIN)
    for x, y in ((8, 34), (14, 32), (18, 40), (10, 42)): R(d, x, y, x + 1, y + 1, CREAM)
    return im
def crates():
    """Two wooden crates of bottles, one on the other."""
    im, d = new(24, 42)
    for y in (13, 30):
        for k, x in enumerate((2, 7, 12, 17)): bottle(d, x, y + 4, BOTT[(k + y) % 5], 12)
        R(d, 0, y, 23, y + 11, STRAWD); R(d, 0, y, 23, y, STRAW); R(d, 0, y + 5, 23, y + 5, MAHD); R(d, 0, y + 11, 23, y + 11, MAHDD)
    return im
def glasses():
    """A turning tower of sunglasses, a mirror on its top."""
    im, d = new(20, 56); R(d, 8, 48, 11, 53, STEELD); R(d, 3, 53, 16, 55, STEELD); R(d, 3, 10, 16, 48, CREAM); R(d, 3, 10, 3, 48, STEEL); R(d, 16, 10, 16, 48, STEEL); R(d, 4, 0, 15, 8, STEELD); R(d, 5, 1, 14, 7, GLASSL)
    for j, y in enumerate(range(13, 47, 5)):
        c = (BLACK, CLOTH[4], MAHDD, CLOTH[2], BLACK, CLOTH[3], MAHDD)[j]; R(d, 5, y, 8, y + 2, c); R(d, 11, y, 14, y + 2, c); R(d, 8, y, 11, y, c)
    return im
def hats():
    """Straw hats and a beach bag on a stand."""
    im, d = new(22, 52); R(d, 10, 4, 11, 49, MAHD); R(d, 4, 49, 17, 51, MAHDD)
    for y, x, c in ((2, 0, CLOTH[2]), (14, 2, CLOTH[4]), (26, 0, CLOTH[5])): d.ellipse((x, y + 5, x + 19, y + 9), fill=STRAW); d.pieslice((x + 4, y, x + 15, y + 11), 180, 360, fill=STRAW); R(d, x + 4, y + 5, x + 15, y + 6, c)
    R(d, 4, 39, 17, 47, CREAM); [R(d, 4, y, 17, y, CLOTH[2]) for y in (41, 44)]; d.arc((6, 33, 15, 44), 180, 360, fill=STRAWD); return im
def checkout():
    """The counter: its till, a stand of sweets, paper bags."""
    im, d = new(94, 48); R(d, 2, 22, 91, 47, LAQ); R(d, 0, 19, 93, 22, STONE); R(d, 0, 19, 93, 19, STONEL); R(d, 2, 45, 91, 47, LAQDD)
    for x in (6, 35, 64): d.rectangle((x, 27, x + 24, 41), outline=LAQD)
    R(d, 2, 23, 91, 23, BRASS)
    R(d, 38, 12, 58, 18, STEELD); R(d, 40, 8, 56, 12, STEEL); R(d, 46, 0, 56, 7, BLACK); R(d, 47, 1, 55, 6, (120, 200, 190)); R(d, 41, 9, 48, 11, CREAM)
    R(d, 6, 4, 24, 18, MAHD)
    for j, y in enumerate((7, 12, 17)): [R(d, x, y - 2, x + 2, y, (CLOTH + PERF)[(i + j * 2) % 11]) for i, x in enumerate(range(8, 22, 4))]
    for k, (x, c) in enumerate(((70, CREAM), (79, CLOTH[5]))): R(d, x, 9, x + 8, 18, c); d.arc((x + 2, 5, x + 6, 13), 180, 360, fill=MAHDD)
    return im
def showcase():
    """Jewellery and watches in a lit glass case."""
    im, d = new(66, 38); R(d, 0, 18, 65, 37, LAQ); R(d, 0, 35, 65, 37, LAQDD); d.rectangle((4, 22, 30, 32), outline=LAQD); d.rectangle((35, 22, 61, 32), outline=LAQD)
    R(d, 0, 0, 65, 17, BRASS); R(d, 1, 1, 64, 16, GLOWL); R(d, 1, 13, 64, 16, LIT); R(d, 1, 17, 64, 17, MAHDD); R(d, 32, 1, 33, 16, BRASS)
    for x in (5, 19): d.polygon([(x + 2, 4), (x + 5, 4), (x + 8, 13), (x - 1, 13)], fill=NAVY); d.arc((x + 1, 3, x + 6, 10), 0, 180, fill=BRASSL); R(d, x + 3, 9, x + 4, 10, CLOTH[4])
    for x in (37, 45, 53): R(d, x + 1, 5, x + 4, 13, MAHDD); d.ellipse((x, 6, x + 5, 11), fill=STEEL); R(d, x + 2, 8, x + 3, 9, BLACK)
    R(d, 60, 10, 62, 12, CLOTH[5]); return im
def luggage():
    """Two trolley cases."""
    im, d = new(32, 46)
    for x, y, w, c, l in ((0, 12, 18, CLOTH[5], (150, 206, 196)), (17, 24, 14, CLOTH[0], (246, 140, 96))):
        R(d, x + 4, y - 11, x + 4, y, STEELD); R(d, x + w - 5, y - 11, x + w - 5, y, STEELD); R(d, x + 4, y - 12, x + w - 5, y - 11, BLACK); R(d, x, y, x + w - 1, 43, c); R(d, x, y, x + w - 1, y, l)
        for k in range(x + 3, x + w - 1, 4): R(d, k, y + 2, k, 41, tuple(int(v * .82) for v in c))
        R(d, x + 1, 44, x + 3, 45, BLACK); R(d, x + w - 4, 44, x + w - 2, 45, BLACK)
    return im
PROPS = dict(perfume=perfume, tees=tees, mannequin=mannequin, crates=crates, glasses=glasses, checkout=checkout, hats=hats, showcase=showcase, luggage=luggage)
PLACES = dict(perfume=46, tees=154, mannequin=203, crates=240, checkout=332, glasses=474, hats=543, showcase=595, luggage=650)    # (their middles, px from 172 m)
SHEETS = dict(a=("perfume", "tees", "mannequin", "crates", "glasses"), b=("checkout", "showcase", "luggage", "hats"))
if __name__ == "__main__":
    O = sys.argv[1]
    for k, f in PROPS.items(): f().save(f"{O}/prop-{k}.png")
    for s, names in SHEETS.items():
        im = Image.new("RGBA", (256, 64), GREEN + (255,)); ims = [PROPS[n]() for n in names]; gap = (256 - sum(i.width for i in ims)) // (len(ims) + 1); x = gap
        for n, i in zip(names, ims): im.alpha_composite(i, (x, 62 - i.height)); print(s, n, x, 62 - i.height, i.size); x += i.width + gap
        im.convert("RGB").save(f"{O}/sheet-{s}.png")
