"""The clips' pinned poses, by rule from the approved stills: one camera for everybody (CAM, the bride's), Bumbusik's and the
groom's outstretched arms lowered 3 px toward the hand so that the three hands meet at one height, each with the thing and
without it. Canvas 96 x 80, the figure's middle on column 48, feet on row 76."""
from PIL import Image
from base import HERE

L = lambda n: Image.open(HERE / f"{n}.png").convert("RGBA")
O = (0x2b, 0x20, 0x2c, 255)
NONE = (0, 0, 0, 0)

bride = L("bride-offer-2")
CAM = bride.crop((21, 37, 29, 42))
for x, y in ((6, 4), (7, 4), (5, 4)):           # (her fingers under it)
    CAM.putpixel((x, y), O)
CAM.putpixel((4, 4), O)
CAM.save(HERE / "cam.png")


def shear(im, x0, x1, hand, drop, y0, y1, way):
    """Rows y0..y1 of the columns from x0 (the shoulder's side) to x1 moved down, `drop` px at the hand."""
    out = im.copy()
    n = abs(hand - x0)
    for x in range(min(x0, x1), max(x0, x1) + 1):
        d = min(drop, round(drop * (x - x0) * way / n))
        for y in range(y0, y1 + 1):
            out.putpixel((x, y), NONE)
        for y in range(y0, y1 + 1):
            p = im.getpixel((x, y))
            if p[3]:
                out.putpixel((x, y + d), p)
    return out


def erase(im, x0, x1, y0, y1):
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            im.putpixel((x, y), NONE)


# The bride's hand, the camera gone: her palm up.
b0 = bride.copy()
erase(b0, 21, 25, 36, 42)
for x, y in ((26, 36), (27, 36), (28, 36), (26, 37), (27, 37), (28, 37), (26, 38), (27, 38), (28, 38), (26, 39), (27, 39), (28, 39)):
    b0.putpixel((x, y), NONE)
skin, dark = bride.getpixel((31, 41)), bride.getpixel((26, 42))
for x in (26, 27, 28, 29):
    b0.putpixel((x, 40), dark if x < 29 else skin)
    b0.putpixel((x, 41), skin)
    b0.putpixel((x, 42), dark)
b0.putpixel((25, 41), dark)
b0.save(HERE / "bride-offer-empty.png")

# Bumbusik's reach: the camera out of her hold, her arm sloping down to the bride's height.
h = L("her-hold")
erase(h, 65, 72, 33, 39)
h.putpixel((64, 34), NONE)
for y, c in ((35, O), (36, O), (37, O)):
    h.putpixel((65, y), c)
h.putpixel((64, 38), O)
h.putpixel((64, 39), NONE)
h = shear(h, 57, 66, 64, 3, 33, 40, 1)
h.save(HERE / "her-reach.png")
hold = h.copy()
hold.alpha_composite(CAM, (62, 37))
for x, y in ((62, 39), (63, 39), (62, 40), (63, 40)):   # (her fingers over its near end)
    hold.putpixel((x, y), L("her-hold").getpixel((62, 36)))
hold.save(HERE / "her-hold-2.png")

# The groom's reach, the book out of it.
g = L("groom-book")
erase(g, 21, 28, 26, 38)
gs = L("groom-book").getpixel((30, 36))
for y in (35, 36):
    for x in (27, 28):
        g.putpixel((x, y), gs)
    g.putpixel((26, y), O)
g.putpixel((28, 34), gs)
g.putpixel((27, 34), O)
g.putpixel((28, 33), O)
g.putpixel((27, 37), O)
g.putpixel((28, 37), gs)
g.putpixel((28, 38), O)
g = shear(g, 36, 26, 28, 3, 32, 39, -1)
g.save(HERE / "groom-reach.png")
gc = g.copy()
gc.alpha_composite(CAM, (21, 37))
for x, y in ((27, 39), (28, 39)):
    gc.putpixel((x, y), gs)
gc.save(HERE / "groom-cam.png")

if __name__ == "__main__":
    n = ["bride-offer-2", "bride-offer-empty", "her-reach", "her-hold-2", "groom-reach", "groom-cam"]
    s = Image.new("RGB", (3 * 96, 2 * 66), (233, 222, 200))
    for i, f in enumerate(n):
        im = L(f).crop((0, 14, 96, 80))
        s.paste(im, (i % 3 * 96, i // 3 * 66), im)
    s.resize((288 * 6, 132 * 6), 0).save(HERE / "poses.png")
