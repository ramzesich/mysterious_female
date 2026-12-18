"""Teppanyaki (deck 12, 182 to 194 m) drawn flat by rule at the game's size, for the user's choice, then for PixelLab to redraw in place. 576 x 128 px, the ceiling to the floor. After the ship's own (public gallery, reference/asian-12/, not in the repository).
    today (12BO, **the user's**): as the ship has it now: dark panels, two grills under hoods with a lit lattice band, red leather chairs, a framed panel with a blossom branch.
    before (12BP): as the ship had it before: red and cream bands, steel behind the grills, koi and rings etched in glass.
The grills' middles at x 163 and 403, their plates 31 px up (`haz_flare`, src/world/topdeck.js), the hoods over the flames (85 px up at most)."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "sushi"))
W, H = 576, 128; A, B = 163, 403
R = lambda d, a, y0, b, y1, c: d.rectangle((a, y0, b, y1), fill=c)
INK, SLATE, SLATEL, SLATED = (30, 32, 42), (74, 78, 94), (92, 97, 114), (56, 59, 73)
CREAM, CREAMD, BLUSH, BLUSHL, GLOW = (238, 222, 184), (214, 194, 152), (214, 160, 128), (246, 200, 160), (255, 236, 190)
RED, REDL, REDD, LAC, LACD = (178, 48, 52), (208, 84, 80), (126, 34, 44), (136, 36, 46), (104, 28, 40)
STEEL, STEELL, STEELD, STEELDD = (160, 168, 178), (206, 212, 218), (120, 128, 140), (84, 92, 104)
OAK, OAKL, OAKD, CEIL, CEILD, GLASS, GLASSL = (164, 112, 72), (196, 146, 98), (120, 78, 52), (236, 234, 226), (204, 202, 196), (132, 168, 172), (206, 226, 224)
def ceil(d, c=CEIL, e=CEILD): R(d, 0, 0, W, 8, c); R(d, 0, 8, W, 9, e)
def chair(d, x, s, seat=RED, legs=INK):
    """A red leather chair in strict profile, its back on the far side from the grill (`s`: 1 when the grill is to the right)."""
    b = x - s * 9; R(d, min(b, b + s * 2), 84, max(b, b + s * 2), 108, seat); R(d, b, 84, b, 108, REDL); R(d, x - 9, 106, x + 9, 109, seat); R(d, x - 9, 106, x + 9, 106, REDL); R(d, x - 9, 110, x + 9, 111, legs); [R(d, k, 112, k + 1, 127, legs) for k in (x - 8, x + 7)]
def place(d, x):
    """A place laid on the counter: a black plate with a red napkin, a red cup."""
    R(d, x - 5, 94, x + 3, 94, (44, 44, 54)); R(d, x - 3, 92, x + 1, 93, RED); R(d, x + 5, 91, x + 7, 94, REDL); R(d, x + 5, 91, x + 5, 94, RED)
def grill(d, c, top, base, basel, trim=None, laid=True):
    """The counter round the plate, 88 px wide: the steel plate (row 97) let into it, 44 wide."""
    R(d, c - 40, 100, c + 40, 127, base); [R(d, x, 101, x, 122, basel) for x in range(c - 40, c + 41, 20)]; R(d, c - 40, 123, c + 40, 127, INK)
    if trim: [R(d, c - 42, y, c + 42, y + 1, trim[k % 2]) for k, y in enumerate((101, 104, 107))]
    R(d, c - 44, 95, c + 44, 99, top); R(d, c - 44, 95, c + 44, 95, (98, 100, 112)); R(d, c - 22, 95, c + 22, 97, STEELL); R(d, c - 22, 97, c + 22, 97, STEEL); R(d, c - 23, 94, c - 23, 97, STEELD); R(d, c + 23, 94, c + 23, 97, STEELD)
    if laid: place(d, c - 34); place(d, c + 32)
def hood(d, c):
    """The hood of the room as it is: a blush band lit from behind a black lattice, the steel under it, its lamps."""
    R(d, c - 56, 10, c + 56, 33, BLUSHL); R(d, c - 56, 24, c + 56, 33, BLUSH); R(d, c - 56, 10, c + 56, 11, INK); R(d, c - 56, 33, c + 56, 35, INK)
    for k, x in enumerate(range(c - 54, c + 55, 9)):
        s = 2 if k % 2 else -2; d.line([(x, 11), (x, 17), (x + s, 19), (x + s, 25), (x, 27), (x, 33)], fill=INK); 
    d.polygon([(c - 40, 36), (c + 40, 36), (c + 32, 41), (c - 32, 41)], fill=STEELD); R(d, c - 40, 36, c + 40, 36, STEELL); [R(d, x, 36, x + 3, 37, GLOW) for x in range(c - 52, c + 50, 24)]
def branch(d, x, y):
    for a, b in (((0, 40), (14, 26)), ((14, 26), (34, 20)), ((34, 20), (54, 8)), ((24, 23), (30, 8)), ((14, 26), (10, 12)), ((42, 15), (56, 22))): d.line([(x + a[0], y + a[1]), (x + b[0], y + b[1])], fill=(150, 92, 62))
    for px, py in ((10, 12), (30, 8), (54, 8), (56, 22), (20, 23), (38, 16), (46, 10), (26, 16), (12, 19)): R(d, x + px - 1, y + py - 1, x + px + 1, y + py + 1, (226, 92, 84)); R(d, x + px, y + py, x + px, y + py, (255, 206, 180))
def today(people=True):
    im = Image.new("RGB", (W, H), SLATE); d = ImageDraw.Draw(im); ceil(d)
    for x in range(0, W, 48): R(d, x, 10, x, 127, SLATED); R(d, x + 1, 10, x + 1, 127, SLATEL)
    R(d, 0, 10, W, 12, SLATED); R(d, 0, 119, W, 119, SLATEL); R(d, 0, 120, W, 127, INK)
    R(d, 10, 16, 92, 34, INK); R(d, 10, 16, 92, 16, CREAM); R(d, 10, 34, 92, 34, CREAM)                         # the sign's board
    R(d, 14, 46, 88, 116, (58, 36, 40)); R(d, 14, 46, 88, 46, OAKL); [R(d, *b, OAK) for b in ((12, 46, 14, 116), (88, 46, 90, 116), (12, 115, 90, 117))]; branch(d, 22, 60)
    for c in (A, B):
        hood(d, c); grill(d, c, INK, BLUSH, (190, 138, 108), laid=people)
        if people: chair(d, c - 53, 1); chair(d, c + 53, -1)
    R(d, 246, 40, 320, 92, OAK); R(d, 246, 40, 320, 41, OAKL); R(d, 249, 43, 317, 89, (44, 40, 52)); branch(d, 254, 44)
    d.ellipse((288, 60, 308, 80), fill=(196, 62, 56)); d.ellipse((290, 62, 306, 78), outline=(226, 92, 84))
    R(d, 256, 102, 310, 104, OAKL); R(d, 258, 105, 308, 127, OAK); [R(d, x, 107, x, 125, OAKD) for x in (274, 291)]; [R(d, x, 96, x + 5, 101, RED) for x in (262, 270, 278)]; R(d, 290, 92, 304, 101, INK); R(d, 292, 94, 302, 99, GLOW)
    for x in (482, 494): R(d, x, 13, x + 6, 118, BLUSH); R(d, x, 13, x, 118, BLUSHL)
    return im
def before():
    im = Image.new("RGB", (W, H), CREAM); d = ImageDraw.Draw(im); ceil(d)
    for k, y in enumerate(range(10, 120, 22)): R(d, 0, y, W, y + 21, LAC if k % 2 else CREAM); R(d, 0, y, W, y, LACD if k % 2 else CREAMD)
    R(d, 0, 120, W, 127, (40, 36, 44)); R(d, 10, 15, 92, 33, INK); R(d, 10, 15, 92, 15, OAKL); R(d, 10, 33, 92, 33, OAKL)
    def koi(x0, x1, top=10):
        R(d, x0 - 3, top, x1 + 3, 127, INK); R(d, x0, top + 2, x1, 124, (112, 84, 84))
        for cx, cy, r in ((x0 + 14, top + 24 if top < 20 else top + 18, 12), (x1 - 12, 94, 14), (x0 + 12, 108, 8)): [d.ellipse((cx - q, cy - q, cx + q, cy + q), outline=GLASSL) for q in range(3, r + 1, 4)]
        m = (x0 + x1) // 2; d.polygon([(m - 4, 52), (m + 6, 46), (m + 12, 56), (m + 4, 74), (m - 2, 84), (m - 2, 70)], fill=GLASSL); d.polygon([(m - 2, 82), (m - 10, 94), (m + 4, 92)], fill=GLASSL)
    koi(16, 86, 42)
    for c in (A, B):
        R(d, c - 50, 10, c + 50, 92, STEEL); [R(d, x, 36, x, 92, STEELD) for x in range(c - 50, c + 51, 25)]; R(d, c - 56, 10, c + 56, 30, STEELD); R(d, c - 56, 10, c + 56, 12, STEELL); d.polygon([(c - 56, 30), (c + 56, 30), (c + 46, 38), (c - 46, 38)], fill=STEELDD); [R(d, x, 31, x + 4, 32, GLOW) for x in range(c - 44, c + 44, 20)]
        grill(d, c, (86, 72, 72), (96, 100, 112), (76, 80, 92), ((150, 160, 172), (120, 128, 142))); chair(d, c - 53, 1); chair(d, c + 53, -1)
    R(d, 250, 40, 316, 76, OAKL); R(d, 253, 43, 313, 73, CREAM); [R(d, x, 49, x + 17, 67, OAKD) for x in (260, 289)]; [d.ellipse((x + 4, 53, x + 13, 62), fill=(206, 150, 84)) for x in (260, 289)]; R(d, 258, 102, 308, 104, OAKL); R(d, 260, 105, 306, 127, OAK); [R(d, x, 96, x + 5, 101, RED) for x in (266, 274, 290, 298)]
    koi(478, 504); return im
if __name__ == "__main__":
    O = Path(__file__).resolve().parent; r = today(False); r.crop((0, 0, 240, 128)).save(O / "send-grill.png")          # the sign's end and the forward grill (the aft one is the same, 240 px on)
    o = Image.new("RGB", (220, 128)); o.paste(r.crop((232, 0, 346, 128)), (0, 0)); o.paste(r.crop((470, 0, 576, 128)), (114, 0)); o.save(O / "send-middle.png")   # between the grills, and the aft end, side by side
