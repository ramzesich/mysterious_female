"""Cagney's (deck 12, 164 to 174 m) drawn flat by rule at the game's size, for the user's choice, then for PixelLab to redraw in place. 480 x 128 px, the ceiling to the floor. After the ships' real ones (public galleries,
reference/cagneys-12/, not in the repository): the open kitchen behind its dark counter, its row of heat lamps, the burgundy booths, the round amber lamps.
    a (12AV): one restaurant; the roof ladder in a steel service shaft of the kitchen's, the engineer at it.
    b (12AW): a wall across at 167.6 m: a crew passage with the ladder and the engineer, then a shorter restaurant. Not taken.
**The user's: a (12AV), "but don't use our book/letter font for the sign".** `room()`: a as sent: the grill aft of the chef, plain tiles behind the cake, the sign's board empty (sign.py), no ladder (the game's own stands there).
python roughs.py: send-walls.png (the dining room's two ends side by side, 0 to 121 and 354 to 479) and send-kitchen.png (112 to 367)."""
from PIL import Image, ImageDraw
W, H = 480, 128
MAH, MAHL, MAHD, MAHDD = (112, 52, 38), (142, 72, 50), (84, 38, 32), (56, 26, 26)
CREAM, CREAML, CREAMD = (228, 212, 182), (240, 228, 202), (204, 186, 154)
TILE, TILED, STEEL, STEELL, STEELD, STEELDD = (236, 238, 236), (206, 212, 214), (168, 176, 184), (204, 210, 216), (124, 132, 142), (84, 90, 100)
STONE, STONEL = (36, 36, 44), (84, 88, 100)
BRASS, BRASSL, BRASSD = (206, 156, 72), (246, 212, 130), (142, 98, 44)
GLOW, AMB, AMBD, IRON = (255, 236, 176), (244, 190, 96), (212, 146, 62), (48, 42, 44)
FIRE, FIREL, GLASS, CURT, CURTD = (240, 116, 42), (255, 206, 92), (143, 204, 242), (58, 44, 60), (40, 30, 44)
CEIL, CEILD, YEL, RED = (238, 232, 220), (206, 198, 184), (240, 190, 50), (176, 44, 48)
R = lambda d, a, y0, b, y1, c: d.rectangle((a, y0, b, y1), fill=c)
LETTERS = {"C": ["0111", "1000", "1000", "1000", "0111"], "A": ["0110", "1001", "1111", "1001", "1001"], "G": ["0111", "1000", "1011", "1001", "0111"], "N": ["1001", "1101", "1011", "1001", "1001"],
           "E": ["111", "100", "110", "100", "111"], "Y": ["101", "101", "010", "010", "010"], "'": ["1", "1", "0", "0", "0"], "S": ["011", "100", "010", "001", "110"]}
def word(d, x, y, t, c, s=2):
    for ch in t:
        g = LETTERS[ch]
        for j, r in enumerate(g):
            for i, v in enumerate(r):
                if v == "1": R(d, x + i * s, y + j * s, x + i * s + s - 1, y + j * s + s - 1, c)
        x += (len(g[0]) + 1) * s
def wall(d, a, b):
    """The dining room's: cream over mahogany panelling."""
    R(d, a, 0, b, 127, CREAM); R(d, a, 0, b, 8, CEIL); R(d, a, 8, b, 9, CEILD)
    R(d, a, 10, b, 12, MAHD); R(d, a, 78, b, 80, MAHL); R(d, a, 81, b, 127, MAH); R(d, a, 81, b, 81, MAHDD); R(d, a, 122, b, 127, MAHD)
    for x in range(a + 4, b - 18, 26): d.rectangle((x, 87, x + 20, 117), outline=MAHDD); d.line((x + 1, 118, x + 21, 118), fill=MAHL)
