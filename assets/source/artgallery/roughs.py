"""Deck 7's Art Gallery (130 to 150 m) drawn flat by rule at the game's size, for the user's choice, then for PixelLab to redraw in place. 960 x 128 px, the ceiling to the floor.
The user, 2026-12-18: "Let's generate and decorate it properly. But don't give it the dark wood tone as in the photos, just because we already have too much of it." From the Norwegian Sun's own
(a public gallery, cruisedeckplans.com, r=3747; reference/art-gallery-7/, not in the repository, none sent anywhere): large pictures in heavy frames hung close, some in two rows, the lit ceiling, a metal plate.
    n (7N): a salon: sage walls in white mouldings, a white panelled dado, gilt frames under brass picture lamps, two arched niches.
    o (7O): a modern gallery: warm light grey, each picture in its own pool of light from a ceiling track, two lit square niches, steel letters.
**The user's: n (7N), 2026-12-18.** Sent in four, no words on the plate, joined where the wall is plain (x 242, 450, 704): send-0.png to send-3.png, from columns 0, 232, 448, 704.
What stands before it stays (px from 130 m): the captain's easel 115, benches 283 and 658, the dancer 422, the cat 480, the sunset's easel 835, the bronze 922; the two carriers pass from 202 to 744.
    python roughs.py <folder>"""
import sys
from PIL import Image, ImageDraw
W, H = 960, 128
WHITE, WHITED, WHITEDD, GLOWL, GLOW = (246, 244, 238), (214, 212, 204), (176, 174, 168), (255, 248, 220), (255, 232, 170)
SAGE, SAGEL, SAGED = (150, 174, 164), (168, 190, 180), (126, 150, 142)
GREY, GREYL, GREYD = (206, 201, 191), (232, 227, 215), (184, 178, 168)
GOLD, GOLDL, GOLDD, BLACK, SILV, STEEL = (206, 156, 72), (246, 212, 130), (142, 98, 44), (44, 40, 48), (190, 194, 200), (120, 126, 136)
R = lambda d, a, y0, b, y1, c: d.rectangle((a, y0, b, y1), fill=c)
F = {"A": "01110 11011 10001 10001 11111 10001 10001", "R": "11110 10001 10001 11110 10100 10010 10001", "T": "11111 00100 00100 00100 00100 00100 00100", "G": "01111 10000 10000 10011 10001 10001 01111",
     "L": "1000 1000 1000 1000 1000 1000 1111", "E": "1111 1000 1000 1110 1000 1000 1111", "Y": "10001 10001 01010 00100 00100 00100 00100"}
def word(d, x, y, t, c, gap):
    for ch in t:
        g = F[ch].split()
        for j, r in enumerate(g):
            for i, v in enumerate(r):
                if v == "1": d.point((x + i, y + j), fill=c)
        x += len(g[0]) + gap
