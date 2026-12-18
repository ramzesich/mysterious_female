"""Deck 7's Tradewinds (172 to 186 m) drawn flat by rule at the game's size, for the user's choice, then for PixelLab to redraw in place. 672 x 128 px, the ceiling to the floor.
After the Norwegian Sun's own shops (a public gallery, cruisedeckplans.com, r=3745; reference/tradewinds-7/, not in the repository, none sent anywhere):
    f (7F): the shop: mahogany pillars, built-in cabinets glowing with perfume, bottles and gifts under white headers, emerald panels hung with clothes, the black TRADEWINDS board over the till.
    g (7G): the gallery side: a frieze of painted sky and palm leaves, glass bowl lamps, a long run of rosewood and glass show cases, lit inside.
**The user's: f (7F), its wood lighter, 2026-12-18.** Sent in three, no words on the board, joined at the pillars at 224 and 448: send-0.png (0 to 255), send-1.png (208 to 463), send-2.png (416 to 671).
The goods stand over row 80: under it plain wood, behind what stands on the floor and the people.
    python roughs.py <folder>"""
import sys
from PIL import Image, ImageDraw
W, H = 672, 128
MAH, MAHL, MAHD, MAHDD = (188, 116, 70), (216, 148, 96), (154, 88, 54), (96, 52, 38)        # (cherry: the user, "7F, but let's give the wood a lighter tone"; it was 140, 62, 38)
CEIL, CEILD, GLOWL = (236, 232, 222), (204, 198, 188), (255, 246, 212)
LIT, LITD, SHELF, HEAD = (255, 238, 190), (240, 212, 150), (214, 178, 120), (250, 248, 240)
EMER, EMERL, EMERD = (24, 96, 80), (40, 120, 100), (14, 70, 62)
BRASS, BRASSL, BLACK = (206, 156, 72), (246, 212, 130), (34, 32, 40)
SKY, SKYL, LEAF, LEAFD = (112, 176, 220), (206, 230, 244), (70, 128, 74), (44, 92, 60)
PERF = ((232, 140, 170), (150, 200, 226), (240, 214, 120), (190, 160, 220), (160, 214, 190))
BOTT = ((58, 96, 62), (150, 84, 36), (196, 222, 232), (116, 40, 44), (212, 160, 60))
CLOTH = ((232, 104, 60), (244, 240, 230), (70, 110, 178), (226, 180, 70), (196, 60, 72), (120, 180, 170))
R = lambda d, a, y0, b, y1, c: d.rectangle((a, y0, b, y1), fill=c)
F = {"T": "11111 11111 00100 00100 00100 00100 00100 00100 00100", "R": "11110 11011 10011 10011 11110 11100 10110 10011 10011", "A": "00100 01110 01010 11011 11011 11111 11011 10001 10001",
     "D": "11110 11011 10001 10001 10001 10001 10001 11011 11110", "E": "11111 11000 11000 11000 11110 11000 11000 11000 11111", "W": "1000001 1000001 1001001 1001001 1011101 1010101 1110111 0110110 0100010",
     "I": "11 11 11 11 11 11 11 11 11", "N": "10001 11001 11001 11101 10101 10111 10011 10011 10001", "S": "01111 11000 10000 11000 01110 00011 00001 00011 11110"}
S = {"T": "111 010 010 010 010", "A": "010 101 111 101 101", "X": "101 101 010 101 101", "&": "0100 1010 0100 1010 0101", "D": "110 101 101 101 110", "U": "101 101 101 101 111", "Y": "101 101 010 010 010",
     "F": "111 100 110 100 100", "R": "110 101 110 101 101", "E": "111 100 110 100 111", " ": "0 0 0 0 0",
     "P": "110 101 110 100 100", "M": "10001 11011 10101 10001 10001", "H": "101 101 111 101 101", "N": "1001 1101 1011 1001 1001", "B": "110 101 110 101 110", "G": "0111 1000 1011 1001 0111", "S": "011 100 010 001 110"}
def word(d, x, y, t, f, c, gap):
    for ch in t:
        g = f[ch].split()
        for j, r in enumerate(g):
            for i, v in enumerate(r):
                if v == "1": d.point((x + i, y + j), fill=c)
        x += len(g[0]) + gap
def width(t, f, gap): return sum(len(f[c].split()[0]) + gap for c in t) - gap