def pillar(d, x): R(d, x, 8, x + 9, 127, MAH); R(d, x, 8, x + 1, 127, MAHL); R(d, x + 8, 8, x + 9, 127, MAHDD); R(d, x - 2, 120, x + 11, 127, MAHD); R(d, x - 2, 8, x + 11, 12, MAHD)
def drum(d, x, y=24):
    """The round iron and amber lamp, edge on."""
    R(d, x, 9, x, y - 5, IRON); d.line((x - 14, y, x, y - 8), fill=IRON); d.line((x + 14, y, x, y - 8), fill=IRON); R(d, x - 17, y, x + 17, y + 8, AMB); R(d, x - 17, y, x + 17, y, IRON); R(d, x - 17, y + 8, x + 17, y + 8, IRON); R(d, x - 12, y + 2, x + 12, y + 6, GLOW)
    for k in range(-17, 18, 8): R(d, x + k, y, x + k, y + 8, IRON)
def kitchen(d, a, b):
    """The open kitchen: its tiles, hood, grill and shelves, the heat lamps in a row; the dark counter with its black stone top before it (row 86)."""
    R(d, a, 0, b, 8, CEIL); R(d, a, 8, b, 9, CEILD); R(d, a, 10, b, 127, TILE)
    for y in range(14, 86, 6): d.line((a, y, b, y), fill=TILED)
    for j, y in enumerate(range(14, 86, 6)):
        for x in range(a + (j % 2) * 6, b, 12): d.line((x, y, x, y + 5), fill=TILED)
    g = a + 14; R(d, g, 10, g + 46, 22, STEELD); d.polygon([(g, 22), (g + 46, 22), (g + 54, 34), (g - 8, 34)], fill=STEEL); R(d, g - 8, 33, g + 54, 35, STEELL); R(d, g - 4, 60, g + 50, 86, STEELD); R(d, g - 4, 60, g + 50, 61, STEELL)
    for x in range(g, g + 48, 3): R(d, x, 57, x, 59, IRON)
    for x in range(g + 2, g + 44, 7): d.polygon([(x, 57), (x + 2, 49), (x + 4, 57)], fill=FIRE); R(d, x + 2, 53, x + 2, 56, FIREL)
    s = g + 66
    for y in (40, 56): R(d, s, y, b - 8, y + 1, STEELD)
    for k, x in enumerate(range(s + 3, b - 14, 10)): R(d, x, 34 - k % 2 * 2, x + 6, 39, (STEELL, (226, 226, 222), STEEL)[k % 3]); R(d, x, 51, x + 7, 55, ((250, 248, 240), STEELL)[k % 2]); R(d, x, 53, x + 7, 53, CEILD)
    for x in range(a + 12, b - 6, 22): R(d, x + 4, 9, x + 4, 24, BRASSD); d.polygon([(x + 2, 24), (x + 6, 24), (x + 10, 32), (x - 2, 32)], fill=BRASS); R(d, x - 2, 32, x + 10, 33, BRASSL); R(d, x + 1, 34, x + 7, 34, GLOW)
def counter(d, a, b):
    R(d, a, 86, b, 127, MAH); R(d, a, 84, b, 87, STONE); R(d, a, 84, b, 84, STONEL); R(d, a, 88, b, 89, MAHDD); R(d, a, 122, b, 127, MAHDD)
    for x in range(a + 4, b - 22, 30): R(d, x, 93, x + 23, 117, MAHDD); R(d, x + 1, 94, x + 22, 116, MAHD); [R(d, x + 3, y, x + 20, y, MAHDD) for y in range(97, 115, 3)]
def shaft(d, a, b, lad):
    """The service shaft the roof ladder comes down: painted steel, a hatch's frame at the top, hazard stripes at the foot."""
    R(d, a, 0, b, 8, CEIL); R(d, a, 9, b, 127, STEEL); R(d, a, 9, a + 1, 127, STEELDD); R(d, b - 1, 9, b, 127, STEELDD); R(d, a + 2, 9, a + 2, 127, STEELL)
    for y in (48, 88): R(d, a, y, b, y, STEELD)
    R(d, a, 9, b, 14, STEELDD); R(d, lad - 13, 9, lad + 13, 12, (20, 22, 30)); R(d, a + 2, 120, b - 2, 127, YEL); [d.polygon([(x, 127), (x + 4, 120), (x + 8, 120), (x + 4, 127)], fill=IRON) for x in range(a + 2, b - 8, 9)]
