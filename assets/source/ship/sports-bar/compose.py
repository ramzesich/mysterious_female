"""The Sports Bar put together in its two states from one set of pieces: tries/open.png and tries/closed.png, 384 x 144 (202 to 210 m, the floor at row 128).
The wall lit (wall-2) or not (wall-off), repeated by its four panels; the bar from left-2 (closed: cl-1); the screens from right-1 and left-1 (closed: cr-1, by
rule); the cabinet, the bench, its table, chairs and pictures from right-2 (closed: cr-1); closed, the open bar's own stools and chairs upside down on the
counter and the table; the crate of mugs from tv-closed-1. Each cut by the layout's own shapes (rough.py).
    python assets/source/ship/sports-bar/rough.py, then python assets/source/ship/sports-bar/compose.py"""
from pathlib import Path
from PIL import Image, ImageChops

D = Path(__file__).resolve().parent / "tries"
o = lambda n: Image.open(D / f"{n}.png").convert("RGB")
game = Image.open(D / "game-before.png").convert("RGB").crop((96, 8, 480, 152))
bare, rough = o("rough-bare"), o("rough-open")
L, Z, F = 7, 373, 128
MOVE = -14          # the big screen and its cabinet, forward of where the layout had them: the crate's own place aft of them
shape = ImageChops.difference(bare, rough).convert("L").point(lambda v: 255 * (v > 0))


class Room:
    def __init__(self, wall):
        self.im = game.copy()
        w = o(wall)
        for x in range(0, 384):
            self.im.paste(w.crop(((x - L) % 192, 0, (x - L) % 192 + 1, F)), (x, 0))

    def put(self, src, x0, box, dx=0, by_shape=False):
        """`box` (the room's px) of `src` (its left edge at x0 in the room), whole or only where the layout has something, `dx` px along."""
        full = Image.new("RGB", (384, 144)); full.paste(o(src), (x0, 0))
        self.im.paste(full.crop(box), (box[0] + dx, box[1]), shape.crop(box) if by_shape else None)

    def small_screens_off(self):
        for x0 in (45, 146):
            self.put("left-1", 0, (x0, 44, x0 + 34, 66))
            for j in range(2, 20):
                for i in range(2, 32):
                    self.im.putpixel((x0 + i, 44 + j), (54, 58, 68) if 16 <= i + j < 22 else (34, 36, 44))

    def crate(self):
        src = o("tv-closed-1")
        for y in range(88, F):
            for x in range(60, 93):
                p = src.getpixel((x, y))
                if p[1] > p[0] + 8 and p[1] > p[2] + 4 and max(p) < 110:
                    continue
                self.im.putpixel((x + 203, y), p)

    def doors(self):
        """The two glass doors, the game's own: everything of its picture there that is not the old green wall."""
        for xs in (range(0, L), range(Z - 1, 384)):
            for x in xs:
                for y in range(F):
                    p = game.getpixel((x, y))
                    if not (p[1] > p[0] + 8 and max(p) < 80 or (y < 14 and max(p) < 60 and abs(p[0] - p[2]) < 14)):
                        self.im.putpixel((x, y), p)
        self.im.paste(game.crop((12, 25, 60, 38)), (12, 19))


def cut(src, x0, box, ok):
    full = Image.new("RGB", (384, 144)); full.paste(o(src), (x0, 0))
    im = full.crop(box).convert("RGBA")
    for y in range(im.height):
        for x in range(im.width):
            if not ok(im.getpixel((x, y))[:3], x + box[0], y + box[1]):
                im.putpixel((x, y), (0, 0, 0, 0))
    return im


def stool_px(p, x, y):
    """The aft stool: its navy seat by colour, its legs and rung by where they stand."""
    if y < 103:
        return 152 < x < 171 and p[2] >= p[0] and max(p) < 130
    return x in (156, 157, 168, 169) or (y in (114, 115) and 156 <= x <= 169)


