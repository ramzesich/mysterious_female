"""The buffet's pieces cut out of the redrawn sheet (gen/sheet-b.png, its pasta and bakery from gen/inp-1.png): the magenta ground and what of it
shows through the glass made empty, each piece trimmed, into cut/<name>.png; cut/all-x5.png to look at.    python assets/source/ship/cafe-stalls/cut.py"""
from pathlib import Path
from PIL import Image
from rough import BOXES
HERE = Path(__file__).resolve().parent
(HERE / "cut").mkdir(exist_ok=True)
sheet = Image.open(HERE / "gen" / "sheet-b.png").convert("RGB")
LAMPS = [sheet.crop((x, 21, x + 12, 28)) for x in (111, 130)]           # (its two heat lamps, which the new food's picture left out)
sheet.paste(Image.open(HERE / "gen" / "inp-1.png").convert("RGB"), (0, 8))


def ground(p):
    r, g, b = p
    return r + g + b > 430 and r - g > 22 and b - g > 22


def glass(p):
    """What the magenta left in the glass, a lavender: the pale blue of the room's own glass."""
    r, g, b = p
    return r + g + b > 430 and b - g > 9 and b - r > -14


def cut(name):
    x0, y0, x1, y1 = BOXES[name]
    box = (x0 - 4, y0 - 4, x1 + 5, y1 + 2)
    im = sheet.crop(box).convert("RGBA")
    px = im.load()
    if name == "pasta":
        for lamp, x in zip(LAMPS, (111, 130)):
            for j in range(lamp.height):
                for i in range(lamp.width):
                    q = lamp.getpixel((i, j))
                    if not ground(q) and not glass(q):
                        px[x + i - box[0], 21 + j - box[1]] = q + (255,)
    if name != "tiles":
        for y in range(im.height):
            for x in range(im.width):
                if ground(px[x, y][:3]):
                    px[x, y] = (0, 0, 0, 0)
                elif name in ("salad", "pasta", "bakery", "desserts") and y < 24 and glass(px[x, y][:3]):
                    v = sum(px[x, y][:3]) / 3 / 205
                    px[x, y] = (min(255, int(196 * v)), min(255, int(220 * v)), min(255, int(228 * v)), 255)
        # What is left over that is not the piece: specks of a few px.
        seen, keep = set(), []
        for y in range(im.height):
            for x in range(im.width):
                if px[x, y][3] and (x, y) not in seen:
                    stack, part = [(x, y)], []
                    seen.add((x, y))
                    while stack:
                        a, b = stack.pop()
                        part.append((a, b))
                        for i in (-1, 0, 1):
                            for j in (-1, 0, 1):
                                q = (a + i, b + j)
                                if 0 <= q[0] < im.width and 0 <= q[1] < im.height and q not in seen and px[q][3]:
                                    seen.add(q)
                                    stack.append(q)
                    keep.append(part)
        for part in keep:
            if len(part) < 12:
                for q in part:
                    px[q] = (0, 0, 0, 0)
    else:
        im = sheet.crop((x0 + 1, y0 + 1, x1 - 1, y1 - 1)).convert("RGBA")
    im = im.crop(im.getchannel("A").getbbox())
    im.save(HERE / "cut" / f"{name}.png")
    return im


if __name__ == "__main__":
    ims = {n: cut(n) for n in BOXES}
    s = Image.new("RGB", (330, 190), (238, 240, 238))
    x = y = 4
    for n, im in ims.items():
        if x + im.width > 326:
            x, y = 4, y + 62
        s.paste(im, (x, y), im)
        print(n, im.size)
        x += im.width + 5
    s.resize((s.width * 5, s.height * 5), 0).save(HERE / "cut" / "all-x5.png")