def ladder(d, x):
    R(d, x - 8, 9, x - 7, 127, STEELL); R(d, x + 7, 9, x + 8, 127, STEELL)
    for y in range(13, 127, 7): R(d, x - 6, y, x + 6, y + 1, (226, 230, 234))
def window(d, a, b):
    R(d, a, 24, b, 74, MAHD); R(d, a + 3, 27, b - 3, 71, GLASS); m = (a + b) // 2; R(d, m - 1, 27, m, 71, MAHD); R(d, a - 8, 20, b + 8, 22, IRON)
    for x0, x1 in ((a - 7, a + 7), (b - 7, b + 7)): R(d, x0, 22, x1, 79, CURT); [R(d, x, 22, x, 79, CURTD) for x in range(x0 + 2, x1, 4)]
def board(d):
    """The sign's board, empty: dark wood, hung from the ceiling on two rods."""
    for x in (28, 90): R(d, x, 9, x + 1, 20, IRON)
    R(d, 14, 20, 104, 46, MAHDD); R(d, 15, 21, 103, 45, (52, 34, 32)); R(d, 15, 21, 103, 21, (84, 58, 50))
def cook(d, a, b):
    R(d, a, 0, b, 8, CEIL); R(d, a, 8, b, 9, CEILD); R(d, a, 10, b, 127, TILE)
    for y in range(14, 86, 6): d.line((a, y, b, y), fill=TILED)
    for j, y in enumerate(range(14, 86, 6)):
        for x in range(a + (j % 2) * 6, b, 12): d.line((x, y, x, y + 5), fill=TILED)
    g = b - 58; R(d, g + 4, 10, g + 46, 20, STEELD); d.polygon([(g + 4, 20), (g + 46, 20), (g + 54, 36), (g - 4, 36)], fill=STEEL); R(d, g - 4, 35, g + 54, 37, STEELL)
    R(d, g, 62, g + 50, 86, STEELD); R(d, g, 62, g + 50, 63, STEELL)
    for x in range(g + 3, g + 48, 3): R(d, x, 59, x, 61, IRON)
    for x in range(g + 5, g + 46, 7): d.polygon([(x, 59), (x + 2, 51), (x + 4, 59)], fill=FIRE); R(d, x + 2, 55, x + 2, 58, FIREL)
    R(d, a + 12, 46, g - 12, 47, STEELD)
    for k, x in enumerate(range(a + 15, g - 20, 11)): R(d, x, (39, 42, 40)[k % 3], x + 7, 45, (STEELL, (248, 246, 240), STEEL)[k % 3])
    for x in range(a + 12, b - 6, 24): R(d, x + 4, 9, x + 4, 24, BRASSD); d.polygon([(x + 2, 24), (x + 6, 24), (x + 10, 32), (x - 2, 32)], fill=BRASS); R(d, x - 2, 32, x + 10, 33, BRASSL); R(d, x + 1, 34, x + 7, 34, GLOW)
def a(): return room()
def room():
    im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im); wall(d, 0, 125); board(d); cook(d, 170, 356); shaft(d, 122, 169, 146); wall(d, 357, 479); pillar(d, 112); pillar(d, 354); window(d, 392, 446); drum(d, 420); counter(d, 170, 353); return im
if __name__ == "__main__":
    from pathlib import Path
    O = Path(__file__).resolve().parent; r = room(); o = Image.new("RGB", (248, 128)); o.paste(r.crop((0, 0, 122, 128)), (0, 0)); o.paste(r.crop((354, 0, 480, 128)), (122, 0)); o.save(O / "send-walls.png"); r.crop((112, 0, 368, 128)).save(O / "send-kitchen.png"); r.resize((1440, 384), 0).save(O / "rough.png")
