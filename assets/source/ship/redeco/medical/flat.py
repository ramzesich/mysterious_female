"""The Medical Center's room (deck 3; docs/plan-the-rest.md §7j), drawn flat by tools/draw_rooms.py's own helpers, for
PixelLab to redraw in place as the other rooms were (2026-12-07). 384 x 144, its door at 227; the bell, the eye chart, the
scale's needle and the strip are not in it (pieces of their own).
    python flat.py   ->  per look: medical-flat-<look>.png (washed as Room.save does), flat-<look>-p1.png (x 0..208),
                         flat-<look>-p2.png (x 176..384), flat-<look>-zoom.png (3x, her and the pieces laid in roughly)
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
sys.path.insert(0, str(ROOT / "tools"))
import draw_rooms as DR  # noqa: E402

W, F = 384, DR.FLOOR


# The looks: A the corridor's own; B an old sick bay (riveted cream steel over mint tiles, warm wood); C a modern clinic.
LOOKS = {
    "A": dict(),
    "B": dict(wall="#e6dabf", seam="#cbbb98", dado="#a9cdb4", rail="#6f9c84", ceiling="#d9ccb0", floor="#8a8f8c",
              wood="#a8693c", wood_light="#c98a52", wood_dark="#6b3f26", tiles="#92b99f", rivets="#b8a884", tube="#ffe9a0",
              counter="#9fb0a8", counter_light="#c4d0c8", curtain=("#dbe6c8", "#8fa886", "#bccba8", "#eef3df")),
    # D, the user's: "Modern cruise ship medical bay. Not a clinic": white marine panels with steel joints, teak to the
    # handrail, navy at the floor, LED strips, a porthole and a screen over the couch.
    "D": dict(wall="#ebe9e4", seam="#b9c0c6", dado="#bd8a5c", rail="#d5dce2", ceiling="#f6f6f4", floor="#4a5f80", ship=True,
              wood="#f0efec", wood_light="#b57d4e", wood_dark="#7f8d9c", counter="#b57d4e", counter_light="#f4f4f1",
              couch="#3a5f9a", curtain=("#3f6aa6", "#27477a", "#335a92", "#6f97cb")),
    "C": dict(wall="#e2e7ec", seam="#cdd5dc", dado="#bfcdd8", rail="#3fa3a8", ceiling="#f2f5f7", floor="#a3aeb8",
              wood="#d8c09a", wood_light="#e6d4b4", wood_dark="#a08660", tube="#eaf6ff", counter="#a9b8c4",
              counter_light="#d4dee6", curtain=("#9fd3e6", "#5f9fbe", "#80bcd6", "#c8e8f4")),
}


class At:
    """A group of pieces drawn as they stood in the first layout, moved along to their place in this one: `x -> f(x)`."""
    def __init__(self, d):
        self.d, self.f = d, lambda x: x

    def rectangle(self, box, **k):
        self.d.rectangle(self.ends(box), **k)

    def ends(self, b):
        a, c = sorted((self.f(b[0]), self.f(b[2])))
        return [a, b[1], c, b[3]]

    def pts(self, ps):
        return [(self.f(x), y) for x, y in ps]

    def __getattr__(self, name):
        fn = getattr(self.d, name)
        if name in ("ellipse", "arc", "pieslice"):
            return lambda b, *a, **k: fn(self.ends(b), *a, **k)
        if name == "point":
            return lambda p, **k: fn((self.f(p[0]), p[1]), **k)
        return lambda ps, **k: fn(self.pts(ps), **k)


# Where each group stands (the user, 2026-12-07: the room moved 3.5 m forward so that it ends where her crew cabin begins,
# its door at 227): the counter and cabinet and the oxygen at the forward end, the couch, the scale turned round (its dial
# on its forward side, she comes from the door), the door, the desk, the eye chart, the coat.
DOOR = 227
PLACE = {"counter": lambda x: x - 300, "oxygen": lambda x: x - 371, "couch": lambda x: x - 150, "scale": lambda x: 384 - x,
         "desk": lambda x: x + 167, "chart": lambda x: x + 168, "coat": lambda x: x + 341}


def draw(look="A"):
    L = LOOKS[look]
    WALL, SEAM, DADO, RAIL = (L.get(k, v) for k, v in (("wall", "#e4e9e2"), ("seam", "#d2dad2"), ("dado", "#c5d0b4"), ("rail", "#9aa888")))
    R = DR.Room(W, WALL, SEAM, ceiling=L.get("ceiling", DR.WHITE), skirting=DR.GREY, floor=L.get("floor", "#9babb2"), fleck=DR.SLATE, pitch=48)
    R.keep = (WALL, SEAM, DADO, RAIL)
    d = At(R.d)

    def r(x0, y0, x1, y1, c):
        d.rectangle([x0, y0, x1, y1], fill=c)

    def box(x0, y0, x1, y1, fill, edge=DR.INK):
        d.rectangle([x0, y0, x1, y1], fill=fill, outline=edge)

    def at(group):
        d.f = PLACE[group] if group else (lambda x: x)
    ST, SH, LT = L.get("counter", "#b4bfc8"), "#8b97a3", L.get("counter_light", "#dde4e8")    # steel, its shade, its light
    WOOD, WOOD_LIGHT, WOOD_DARK = (L.get(k, getattr(DR, k.upper())) for k in ("wood", "wood_light", "wood_dark"))
    if "rivets" in L:
        for x in range(0, W, 48):
            for y in range(14, F - 42, 8):
                for dx in (-3, 3):
                    d.point((x + dx, y), fill=L["rivets"])
    # The green dado, as the corridor's, its rail; two tube lights.
    r(0, F - 40, W - 1, F - 5, DADO)
    if "tiles" in L:
        for x in range(0, W, 8):
            r(x, F - 40, x, F - 5, L["tiles"])
        for y in range(F - 34, F - 4, 8):
            r(0, y, W - 1, y, L["tiles"])
    r(0, F - 41, W - 1, F - 40, RAIL)
    if "ship" in L:
        for x in range(0, W, 48):                            # the teak's boards, the panels' steel joints
            r(x + 24, F - 40, x + 24, F - 8, "#a47448")
            r(x, F - 40, x, F - 8, "#a47448")
        r(0, F - 30, W - 1, F - 30, "#cf9d6e")
        r(0, F - 7, W - 1, F - 1, "#27406a")                 # navy at the floor
        r(0, F - 44, W - 1, F - 43, "#f4f7f9")               # the handrail, its brackets
        r(0, F - 42, W - 1, F - 41, "#98a5b1")
        for x in range(10, W, 46):
            r(x, F - 41, x + 1, F - 38, "#7a8794")
        r(0, 6, W - 1, 7, "#cfd6dc")                         # the ceiling's cove, its strip of light
        for x in range(8, W, 64):
            r(x, 8, x + 47, 9, "#fffbe0")
        at("couch")
        d.ellipse([260, F - 86, 284, F - 62], fill="#98a5b1", outline="#5d6b79")      # the porthole
        d.ellipse([263, F - 83, 281, F - 65], fill="#9fd0ee", outline="#5d6b79")
        d.pieslice([264, F - 82, 280, F - 66], 0, 180, fill="#4d86b8")
        for x, y in ((261, F - 74), (283, F - 74), (272, F - 85), (272, F - 63)):
            d.point((x, y), fill="#f4f7f9")
        box(290, F - 80, 306, F - 66, "#1f2c3d", "#5d6b79")  # the screen: a heart's line
        d.line([(292, F - 72), (295, F - 72), (297, F - 76), (299, F - 69), (301, F - 72), (304, F - 72)], fill="#5fe08a")
        r(297, F - 65, 299, F - 61, "#7a8794")
        at(None)
    else:
        for x in (96, 190, 318):
            R.tube(x, 36)
    R.door(DOOR, frame="door-crew")
    at("coat")
    # By the aft wall: the nurse's white coat on a hook, a stethoscope beside it.
    r(12, F - 76, 34, F - 74, SH)
    box(13, F - 72, 25, F - 42, DR.WHITE, DR.GREY)
    r(19, F - 72, 19, F - 43, DR.PALE)
    r(13, F - 72, 15, F - 56, DR.PALE)
    r(23, F - 72, 25, F - 56, DR.PALE)
    r(21, F - 53, 24, F - 52, DR.GREY)                       # its pocket
    d.arc([28, F - 74, 34, F - 58], 180, 360, fill=DR.NAVY)
    r(28, F - 66, 28, F - 60, DR.NAVY)
    r(34, F - 66, 34, F - 54, DR.NAVY)
    r(33, F - 54, 35, F - 52, DR.GREY)
    at("desk")
    # The desk: drawers on its left, a kneehole on its right, a steel stool under it. (The bell, at 114, is the game's.)
    box(91, F - 33, 139, F - 30, WOOD_LIGHT, WOOD_DARK)
    box(93, F - 30, 111, F - 2, WOOD, WOOD_DARK)
    for y in (F - 28, F - 19, F - 10):
        box(95, y, 109, y + 6, WOOD, WOOD_DARK)
        r(100, y + 3, 104, y + 3, DR.YELLOW)
    r(112, F - 29, 134, F - 16, WOOD_DARK)                # the kneehole's dark, the modesty panel
    box(134, F - 30, 137, F - 1, WOOD, WOOD_DARK)
    box(115, F - 20, 131, F - 17, DR.TEAL, DR.INK)           # the stool
    r(122, F - 16, 124, F - 4, SH)
    r(116, F - 3, 130, F - 2, SH)
    r(116, F - 1, 117, F - 1, DR.INK)
    r(129, F - 1, 130, F - 1, DR.INK)
    box(97, F - 37, 105, F - 34, DR.BLUE, DR.NAVY)           # a folder and a record book
    box(98, F - 39, 106, F - 38, DR.CREAM, DR.GREY)
    box(129, F - 40, 133, F - 34, DR.CREAM, DR.SLATE)        # a pen cup
    r(130, F - 43, 130, F - 41, DR.RED)
    r(132, F - 44, 132, F - 41, DR.NAVY)
    at("scale")
    # The scale: a platform, a column at its forward end, a round dial (its needle the game's); a height rod on the wall.
    box(183, F - 4, 213, F - 1, "#b4bfc8", DR.SLATE)
    r(185, F - 5, 204, F - 5, DR.SLATE)                      # its rubber tread
    box(207, F - 46, 211, F - 5, "#b4bfc8", DR.SLATE)
    d.ellipse([200, F - 63, 218, F - 45], fill=DR.WHITE, outline=DR.SLATE)
    d.ellipse([201, F - 62, 217, F - 46], outline="#b4bfc8")
    for x, y in ((209, F - 60), (204, F - 57), (214, F - 57), (203, F - 53), (215, F - 53)):
        d.point((x, y), fill=DR.INK)
    box(221, F - 77, 224, F - 7, DR.WHITE, DR.GREY)
    for k, up in enumerate(range(10, 76, 4)):
        r(222, F - up, 222 if k % 2 else 223, F - up, DR.INK)
    at("couch")
    # The examination couch: its pad and raised head, steel legs, the paper over it; a curtain on a ceiling rail.
    for x in (236, 298):
        r(x, F - 22, x + 1, F - 2, SH)
        r(x - 1, F - 1, x + 2, F - 1, DR.INK)
    r(236, F - 10, 299, F - 9, SH)
    box(232, F - 30, 302, F - 22, L.get("couch", "#5a8fb0"), DR.NAVY)
    r(233, F - 29, 301, F - 28, DR.WHITE)                    # the paper
    d.polygon([(282, F - 30), (302, F - 43), (304, F - 41), (304, F - 30)], fill=L.get("couch", "#5a8fb0"), outline=DR.NAVY)
    d.polygon([(287, F - 35), (299, F - 43), (301, F - 40), (290, F - 33)], fill=DR.WHITE, outline=DR.GREY)     # its pillow
    r(230, F - 93, 306, F - 92, SH)                          # the rail, hung from the ceiling
    for x in (234, 302):
        r(x, 8, x, F - 94, DR.GREY)
    CU = L.get("curtain", ("#b9dcd6", "#7fb0a8", "#93c4bc", "#d6ece8"))
    box(230, F - 91, 256, F - 7, CU[0], CU[1])       # the curtain, drawn half way
    for x in range(234, 256, 5):
        r(x, F - 89, x, F - 9, CU[2])
        r(x + 1, F - 89, x + 1, F - 9, CU[3])
    # On the wall over the couch: the blood pressure gauge, its cuff's hose.
    if "ship" not in L:
        box(272, F - 74, 284, F - 60, DR.WHITE, DR.SLATE)
        d.ellipse([274, F - 72, 282, F - 64], fill=DR.PALE, outline=DR.SLATE)
        r(278, F - 70, 278, F - 68, DR.RED)
        d.line([(275, F - 59), (273, F - 54), (277, F - 50), (274, F - 47)], fill=DR.DARK)
    at("counter")
    # The dispensary: a steel counter with two doors, jars at its aft end; the glass cabinet over it, a red cross on it.
    box(316, F - 34, 367, F - 2, ST, DR.SLATE)
    r(318, F - 1, 365, F - 1, DR.INK)
    box(314, F - 37, 369, F - 34, LT, DR.SLATE)
    for x0, x1 in ((318, 340), (343, 365)):
        box(x0, F - 31, x1, F - 5, "#c48f60" if "ship" in L else LT, SH)
    r(338, F - 20, 338, F - 15, DR.SLATE)
    r(345, F - 20, 345, F - 15, DR.SLATE)
    box(334, F - 39, 348, F - 38, DR.WHITE, DR.SLATE)        # the tray (the strip on it is the game's)
    box(353, F - 45, 358, F - 38, DR.WHITE, DR.SLATE)        # a jar of cotton, a jar of sticks
    r(354, F - 46, 357, F - 46, DR.GREY)
    box(360, F - 44, 364, F - 38, DR.BLUE_LIGHT, DR.SLATE)
    r(361, F - 47, 361, F - 45, DR.WOOD)
    r(363, F - 48, 363, F - 45, DR.WOOD)
    box(318, F - 92, 366, F - 50, DR.WHITE, DR.SLATE)
    for x0, x1 in ((320, 341), (343, 364)):
        box(x0, F - 84, x1, F - 52, "#cfe6ec", DR.GREY)
        for y in (F - 69, F - 55):
            r(x0 + 1, y, x1 - 1, y, DR.SLATE)
            for k, x in enumerate(range(x0 + 2, x1 - 3, 5)):
                c = (DR.ORANGE, DR.WHITE, DR.BLUE, DR.WHITE, DR.TEAL)[(k + (y % 3) + x0) % 5]
                h = (9, 7, 10, 6)[(k + x0) % 4]
                r(x, y - h, x + 2, y - 1, c)
                r(x, y - h - 1, x + 2, y - h - 1, DR.DARK if c != DR.WHITE else DR.RED)
    r(341, F - 70, 343, F - 64, DR.SLATE)
    r(341, F - 91, 343, F - 85, DR.RED)                      # the red cross
    r(339, F - 89, 345, F - 87, DR.RED)
    at("oxygen")
    # An oxygen bottle in its ring by the forward wall.
    box(373, F - 40, 380, F - 1, "#3f8f6b", DR.INK)
    r(375, F - 43, 378, F - 41, SH)
    r(374, F - 22, 379, F - 21, SH)
    return R


def pieces(im):
    """The pieces that are not in the redraw, roughly, for the picture shown: the bell, the chart, the needle."""
    d = At(ImageDraw.Draw(im))
    d.f = PLACE["desk"]
    d.pieslice([109, F - 40, 119, F - 28], 180, 360, fill="#f9c22b", outline=DR.INK)
    d.rectangle([109, F - 35, 119, F - 34], fill=DR.DARK)
    d.rectangle([113, F - 42, 115, F - 41], fill=DR.INK)
    d.f = PLACE["chart"]
    d.rectangle([152, F - 70, 171, F - 41], fill="white", outline=DR.SLATE)
    for y, n, s in ((F - 67, 1, 5), (F - 60, 2, 3), (F - 55, 3, 2), (F - 51, 4, 2), (F - 47, 5, 1), (F - 44, 6, 1)):
        for k in range(n):
            cx = 162 + round((k - (n - 1) / 2) * 16 / n)
            d.rectangle([cx - s // 2, y, cx - s // 2 + s - 1, y + s - 1], fill=DR.INK)
    d.f = PLACE["scale"]
    d.line([(209, F - 54), (205, F - 59)], fill=DR.RED)


def her(im, *at):
    c = Image.open(ROOT / "assets/sprites/her.png").convert("RGBA").crop((0, 0, 84, 84))
    for x, flip, up in at:
        f = c.transpose(Image.FLIP_LEFT_RIGHT) if flip else c
        im.paste(f, (x - 42, F - 84 + 1 - up), f)


HER = ((252, False, 0), (193, True, 4), (84, True, 0))         # at the bell, on the scale, at the counter


if __name__ == "__main__":
    for look in LOOKS:
        R = draw(look)
        im = R.im.copy()
        R.wash(im)                      # (in its own colours, not the palette's: the curtain's folds and the couch were lost)
        im.save(HERE / f"medical-flat-{look}.png")
        im.crop((0, 0, 208, 144)).convert("RGB").save(HERE / f"flat-{look}-p1.png")
        im.crop((176, 0, 384, 144)).convert("RGB").save(HERE / f"flat-{look}-p2.png")
        pieces(im)
        her(im, *HER)
        im.resize((W * 3, 144 * 3), Image.NEAREST).save(HERE / f"flat-{look}-zoom.png")