def width(t, gap): return sum(len(F[c].split()[0]) + gap for c in t) - gap
# The pictures: each draws itself in its box (x0, y0, x1, y1).
def abstract(d, a, b, c, e):
    R(d, a, b, c, e, (236, 226, 204)); w, h = c - a, e - b
    for k, col in enumerate(((206, 72, 56), (44, 138, 104), (40, 108, 150), (226, 160, 60), (96, 70, 120))): d.polygon([(a + w * k // 6, b + (k * 7) % h), (a + w * (k + 2) // 6, b + (k * 13) % h), (a + w * (k + 1) // 6, e - (k * 5) % (h // 2))], fill=col)
def blue(d, a, b, c, e):
    R(d, a, b, c, e, (222, 234, 226)); m, h = (a + c) // 2, e - b; d.ellipse((a + 3, b + h // 12, m + 3, e - h // 5), fill=(72, 100, 186)); d.ellipse((m - 2, b + h // 7, c - 3, e - h // 10), fill=(62, 70, 136)); R(d, m - 1, b + h // 5, m, e - h // 4, (222, 234, 226))
def harbour(d, a, b, c, e):
    h = e - b; R(d, a, b, c, b + h // 2, (186, 206, 214)); R(d, a, b + h // 2, c, e, (112, 142, 158))
    for k, x in enumerate(range(a, c - 8, 10)): R(d, x, b + h // 2 - 7 - k % 3 * 3, x + 8, b + h // 2, ((190, 110, 84), (214, 190, 140), (150, 92, 80))[k % 3])
    for x in (a + 10, a + 30): d.polygon([(x, e - 8), (x + 12, e - 8), (x + 10, e - 5), (x + 2, e - 5)], fill=(90, 56, 44)); R(d, x + 5, e - 20, x + 6, e - 8, (90, 56, 44)); d.polygon([(x + 7, e - 19), (x + 12, e - 10), (x + 7, e - 10)], fill=WHITE)
def sea(d, a, b, c, e):
    h = e - b; R(d, a, b, c, b + h * 2 // 5, (206, 214, 214)); R(d, a, b + h * 2 // 5, c, e, (40, 84, 124))
    for y in range(b + h * 2 // 5 + 4, e, 6): [R(d, x, y, min(c, x + 7), y + 1, (206, 230, 230)) for x in range(a + (y % 4) * 4, c, 18)]
def flowers(d, a, b, c, e):
    R(d, a, b, c, e, (58, 48, 44)); m = (a + c) // 2; R(d, m - 5, e - 16, m + 5, e - 4, (70, 110, 140)); R(d, a, e - 4, c, e, (120, 80, 50))
    for k, (x, y) in enumerate(((0, 18), (-9, 14), (9, 13), (-6, 25), (6, 26), (0, 32), (-12, 22), (12, 22))): d.ellipse((m + x - 4, e - 12 - y, m + x + 4, e - 4 - y), fill=((224, 90, 100), (244, 220, 200), (240, 170, 70))[k % 3])
def ship(d, a, b, c, e):
    h = e - b; R(d, a, b, c, e, (120, 168, 210)); R(d, a, e - h // 4, c, e, (44, 92, 140)); m = (a + c) // 2; y = e - h // 4
    d.polygon([(m - 20, y - 5), (m + 22, y - 6), (m + 16, y + 3), (m - 15, y + 3)], fill=(84, 54, 40))
    for x, t in ((-12, 22), (0, 28), (11, 22)): R(d, m + x, y - t, m + x, y - 5, (84, 54, 40)); R(d, m + x - 5, y - t + 2, m + x + 5, y - t // 2 - 3, WHITE); R(d, m + x - 6, y - t // 2, m + x + 6, y - 8, WHITE)
def autumn(d, a, b, c, e):
    R(d, a, b, c, e, (64, 60, 96)); m = (a + c) // 2; d.polygon([(m - 2, b + 10), (m + 2, b + 10), (m + 8, e), (m - 8, e)], fill=(240, 190, 90))
    for k, (x, y) in enumerate(((-12, 6), (10, 5), (-9, 14), (12, 14), (-13, 22), (13, 23))): d.ellipse((m + x - 6, b + y - 5, m + x + 6, b + y + 5), fill=((226, 92, 48), (240, 160, 50), (70, 130, 80))[k % 3])
def fruit(d, a, b, c, e):
    R(d, a, b, c, e, (214, 196, 160)); R(d, a, e - 7, c, e, (126, 88, 64)); m = (a + c) // 2; d.pieslice((m - 12, e - 16, m + 12, e), 0, 180, fill=(70, 100, 150))
    for x, col in ((-7, (232, 126, 48)), (0, (206, 66, 60)), (7, (140, 170, 70))): d.ellipse((m + x - 5, e - 17, m + x + 5, e - 7), fill=col)
def palms(d, a, b, c, e):
    R(d, a, b, c, e - 10, (246, 190, 140)); R(d, a, e - 10, c, e - 4, (60, 130, 150)); R(d, a, e - 4, c, e, (236, 214, 160)); x = a + 9; d.line((x, e - 3, x + 3, b + 8), fill=(70, 50, 50), width=2)
    for dx, dy in ((-9, 2), (-6, -4), (9, 3), (8, -4)): d.line((x + 3, b + 8, x + 3 + dx, b + 8 + dy), fill=(50, 96, 74), width=2)
def hang(d, f, m, y0, w, h, frame, lamp=False):
    """A picture w x h with its frame, its middle at m, its top at y0."""
    a, b, c, e = m - w // 2, y0, m - w // 2 + w - 1, y0 + h - 1
    base, lit, dark = dict(gold=(GOLD, GOLDL, GOLDD), black=(BLACK, (84, 78, 90), (24, 22, 28)), silver=(SILV, (232, 234, 236), STEEL))[frame]
    R(d, a, b, c, e, base); d.rectangle((a, b, c, e), outline=dark); d.line((a + 1, b + 1, c - 1, b + 1), fill=lit); d.line((a + 1, b + 1, a + 1, e - 1), fill=lit); d.rectangle((a + 4, b + 4, c - 4, e - 4), outline=dark)
    i = 5
    if frame != "gold": R(d, a + 5, b + 5, c - 5, e - 5, WHITE); i = 8
    im = Image.new("RGB", (w - 2 * i, h - 2 * i)); f(ImageDraw.Draw(im), 0, 0, w - 2 * i - 1, h - 2 * i - 1); d._image.paste(im, (a + i, b + i))       # (never over its frame)
    if lamp: R(d, m - 8, y0 - 5, m + 8, y0 - 4, GOLDL); R(d, m, y0 - 4, m, y0 - 1, GOLDD); R(d, m - 8, y0 - 3, m + 8, y0 - 3, GOLDD)

PANELS = ((80, 150), (165, 239), (246, 320), (328, 396 - 4), (452, 508), (539, 613), (621, 695), (702, 776), (786, 884))
def room_n(words=True):
    im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im)
    R(d, 0, 0, W, 4, WHITE); R(d, 0, 5, W, 5, WHITED); R(d, 0, 6, W, 8, GLOWL); R(d, 0, 9, W, 9, GLOW); R(d, 0, 10, W, 13, WHITE); R(d, 0, 14, W, 14, WHITEDD)
    for x in range(20, W, 40): R(d, x - 3, 2, x + 3, 3, GLOWL)
    R(d, 0, 15, W, 91, SAGE); R(d, 0, 92, W, 94, WHITE); R(d, 0, 95, W, 95, WHITEDD); R(d, 0, 96, W, 127, (236, 234, 226)); R(d, 0, 121, W, 127, WHITE); R(d, 0, 121, W, 121, WHITED)
    for a, b in PANELS:
        d.rectangle((a, 18, b, 88), outline=WHITE); d.rectangle((a + 1, 19, b - 1, 87), outline=SAGED); R(d, a + 2, 20, b - 2, 86, SAGEL)
        d.rectangle((a, 99, b, 117), outline=WHITED); d.line((a + 1, 118, b + 1, 118), fill=WHITEDD)
    for m in (422, 922):                                        # the niches, for the dancer and the bronze
        R(d, m - 27, 44, m + 27, 120, WHITE); d.pieslice((m - 27, 17, m + 27, 71), 180, 360, fill=WHITE); d.rectangle((m - 27, 44, m - 27, 120), fill=WHITEDD); d.rectangle((m + 27, 44, m + 27, 120), fill=WHITEDD)
        R(d, m - 22, 44, m + 22, 120, SAGED); d.pieslice((m - 22, 22, m + 22, 66), 180, 360, fill=SAGED); d.pieslice((m - 12, 24, m + 12, 48), 180, 360, fill=GLOW); d.polygon([(m - 12, 36), (m + 12, 36), (m + 18, 110), (m - 18, 110)], fill=(176, 196, 180))
    if True:
        R(d, 8, 30, 70, 58, SILV); d.rectangle((8, 30, 70, 58), outline=STEEL); d.rectangle((10, 32, 68, 56), outline=(226, 228, 232))
        if words: word(d, 39 - width("ART", 3) // 2, 35, "ART", BLACK, 3); word(d, 39 - width("GALLERY", 2) // 2, 46, "GALLERY", BLACK, 2)
    hang(d, abstract, 202, 28, 48, 56, "silver", True); hang(d, harbour, 283, 31, 66, 50, "gold", True)
    hang(d, palms, 360, 23, 46, 30, "black"); hang(d, fruit, 360, 56, 46, 30, "gold")
    hang(d, sea, 576, 31, 66, 50, "silver", True); hang(d, flowers, 658, 28, 48, 56, "gold", True); hang(d, ship, 739, 31, 66, 50, "gold", True)
    hang(d, blue, 811, 26, 42, 30, "black"); hang(d, autumn, 859, 26, 42, 30, "gold"); return im

def room_o(words=True):
    im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im)
    R(d, 0, 0, W, 5, WHITE); R(d, 0, 6, W, 7, WHITED); R(d, 0, 8, W, 8, WHITEDD); R(d, 0, 9, W, 127, GREY); R(d, 0, 10, W, 11, BLACK); R(d, 0, 118, W, 119, GREYD); R(d, 0, 120, W, 127, (150, 144, 138)); R(d, 0, 120, W, 120, (176, 170, 162))
    L = ((115, None, 0, 0, 0, None), (202, abstract, 26, 54, 64, "black"), (283, harbour, 30, 72, 56, "gold"), (360, blue, 26, 50, 64, "silver"), (480, None, 0, 0, 0, None), (576, sea, 30, 72, 56, "silver"), (658, flowers, 26, 52, 64, "gold"), (739, ship, 30, 72, 56, "gold"), (835, None, 0, 0, 0, None))
    for m, f, y, w, h, fr in L:
        d.polygon([(m - 8, 20), (m + 8, 20), (m + 42, 112), (m - 42, 112)], fill=(220, 215, 203)); d.ellipse((m - 36, 28, m + 36, 112), fill=GREYL)
    for m, f, y, w, h, fr in L:
        R(d, m - 2, 11, m + 1, 13, BLACK); d.polygon([(m - 4, 13), (m + 3, 13), (m + 5, 19), (m - 6, 19)], fill=BLACK); R(d, m - 5, 20, m + 4, 20, GLOWL)
        if f: hang(d, f, m, y, w, h, fr); R(d, m + w // 2 + 2, y + h - 8, m + w // 2 + 7, y + h - 4, WHITE)
    for m in (422, 922): R(d, m - 26, 30, m + 26, 119, GREYD); R(d, m - 24, 32, m + 24, 119, GLOW); R(d, m - 24, 48, m + 24, 119, (244, 230, 196)); R(d, m - 24, 80, m + 24, 119, GREYL); R(d, m - 24, 32, m + 24, 33, GLOWL)
    if words: word(d, 10, 36, "ART", STEEL, 3); word(d, 10, 48, "GALLERY", STEEL, 3)
    return im
ROOMS = {"7N": room_n, "7O": room_o}
if __name__ == "__main__":
    for k, f in ROOMS.items(): f().save(f"{sys.argv[1]}/rough-{k}.png")
    c = room_n(False)
    for n, x in enumerate((0, 232, 448, 704)): c.crop((x, 0, x + 256, 128)).save(f"{sys.argv[1]}/send-{n}.png")
