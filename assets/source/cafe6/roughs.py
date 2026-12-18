"""Deck 6's Internet Cafe (64 to 74 m) drawn flat by rule at the game's size, for the user's choice, then for PixelLab to redraw in place. 480 x 128 px, the ceiling to the floor.
After the Norwegian Sun's own (a public gallery, cruisedeckplans.com, r=6777; reference/internet-cafe-6/, not in the repository, none sent anywhere): polished burl walls with thin dark lines, tall curtained
windows on the sea with the promenade's rail outside, the ceiling's lit curve, the indigo INTERNET CAFE banner, the gold-framed poster, the pale skirting.
    c (6C): three windows, one behind each desk's screen, wood behind everyone who sits.
    d (6D): a run of six windows with narrow wood piers between. Not taken.
**The user's: c (6C), 2026-12-18.** Sent as two halves with no words on the banner, cut where the wall is plain (x 234, behind the third station's chair): send-fwd.png (0 to 255), send-aft.png (224 to 479).
The stations (tools/build_ship_map.py) are 84 px apart: chairs at 66, 150, 234, 318, desks 26 px aft; the checkpoint's door at 425, its lamp over it.
    python roughs.py <folder>"""
import sys
from PIL import Image, ImageDraw
W, H = 480, 128
WOOD, WOODL, WOODD, WOODDD = (172, 86, 46), (196, 108, 60), (146, 68, 38), (78, 36, 28)
CEIL, CEILD, GLOW, GLOWL = (232, 230, 226), (200, 198, 198), (255, 226, 150), (255, 246, 212)
SKIRT, SKIRTD = (222, 210, 190), (188, 174, 154)
GLASS, RAIL, FRAME = (143, 204, 242), (244, 246, 248), (58, 40, 40)
CURT, CURTL, CURTD = (204, 192, 170), (226, 216, 198), (168, 154, 134)
GOLD, GOLDL, GOLDD = (206, 156, 72), (246, 212, 130), (142, 98, 44)
INDIGO, INDIGOL, WHITE = (58, 52, 104), (96, 88, 150), (250, 250, 250)
F = {"I": "111 010 010 010 010 010 111", "N": "10001 11001 11001 10101 10011 10011 10001", "T": "11111 00100 00100 00100 00100 00100 00100", "E": "1111 1000 1000 1110 1000 1000 1111",
     "R": "1110 1001 1001 1110 1010 1001 1001", "C": "0111 1000 1000 1000 1000 1000 0111", "A": "0110 1001 1001 1111 1001 1001 1001", "F": "1111 1000 1000 1110 1000 1000 1000", "É": "1111 1000 1000 1110 1000 1000 1111"}
R = lambda d, a, y0, b, y1, c: d.rectangle((a, y0, b, y1), fill=c)

def word(d, x, y, t, c, gap=1):
    for ch in t:
        rows = F[ch].split()
        for j, r in enumerate(rows):
            for i, v in enumerate(r):
                if v == "1": d.point((x + i, y + j), fill=c)
        if ch == "É": d.point([(x + 2, y - 2), (x + 1, y - 2 + 0), (x + 2, y - 3)], fill=c)
        x += len(rows[0]) + gap
def width(t, gap=1): return sum(len(F[c].split()[0]) + gap for c in t) - gap

def wall(d):
    R(d, 0, 0, W, 4, CEIL); R(d, 0, 5, W, 5, CEILD)
    R(d, 0, 6, W, 8, GLOWL); R(d, 0, 9, W, 11, GLOW); R(d, 0, 12, W, 12, CEILD); R(d, 0, 13, W, 14, WOODDD)      # the lit curve, edge on
    for x in range(24, W, 42): R(d, x - 3, 2, x + 3, 3, GLOWL)
    R(d, 0, 15, W, 122, WOOD); R(d, 0, 15, W, 18, WOODL)
    for y in (46, 92): R(d, 0, y, W, y, WOODDD); R(d, 0, y + 1, W, y + 1, WOODL)
    R(d, 0, 119, W, 122, WOODD); R(d, 0, 123, W, 127, SKIRT); R(d, 0, 123, W, 123, SKIRTD)
