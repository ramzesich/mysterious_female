"""The Garden Cafe's buffet, drawn flat by rule at the game's size (after the user's photo of the room: white tiled fronts, a pale stone top, glass
guards under a lit strip, an oak and lattice-glass screen), for PixelLab to redraw in place: rough.png, a sheet of eight pieces on a flat ground.
Each piece's box on the sheet is in BOXES (left, top, right, floor).    python assets/source/ship/cafe-stalls/rough.py"""
import random
from pathlib import Path
from PIL import Image, ImageDraw
HERE = Path(__file__).resolve().parent
GROUND = (196, 120, 196)
INK, STEEL, STEEL_D, STEEL_L = (62, 53, 70), (155, 171, 178), (98, 101, 115), (222, 232, 234)
TILE, GROUT, STONE, STONE_D = (238, 238, 232), (205, 207, 205), (222, 212, 196), (186, 174, 158)
OAK, OAK_D, OAK_L = (200, 144, 92), (152, 100, 62), (226, 178, 124)
LIT, GLASS = (255, 238, 190), (214, 234, 240)
W = 74                                       # a stall's width
BOXES = {}
im = Image.new("RGB", (256, 256), GROUND)
d = ImageDraw.Draw(im)
R = random.Random(4)


def counter(x, y, w=W):
    """The counter: its kick, its white tiles laid in a basket weave, its stone top; returns the top's row."""
    d.rectangle([x + 2, y - 3, x + w - 3, y - 1], fill=STEEL_D)
    d.rectangle([x + 1, y - 23, x + w - 2, y - 4], fill=TILE, outline=INK)
    for r in range(5):
        yy = y - 22 + r * 4
        d.line([x + 2, yy + 3, x + w - 3, yy + 3], fill=GROUT)
        for c in range(x + 2 + (4 if r % 2 else 0), x + w - 3, 8):
            d.line([c, yy, c, yy + 3], fill=GROUT)
    d.rectangle([x, y - 28, x + w - 1, y - 24], fill=STONE, outline=INK)
    d.line([x + 1, y - 27, x + w - 2, y - 27], fill=(240, 232, 220))
    return y - 28