def base(d):
    R(d, 0, 0, W, 5, CEIL); R(d, 0, 6, W, 6, CEILD); R(d, 0, 7, W, 9, GLOWL); R(d, 0, 10, W, 12, CEIL); R(d, 0, 13, W, 13, CEILD); R(d, 0, 14, W, 127, MAH)
    for x in range(21, W, 42): R(d, x - 3, 2, x + 3, 3, GLOWL)
def plinth(d, a, b):
    R(d, a, 81, b, 127, MAH); R(d, a, 81, b, 82, MAHL); R(d, a, 83, b, 83, MAHDD); R(d, a, 122, b, 127, MAHD)
    n = max(1, round((b - a) / 34)); w = (b - a) / n
    for k in range(n): x = round(a + k * w); d.rectangle((x + 3, 88, round(a + (k + 1) * w) - 3, 117), outline=MAHD); d.line((x + 4, 118, round(a + (k + 1) * w) - 3, 118), fill=MAHL)
def pillar(d, x): R(d, x - 5, 14, x + 5, 127, MAH); R(d, x - 5, 14, x - 4, 127, MAHL); R(d, x + 4, 14, x + 5, 127, MAHDD); R(d, x - 7, 14, x + 7, 18, MAHD); R(d, x - 7, 120, x + 7, 127, MAHD)
def bottle(d, x, y, c, h=11, w=4): R(d, x, y - h + 4, x + w - 1, y, c); R(d, x + 1, y - h, x + w - 2, y - h + 3, MAHDD if c != BOTT[0] else BRASS)
def flacon(d, x, y, c, w=6): R(d, x, y - 6, x + w - 1, y, c); R(d, x + w // 2 - 1, y - 8, x + w // 2, y - 7, BRASS)
def bag(d, x, y, c): R(d, x, y - 6, x + 10, y, c); d.arc((x + 2, y - 11, x + 8, y - 3), 180, 360, fill=MAHDD)
def box(d, x, y, c): R(d, x, y - 6, x + 9, y, c); R(d, x + 4, y - 6, x + 5, y, BRASSL)
def cabinet(d, a, b, goods, head=True):
    """A built-in cabinet, its back lit: a white header, three shelves."""
    top = 18; R(d, a, top, b, 80, MAHD)
    if head: R(d, a + 2, top + 1, b - 2, top + 8, HEAD); top += 10
    R(d, a + 2, top, b - 2, 79, LIT); R(d, a + 2, top, b - 2, top + 1, GLOWL)
    ys = [top + round((79 - top) * k / 3) for k in (1, 2, 3)]
    for j, y in enumerate(ys):
        R(d, a + 2, y - 1, b - 2, y, SHELF)
        if goods == "perfume": [flacon(d, x, y - 2, PERF[(k + j) % 5], 5 + (k + j) % 3) for k, x in enumerate(range(a + 6, b - 10, 11))]
        elif goods == "bottles": [bottle(d, x, y - 2, BOTT[(k // 2 + j) % 5]) for k, x in enumerate(range(a + 5, b - 6, 7))]
        elif goods == "bags": [(bag if (k + j) % 3 else box)(d, x, y - 2, (CLOTH[(k + j) % 6])) for k, x in enumerate(range(a + 7, b - 14, 18))]
        elif goods == "gifts": [box(d, x, y - 2, (BOTT + PERF)[(k * 3 + j) % 10]) for k, x in enumerate(range(a + 5, b - 11, 13))]
def emerald(d, a, b, seed):
    """An emerald slatted panel, clothes on its rail."""
    R(d, a, 18, b, 80, EMER)
    for y in range(22, 80, 6): R(d, a, y, b, y, EMERD)
    R(d, a + 3, 27, b - 3, 28, BRASS)
    for k, x in enumerate(range(a + 8, b - 18, 22)):
        c = CLOTH[(k + seed) % 6]; h = (30, 42, 34)[(k + seed) % 3]
        d.line((x + 8, 29, x + 8, 32), fill=BRASSL); d.polygon([(x + 5, 33), (x + 11, 33), (x + 17, 39), (x + 14, 42), (x + 13, 40), (x + 13 + (h > 40) * 2, 33 + h), (x + 3 - (h > 40) * 2, 33 + h), (x + 3, 40), (x + 2, 42), (x - 1, 39)], fill=c)
        if (k + seed) % 2: [R(d, x + 4, y, x + 12, y, (250, 250, 250) if c != CLOTH[1] else CLOTH[2]) for y in range(44, 32 + h, 5)]
def board(d, m, words, y=22, w=132):
    R(d, m - w // 2, y, m + w // 2, y + 27, BRASS); R(d, m - w // 2 + 1, y + 1, m + w // 2 - 1, y + 26, BLACK)
    if words:
        t, u = "TRADEWINDS", "TAX & DUTY FREE"; word(d, m - width(t, F, 4) // 2, y + 5, t, F, (252, 252, 250), 4); word(d, m - width(u, S, 2) // 2, y + 18, u, S, BRASSL, 2)
def poster(d, x, y): R(d, x, y, x + 29, y + 41, BLACK); R(d, x + 2, y + 2, x + 27, y + 39, (44, 92, 140)); d.ellipse((x + 8, y + 12, x + 21, y + 25), fill=(226, 230, 236)); R(d, x + 12, y + 3, x + 17, y + 12, (150, 160, 174)); R(d, x + 12, y + 25, x + 17, y + 37, (150, 160, 174))

def room_f(words=True):
    im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im); base(d)
    plinth(d, 0, W)
    cabinet(d, 8, 106, "perfume"); emerald(d, 118, 218, 0); cabinet(d, 230, 282, "bottles", False)
    R(d, 294, 18, 378, 80, MAH); board(d, 336, False, 22, 78)
    cabinet(d, 390, 442, "gifts", False); emerald(d, 454, 554, 3); cabinet(d, 566, 664, "bags")
    for x in (2, 112, 224, 288, 384, 448, 560, 670): pillar(d, x)
    R(d, 262, 18, 410, 80, MAH); plinth(d, 262, 410)                  # the middle: the board across it, a watch poster either side
    for x in (256, 416): pillar(d, x)
    R(d, 230, 18, 250, 80, MAH); R(d, 422, 18, 442, 80, MAH)
    cabinet(d, 230, 250, "bottles", False); cabinet(d, 422, 442, "gifts", False)
    for x in (224, 448): pillar(d, x)
    board(d, 336, words)
    return im
def room_g(words=True):
    im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im); base(d); plinth(d, 0, W)
    R(d, 0, 14, W, 37, SKY)
    for k, x in enumerate(range(-10, W, 46)): d.ellipse((x, 20 + k % 3 * 4, x + 34, 27 + k % 3 * 4), fill=SKYL)
    for x0, s in ((0, 1), (148, -1), (524, 1), (672, -1), (262, -1), (410, 1)):
        for j in range(5): d.line((x0, 14, x0 + s * (14 + j * 9), 34 - j * 4), fill=(LEAF, LEAFD)[j % 2], width=3)
    R(d, 0, 38, W, 39, CEIL); R(d, 0, 40, W, 40, CEILD); R(d, 0, 41, W, 43, MAHD)
    xs = list(range(0, W + 1, 56))
    for k, a in enumerate(xs[:-1]):
        R(d, a + 4, 44, a + 52, 80, LIT); R(d, a + 4, 44, a + 52, 45, GLOWL)
        for y in (62, 79):
            R(d, a + 4, y, a + 52, y, SHELF); g = ("perfume", "bottles", "bags", "gifts")[k % 4]
            if g == "perfume": [flacon(d, x, y - 1, PERF[(i + k) % 5]) for i, x in enumerate(range(a + 8, a + 46, 11))]
            elif g == "bottles": [bottle(d, x, y - 1, BOTT[(i // 2 + k) % 5]) for i, x in enumerate(range(a + 7, a + 48, 7))]
            elif g == "bags": [bag(d, x, y - 1, CLOTH[(i + k) % 6]) for i, x in enumerate(range(a + 8, a + 40, 16))]
            else: [box(d, x, y - 1, (BOTT + PERF)[(i * 3 + k) % 10]) for i, x in enumerate(range(a + 7, a + 42, 13))]
        R(d, a + 27, 44, a + 28, 80, MAHL)
    for x in xs: R(d, x - 4, 41, x + 3, 127, MAH); R(d, x - 4, 41, x - 4, 127, MAHL); R(d, x + 3, 41, x + 3, 127, MAHDD)
    board(d, 336, words, 14)
    for x in (84, 210, 462, 588): R(d, x, 10, x, 22, BRASS); d.pieslice((x - 17, 10, x + 17, 36), 0, 180, fill=GLOWL, outline=MAHDD); R(d, x - 18, 22, x + 18, 24, BRASS)
    return im
ROOMS = {"7F": room_f, "7G": room_g}
if __name__ == "__main__":
    for k, f in ROOMS.items(): f().save(f"{sys.argv[1]}/rough-{k}.png")
    c = room_f(False)
    for n, x in enumerate((0, 208, 416)): c.crop((x, 0, x + 256, 128)).save(f"{sys.argv[1]}/send-{n}.png")