def seam(d, x): R(d, x, 15, x, 122, WOODD); R(d, x + 1, 15, x + 1, 122, WOODL)

def window(d, a, b, mull=1):
    R(d, a - 2, 22, b + 2, 104, FRAME); R(d, a, 24, b, 101, GLASS); R(d, a - 4, 102, b + 4, 104, WOODDD)
    m = (a + b) // 2
    if mull: R(d, m - 1, 24, m, 101, FRAME)
    R(d, a, 50, b, 51, FRAME)
    for y in (84, 90, 96): R(d, a, y, b, y, RAIL)
    for x in range(a + 5, b, 14):
        if not (m - 2 <= x <= m + 1 and mull): R(d, x, 84, x, 101, RAIL)
def curtain(d, a, b):
    R(d, a, 21, b, 120, CURT)
    for x in range(a + 1, b, 4): R(d, x, 21, x, 120, CURTL); R(d, x + 2, 21, x + 2, 120, CURTD)
    R(d, a, 88, b, 89, GOLDD)
def rod(d, a, b): R(d, a, 19, b, 20, GOLD); R(d, a, 19, b, 19, GOLDL)

def banner(d, x, y, words=True):
    """The name: the real one's indigo banner."""
    R(d, x, y, x + 57, y + 33, INDIGO); d.rectangle((x, y, x + 57, y + 33), outline=GOLD); R(d, x + 4, y + 18, x + 53, y + 18, INDIGOL)
    if words:
        a, b = "INTERNET", "CAFÉ"
        word(d, x + 29 - width(a) // 2, y + 7, a, WHITE); word(d, x + 29 - width(b, 4) // 2, y + 23, b, GOLDL, 4)
def poster(d, x, y):
    """The gold frame: an island in a blue sea, no words."""
    R(d, x, y, x + 35, y + 41, GOLD); d.rectangle((x, y, x + 35, y + 41), outline=GOLDL); d.rectangle((x + 3, y + 3, x + 32, y + 38), outline=GOLDD)
    R(d, x + 4, y + 4, x + 31, y + 20, (120, 196, 236)); R(d, x + 4, y + 21, x + 31, y + 37, (36, 126, 186)); R(d, x + 4, y + 33, x + 31, y + 37, (236, 214, 160))
    d.polygon([(x + 12, y + 21), (x + 20, y + 13), (x + 30, y + 21)], fill=(72, 132, 78)); R(d, x + 8, y + 26, x + 14, y + 27, WHITE)

def room_c(words=True):
    im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im); wall(d)
    for x in (66, 150, 234, 318, 402): seam(d, x)
    for m in (108, 192, 276):
        window(d, m - 17, m + 16); rod(d, m - 29, m + 28); curtain(d, m - 28, m - 16); curtain(d, m + 15, m + 27)
    banner(d, 11, 28, words); poster(d, 342, 36)
    return im
def room_d(words=True):
    im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im); wall(d)
    for x in (74, 330, 402): seam(d, x)
    rod(d, 78, 326)
    for k in range(6):
        m = 99 + 41 * k; window(d, m - 14, m + 13, 0)
    for k in range(7): curtain(d, 79 + 41 * k - 4, 79 + 41 * k + 3)
    banner(d, 11, 28, words); poster(d, 346, 36)
    return im
ROOMS = {"6C": room_c, "6D": room_d}
if __name__ == "__main__":
    for k, f in ROOMS.items(): f().save(f"{sys.argv[1]}/rough-{k}.png")
    c = room_c(False); c.crop((0, 0, 256, 128)).save(f"{sys.argv[1]}/send-fwd.png"); c.crop((224, 0, 480, 128)).save(f"{sys.argv[1]}/send-aft.png")