def chair():
    """The one chair, from the aft one of right-2, its back on the right: its pale green and its wooden frame by colour, its legs under the bench, the
    broken bits in its back made green (they read as specks: the user, 2026-12-15). The forward one is its mirror."""
    x0, y0, x1 = 349, 79, 370
    im = cut("right-2", 184, (x0, y0, x1, F), lambda p, x, y: y < 112 and (p[1] > p[0] + 16 and p[1] > 70 or y < 84 and p[0] > p[2] + 30 and p[0] > 100))
    # (The back one piece, from its wooden top down to the seat: a hole takes the colour over it.)
    for x in range(x1 - 6 - x0, x1 - x0):
        for y in range(84 - y0, 108 - y0):
            if not im.getpixel((x, y))[3] and im.getpixel((x, y - 1))[3] and x < x1 - 1 - x0:
                im.putpixel((x, y), im.getpixel((x, y - 1)))
    # (Its legs by rule, two px each, lit on their left.)
    for x in (352, 366):
        for y in range(112, F):
            im.putpixel((x - x0, y - y0), (204, 136, 74, 255)); im.putpixel((x + 1 - x0, y - y0), (164, 100, 52, 255))
    return im


def table(im, x0, x1, keep):
    """The table's top by rule from x0 to x1, rows 98 to 103, over the chairs' backs left alone (`keep`): the painted yard lines read as white
    specks at the game's size (the user, 2026-12-15). Its steel leg goes on under it."""
    for y, c in zip(range(98, 104), ((112, 108, 108), (58, 54, 56), (44, 40, 42), (40, 36, 38), (24, 20, 21), (18, 15, 16))):
        for x in range(x0, x1):
            if not keep(im.getpixel((x, y))):
                im.putpixel((x, y), (138, 140, 144) if y > 101 and 331 <= x <= 334 else c)


BAR = ((40, 38, 184, 98), (38, 34, 186, 38), (34, 92, 190, 98), (38, 98, 186, F))
op = Room("wall-2")
for box in BAR:
    op.put("left-2", 0, box)
op.put("left-1", 0, (45, 44, 79, 66)); op.put("left-1", 0, (146, 44, 180, 66))
op.put("right-2", 184, (207, 65, 279, F), MOVE)
op.put("right-1", 184, (200, 16, 286, 64), MOVE)
op.put("right-2", 184, (292, 34, 372, 60), by_shape=True)
op.put("cr-1", 184, (297, 76, 370, 118)); op.put("right-2", 184, (322, 104, 344, F), by_shape=True)
table(op.im, 310, 356, lambda p: False)
op.put("right-2", 184, (324, 84, 341, 98), by_shape=True)
aft = chair()
fore = aft.transpose(Image.FLIP_LEFT_RIGHT)
op.im.paste(fore, (297, 79), fore); op.im.paste(aft, (349, 79), aft)
# (No crate once it is open: she has unpacked it.)
bare_open = op.im.copy()          # (without the doors and the sign, which the game draws: tools/build_sportsbar.py)
op.doors()
op.im.save(D / "open.png")

cl = Room("wall-off")
for box in BAR:
    cl.put("cl-1", 0, box)
cl.small_screens_off()
cl.put("cr-1", 184, (207, 65, 279, F), MOVE)
cl.put("right-1", 184, (200, 16, 286, 64), MOVE); cl.put("cr-1", 184, (202, 20, 284, 62), MOVE); cl.im.paste((40, 40, 42), (202 + MOVE, 18, 284 + MOVE, 20))
cl.put("cr-1", 184, (300, 34, 366, 60), by_shape=True)
cl.put("cr-1", 184, (297, 76, 370, 118)); cl.put("cr-1", 184, (322, 100, 344, F), by_shape=True)
table(cl.im, 310, 356, lambda p: False)


def down(im, x, seat_row, top):
    """`im` upside down, its seat (its top in row `seat_row` of the picture) lying on a surface whose top row is `top`."""
    f = im.transpose(Image.FLIP_TOP_BOTTOM)
    cl.im.paste(f, (x, top - 1 - (im.height - 1 - seat_row)), f)


stool = cut("left-2", 0, (150, 83, 176, F), stool_px)
for x in (42, 126, 154):       # (none where the waitress sets her mugs down, forward of the tap)
    down(stool, x, 11, 92)
down(fore, 308, 26, 98); down(aft, 338, 26, 98)
cl.crate()
bare_closed = cl.im.copy()
cl.doors()
cl.im.save(D / "closed.png")
