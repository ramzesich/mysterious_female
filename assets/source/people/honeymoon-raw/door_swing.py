"""The door's swing (clips/door) cleaned: the frame and the cabin behind it door-open.png's own everywhere but on the leaf; on
the leaf the carpet the generator let through filled with its wood; the last is door-ajar.png. door-swing-0..4.png (0 wide
open, 4 ajar) and each washed (-bg) as the corridor's doors; the leaf's left edge by frame printed."""
from PIL import Image
from base import HERE

op, aj = Image.open(HERE / "door-open.png").convert("RGBA"), Image.open(HERE / "door-ajar.png").convert("RGBA")
WOOD = (200, 101, 55, 255)
EDGE = []
for n in range(5):
    if n == 0:
        out = op.copy()
        left = 29
    elif n == 4:
        out = aj.copy()
        left = 8
    else:
        im = Image.open(HERE / f"clips/door/{n:02d}.png").convert("RGBA").crop((14, 3, 50, 77))
        dark = lambda p: sum(p[:3]) < 150
        # (The leaf's left outline: the column with the longest dark run between the frame's own.)
        left = max(range(6, 28), key=lambda x: sum(dark(im.getpixel((x, y))) for y in range(10, 70)))
        out = op.copy()
        for y in range(5, 74):
            for x in range(left - 3, 33):
                p = im.getpixel((x, y))
                if x < left and not (30 < y < 46 and sum(abs(a - b) for a, b in zip(p, op.getpixel((x, y)))) > 60):
                    continue
                out.putpixel((x, y), p)
        # Above and below the leaf's slanted ends the cabin shows; between them it is all wood.
        for x in range(left + 1, 31):
            col = [y for y in range(5, 74) if dark(out.getpixel((x, y)))]
            top = min((y for y in col if y < 16), default=5)
            bot = max((y for y in col if y > 60), default=73)
            for y in range(5, 74):
                r, g, b, _ = out.getpixel((x, y))
                if y < top or y > bot:
                    out.putpixel((x, y), op.getpixel((min(x, 25), y)))
                elif top < y < bot and 150 < r < 215 and 95 < g < 135 and 85 < b < 135:
                    out.putpixel((x, y), WOOD)
    EDGE.append(left)
    out.save(HERE / f"door-swing-{n}.png")
    bg = Image.new("RGBA", out.size)
    for y in range(74):
        for x in range(36):
            *c, a = out.getpixel((x, y))
            bg.putpixel((x, y), tuple(round(v * 0.65 + w * 0.35) for v, w in zip(c, (232, 221, 200))) + (a,))
    bg.save(HERE / f"door-swing-{n}-bg.png")
print("the leaf's left edge:", EDGE)
if __name__ == "__main__":
    s = Image.new("RGB", (5 * 40, 80), (233, 222, 200))
    for n in range(5):
        im = Image.open(HERE / f"door-swing-{n}.png")
        s.paste(im, (n * 40 + 2, 3), im)
    s.resize((1600, 640), 0).save(HERE / "door-swing.png")
