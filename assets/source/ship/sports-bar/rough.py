"""The Sports Bar laid out flat, to scale, in the game's own picture of the place (202 to 210 m, 384 x 144, its floor at row 128), after the
user's two photos of the real one (reference/photos, never committed): cherry wood, the long bar with its brass rail, bottles and small screens, the
big screen over the cabinet of sports gear, the buttoned black bench with a football-field table and pale green chairs. tries/rough-open.png.
    python assets/source/ship/sports-bar/rough.py"""
from pathlib import Path
from PIL import Image, ImageDraw

D = Path(__file__).resolve().parent / "tries"
ROOT = Path(__file__).resolve().parents[4]
room = Image.open(D / "game-before.png").convert("RGB").crop((96, 8, 480, 152))
keep = room.copy()
d = ImageDraw.Draw(room)
F = 128
R = lambda x, y, w, h, c: d.rectangle((x, y, x + w - 1, y + h - 1), fill=c)
WOOD, WOOD_D, WOOD_L, LINE = (122, 62, 42), (92, 45, 32), (150, 80, 52), (66, 32, 25)
BRASS, BLACK, GREY = (214, 166, 78), (26, 25, 30), (70, 72, 80)
L, Z = 7, 372
# The wall: panels of cherry wood, a chair rail, a plinth, the ceiling's shade as the game has it.
R(L, 0, Z - L, F, WOOD)
for x in range(L, Z, 48):
    R(x, 0, 2, F, WOOD_D)
    d.rectangle((x + 6, 18, x + 43, 78), outline=WOOD_D)
R(L, 84, Z - L, 3, WOOD_L); R(L, 87, Z - L, 1, LINE); R(L, F - 6, Z - L, 6, WOOD_D)
for y in range(16):
    for x in range(L, Z):
        p = room.getpixel((x, y)); k = 0.35 + 0.65 * y / 16
        room.putpixel((x, y), tuple(int(v * k) for v in p))

bare = room.copy()

def tv(x, y, w, h, on=True):
    R(x, y, w, h, BLACK); R(x + 2, y + 2, w - 4, h - 4, (58, 148, 84) if on else (32, 36, 46))
    if on:
        R(x + 2, y + 2, w - 4, max(3, h // 5), (88, 150, 190)); R(x + w // 2, y + 2 + h // 5, 1, h - 4 - h // 5, (210, 236, 214))


# The bar, 40 to 184: the back wall's shelf of bottles between small screens, the counter in front with its brass rail and foot rail.
R(40, 36, 144, 62, WOOD_D); R(38, 34, 148, 4, WOOD_L)
tv(45, 44, 34, 22); tv(146, 44, 34, 22)
R(84, 42, 56, 50, LINE)
for y in (54, 68, 82):
    R(84, y, 56, 2, WOOD_L)
    for i, x in enumerate(range(87, 138, 5)):
        c = ((70, 130, 76), (196, 140, 60), (150, 60, 44), (200, 208, 206), (64, 96, 130))[(i + y) % 5]
        R(x, y - 9, 3, 9, c); R(x + 1, y - 11, 1, 2, c)
R(36, 92, 152, 4, WOOD_L); R(34, 95, 156, 3, BRASS)
R(38, 98, 148, F - 98, WOOD)
for x in range(42, 184, 24):
    d.rectangle((x, 102, x + 19, 120), outline=LINE)
R(38, 122, 148, 2, BRASS)
for x in (58, 68, 154):        # mugs of beer, a beer tap
    R(x, 84, 6, 8, (226, 160, 54)); R(x, 82, 6, 3, (246, 242, 226)); R(x + 6, 86, 2, 4, (200, 210, 214))
R(110, 78, 4, 14, BRASS); R(104, 78, 16, 4, BRASS)
for x in (62, 112, 162):       # the stools: dark navy buckets on wooden legs
    R(x - 9, 94, 18, 5, (38, 52, 72)); R(x - 9, 84, 3, 12, (38, 52, 72))
    for k in (-7, 6):
        R(x + k, 99, 2, F - 99, (92, 60, 40))
    R(x - 7, 114, 14, 2, (92, 60, 40))
# The big screen over the cabinet of sports gear, 204 to 282.
R(208, 66, 70, F - 66, WOOD_L); d.rectangle((208, 66, 277, F - 1), outline=LINE)
R(214, 72, 58, 26, (196, 160, 106)); R(214, 85, 58, 2, WOOD_D)
R(219, 78, 10, 7, (116, 62, 34)); R(236, 79, 6, 6, (240, 238, 230)); R(250, 76, 14, 9, (44, 66, 120))
R(220, 92, 18, 6, (170, 120, 66)); R(248, 91, 12, 7, (122, 70, 40))
d.rectangle((214, 102, 241, 122), outline=LINE); d.rectangle((244, 102, 271, 122), outline=LINE)
tv(200, 16, 86, 48)
# The bench with its table and two chairs, 294 to 368; three framed pictures over it.
R(296, 76, 74, 34, BLACK)
for y in range(80, 108, 7):
    for x in range(300 + (y // 7 % 2) * 5, 368, 10):
        R(x, y, 2, 2, GREY)
R(296, 108, 74, 10, (36, 35, 42)); R(298, 118, 70, 10, WOOD_D)
R(312, 98, 42, 4, (48, 42, 44)); R(320, 98, 2, 4, (220, 220, 220)); R(333, 98, 2, 4, (220, 220, 220)); R(346, 98, 2, 4, (220, 220, 220))
R(331, 102, 4, F - 104, (176, 182, 190)); R(323, F - 3, 20, 3, (150, 156, 164))
R(326, 89, 4, 9, (196, 40, 38)); R(331, 90, 4, 8, (238, 184, 44)); R(336, 92, 3, 6, (226, 228, 230))
for x, s in ((304, 1), (360, -1)):      # pale green seats, wooden frames, the back's opening
    back = x - 8 * s
    R(min(x - 8, x - 8), 106, 17, 5, (156, 196, 172))
    R(back if s == 1 else back - 2, 82, 3, 26, (156, 196, 172)); R(back if s == 1 else back - 2, 80, 4, 3, (190, 124, 66))
    for k in (-7, 6):
        R(x + k, 111, 2, F - 111, (190, 124, 66))
for x, w in ((302, 16), (323, 20), (348, 16)):
    R(x, 36, w, 22, (30, 26, 28)); R(x + 2, 38, w - 4, 18, (206, 200, 184)); R(x + 5, 42, w - 10, 10, (122, 130, 140))
# The room's sign as it is.
room.paste(keep.crop((12, 25, 60, 38)), (12, 19))
# (What is left of the green by the two doors.)
for y in range(F):
    for x in (*range(0, 12), *range(368, 384)):
        p = room.getpixel((x, y))
        if p[1] > p[0] + 8 and p[1] >= p[2] and max(p) < 80:
            room.putpixel((x, y), room.getpixel((34, y) if y > 38 or y < 18 else (34, 17)))
bare.save(D / "rough-bare.png")
room.save(D / "rough-open.png")
room.resize((1536, 576), 0).save(ROOT / "docs/part-11-round-3/deck11/sb-rough.png")