def guard(x, top, w=W):
    """The glass guard over the food: posts, a pane, the lit strip along its top."""
    d.rectangle([x + 2, top - 18, x + w - 3, top - 14], fill=LIT, outline=INK)
    for p in (x + 3, x + w // 2 - 1, x + w - 5):
        d.rectangle([p, top - 13, p + 1, top - 1], fill=STEEL_L)
        d.line([p + 1, top - 13, p + 1, top - 1], fill=STEEL_D)
    d.line([x + 5, top - 13, x + w - 6, top - 13], fill=GLASS)


def bowl(x, top, w, food, spots):
    d.rectangle([x + 1, top - 8, x + w - 2, top - 5], fill=food)
    for _ in range(w // 2):
        d.point((R.randint(x + 1, x + w - 2), R.randint(top - 9, top - 6)), fill=R.choice(spots))
    d.polygon([(x, top - 5), (x + w - 1, top - 5), (x + w - 3, top - 1), (x + 2, top - 1)], fill=(250, 250, 250), outline=INK)


def stall(name, cx, y):
    x = cx - W // 2
    top = counter(x, y)
    if name == "salad":
        guard(x, top)
        for i, (f, s) in enumerate((((90, 168, 72), [(140, 206, 96), (46, 110, 62)]), ((214, 62, 60), [(250, 130, 110), (90, 168, 72)]),
                                    ((240, 208, 90), [(255, 240, 160), (200, 150, 50)]), ((120, 60, 110), [(170, 100, 160), (90, 168, 72)]))):
            bowl(x + 6 + i * 16, top, 14, f, s)
    elif name == "pasta":
        guard(x, top)
        for i, (f, s) in enumerate((((244, 208, 112), [(255, 236, 170), (214, 160, 70)]), ((196, 60, 48), [(240, 110, 80), (90, 168, 72)]),
                                    ((238, 220, 180), [(255, 250, 230), (190, 150, 110)]))):
            px = x + 7 + i * 21
            d.rectangle([px, top - 6, px + 17, top - 1], fill=STEEL, outline=INK)
            d.rectangle([px + 1, top - 8, px + 16, top - 5], fill=f)
            for _ in range(10):
                d.point((R.randint(px + 1, px + 16), R.randint(top - 8, top - 5)), fill=R.choice(s))
        for px in (x + 25, x + 47):                                   # two heat lamps hanging over the pans
            d.line([px, top - 13, px, top - 12], fill=INK)
            d.pieslice([px - 5, top - 13, px + 5, top - 5], 180, 360, fill=STEEL_L, outline=INK)
    elif name == "bakery":
        guard(x, top)
        for i in range(3):
            px = x + 6 + i * 21
            d.rectangle([px, top - 5, px + 18, top - 1], fill=(178, 120, 66), outline=INK)
            if i == 0:                                                # long loaves standing in their basket
                for k in range(4):
                    d.line([px + 3 + k * 4, top - 6, px + 4 + k * 4, top - 12], fill=(222, 160, 84), width=3)
            elif i == 1:                                              # round rolls
                for k in range(3):
                    d.ellipse([px + 1 + k * 5, top - 10, px + 7 + k * 5, top - 5], fill=(214, 148, 76), outline=(140, 84, 42))
            else:                                                     # croissants
                for k in range(2):
                    d.pieslice([px + 1 + k * 8, top - 10, px + 9 + k * 8, top - 2], 180, 360, fill=(230, 170, 80), outline=(140, 84, 42))
    elif name == "desserts":
        guard(x, top)
        d.rectangle([x + 10, top - 3, x + 20, top - 1], fill=STEEL_L)  # a layer cake on its stand
        d.rectangle([x + 7, top - 10, x + 23, top - 4], fill=(250, 226, 232), outline=INK)
        d.line([x + 8, top - 7, x + 22, top - 7], fill=(190, 90, 110))
        for k in range(3):                                            # cherries on it
            d.point((x + 10 + k * 5, top - 11), fill=(206, 40, 60))
        for k in range(3):                                            # glasses of pink, green and cream pudding
            px = x + 28 + k * 7
            d.rectangle([px, top - 8, px + 4, top - 1], fill=((236, 130, 160), (150, 210, 140), (246, 226, 180))[k], outline=INK)
        d.rectangle([x + 50, top - 4, x + 67, top - 1], fill=(250, 250, 250), outline=INK)
        for k in range(3):                                            # chocolate cupcakes on a plate
            d.ellipse([x + 51 + k * 5, top - 9, x + 56 + k * 5, top - 4], fill=(120, 70, 50), outline=INK)
    elif name == "juices":
        for k, c in enumerate(((214, 48, 70), (246, 216, 80), (110, 196, 110))):
            px = x + 8 + k * 15
            d.rectangle([px, top - 17, px + 11, top - 5], fill=c, outline=INK)
            d.rectangle([px, top - 19, px + 11, top - 17], fill=STEEL_D, outline=INK)
            d.rectangle([px + 4, top - 5, px + 7, top - 1], fill=STEEL, outline=INK)
            d.line([px + 2, top - 15, px + 2, top - 8], fill=(255, 255, 255))
        for k in range(3):                                            # glasses, upside down, in a stack
            for j in range(2 if k < 2 else 1):
                d.rectangle([x + 54 + k * 6, top - 6 - j * 6, x + 58 + k * 6, top - 1 - j * 6], fill=GLASS, outline=STEEL_D)
    BOXES[name] = (x, top - 20, x + W, y)


def trays(cx, y):
    """The trays' station: an oak stand, a stack of trays, a pile of plates, the cutlery."""
    x, w = cx - 22, 44
    d.rectangle([x, y - 30, x + w - 1, y - 27], fill=OAK_L, outline=INK)
    d.rectangle([x + 2, y - 26, x + w - 3, y - 1], fill=OAK, outline=INK)
    d.line([cx, y - 25, cx, y - 2], fill=OAK_D)
    for k in range(6):                                                # trays
        d.rectangle([x + 2, y - 33 - k * 2, x + 22, y - 32 - k * 2], fill=(120, 84, 70) if k % 2 else (150, 108, 88))
    d.rectangle([x + 2, y - 44, x + 22, y - 31], outline=INK)
    for k in range(5):                                                # plates
        d.line([x + 26, y - 32 - k * 2, x + 36, y - 32 - k * 2], fill=(250, 250, 250))
        d.line([x + 27, y - 31 - k * 2, x + 35, y - 31 - k * 2], fill=STEEL)
    d.rectangle([x + 38, y - 37, x + 42, y - 31], fill=STEEL_L, outline=INK)
    BOXES["trays"] = (x, y - 46, x + w, y)


def screen(x, y, w=72, h=74):
    """The room's own screen: an oak base and frame, frosted glass over it with the lattice across."""
    b = 28
    d.rectangle([x, y - b, x + w - 1, y - 1], fill=OAK, outline=INK)
    for k in range(1, 4):
        d.line([x + k * w // 4, y - b + 2, x + k * w // 4, y - 2], fill=OAK_D)
    d.rectangle([x, y - h, x + w - 1, y - b], fill=(206, 222, 224), outline=INK)
    for k in range(-h, w, 12):
        for s in (1, -1):
            for t in range(h - b - 2):
                px = x + (k + t if s == 1 else w - k - t)
                if x + 2 <= px < x + w - 2:
                    d.point((px, y - h + 2 + t), fill=(246, 250, 250))
                    d.point((min(px + 1, x + w - 3), y - h + 2 + t), fill=(246, 250, 250))
    for p in (x, x + w - 3):
        d.rectangle([p, y - h, p + 2, y - 1], fill=OAK_L, outline=INK)
    d.rectangle([x - 1, y - b - 3, x + w, y - b], fill=OAK_L, outline=INK)
    d.rectangle([x - 1, y - h - 2, x + w, y - h], fill=OAK_L, outline=INK)
    BOXES["screen"] = (x - 1, y - h - 2, x + w + 1, y)


def tiles(x, y, w=96, h=80):
    """A stretch of the serving wall: grey-green glazed tiles, a lit soffit along its top."""
    d.rectangle([x, y - h, x + w - 1, y - 1], fill=(132, 152, 144))
    for r in range(h // 5):
        yy = y - h + 8 + r * 5
        if yy >= y:
            break
        d.line([x, yy, x + w - 1, yy], fill=(108, 128, 122))
        for c in range(x + (6 if r % 2 else 0), x + w, 12):
            d.line([c, yy, c, min(yy + 5, y - 1)], fill=(108, 128, 122))
    d.rectangle([x, y - h, x + w - 1, y - h + 7], fill=LIT)
    for c in range(x, x + w, 24):
        d.line([c, y - h, c, y - h + 7], fill=STEEL)
    d.line([x, y - h + 8, x + w - 1, y - h + 8], fill=INK)
    BOXES["tiles"] = (x, y - h, x + w, y)


for n, cx, y in (("salad", 43, 62), ("pasta", 128, 62), ("bakery", 213, 62), ("desserts", 43, 132), ("juices", 128, 132)):
    stall(n, cx, y)
trays(213, 132)
screen(12, 232)
tiles(128, 232)
if __name__ == "__main__":
    im.save(HERE / "rough.png")
    im.resize((1024, 1024), 0).save(HERE / "gen" / "rough-x4.png")
    print(BOXES)
