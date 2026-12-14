"""The chair and the table cut from gen/set-2.png into cut/chair.png (22 px wide, facing right) and cut/table.png; the chair's seat brought 2 px
lower, to the height the game's diners sit at (two rows out of the legs, two more in the back).    python assets/source/ship/cafe-stalls/cut_set.py"""
from pathlib import Path
from PIL import Image
HERE = Path(__file__).resolve().parent
im = Image.open(HERE / "gen" / "set-2.png").convert("RGBA")
px = im.load()
for y in range(im.height):
    for x in range(im.width):
        r, g, b, _ = px[x, y]
        if r - g > 40 and b - g > 40 and r > 140:
            px[x, y] = (0, 0, 0, 0)


def piece(x0, x1):
    c = im.crop((x0, 0, x1, 48))
    return c.crop(c.getchannel("A").getbbox())


chair, table = piece(4, 34), piece(42, 92)


def rows(im, order):
    out = Image.new("RGBA", (im.width, len(order)))
    for y, r in enumerate(order):
        out.paste(im.crop((0, r, im.width, r + 1)), (0, y))
    return out


h = chair.height
order = list(range(h))
legs = [h - 5, h - 8]
order = [r for r in order if r not in legs]
order = order[:9] + [9, 10] + order[9:]
order.sort()
chair = rows(chair, order)
chair.save(HERE / "cut" / "chair.png")
table.save(HERE / "cut" / "table.png")
print(chair.size, table.size)
