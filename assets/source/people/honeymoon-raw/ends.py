"""The clips' first and last pictures (ends/): the couple on one canvas, 112 x 80, its column 0 at world x 6912 (the bride
stands at 6960, the groom at 6996, their door's middle at 6990), feet on row 76."""
from PIL import Image
from stills2 import HERE, L, NONE, O, shear

E = HERE / "ends"
E.mkdir(exist_ok=True)
MAG = (255, 0, 255, 255)


def pair(*parts):
    out = Image.new("RGBA", (112, 80))
    for im, x, dy, flip in parts:
        im = L(im) if isinstance(im, str) else im
        if flip:
            im = im.transpose(Image.FLIP_LEFT_RIGHT)
        big = Image.new("RGBA", (112 + 96 * 2, 80))
        big.alpha_composite(im.crop((0, max(0, -dy), 96, 80)), (96 + x - 48, max(0, dy)))
        out.alpha_composite(big.crop((96, 0, 208, 80)))
    return out


# (The book a flat magenta panel, 8 x 11: the game draws its own there.)
bk = L("groom-reach")
for y in range(30, 41):
    for x in range(20, 28):
        bk.putpixel((x, y), MAG)
for y in (38, 39):
    bk.putpixel((27, y), bk.getpixel((30, 38)))
bk.save(HERE / "groom-panel.png")

pair(("in-groom", 84, 0, 0), ("bride-offer-empty", 48, 0, 0)).save(E / "p1a.png")
pair(("pose-hug", 70, 0, 0)).save(E / "p1b.png")
pair(("in-bride", 74, 0, 0), ("groom-reach", 46, 0, 0)).save(E / "p3b.png")
pair(("in-bride", 74, 0, 0), ("groom-cam", 46, 0, 0)).save(E / "p4a.png")
pair(("in-bride", 74, 0, 0), ("groom-panel", 46, 0, 0)).save(E / "p4b.png")
pair(("carry-wrap", 50, 0, 1)).save(E / "p5b.png")
pair(("carry-back", 77, -2, 0)).save(E / "p6b.png")
