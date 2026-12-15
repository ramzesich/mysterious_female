"""The slippers' three looks from the tries: `eb` side on, on one line (side-2); `ec` the same pair, the farther one a step ahead and 2 px up;
`ed` stood on their heels against the wall (lean-2's right one, its outline whole, and its mirror)."""
from pathlib import Path
from PIL import Image, ImageOps
H = Path(__file__).resolve().parent; T = H / "tries"; INK = (46, 34, 47, 255)
crop = lambda n: (lambda im: im.crop(im.getbbox()))(Image.open(T / f"{n}.png").convert("RGBA"))
def ink(im):
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            if a < 128: px[x, y] = (0, 0, 0, 0)
            elif max(r, g, b) < 86: px[x, y] = INK
            else: px[x, y] = (r, g, b, 255)
    return im
eb = ink(crop("side-2")); eb.save(T / "eb.png")
one = eb.crop((0, 0, 12, 7)); ec = Image.new("RGBA", (19, 9)); ec.alpha_composite(one, (7, 0)); ec.alpha_composite(one, (0, 2)); ec.save(T / "ec.png")
l = ink(crop("lean-2")); print(l.size); r = l.crop((7, 0, 14, 14)); p = r.load()
for y in range(14): print("".join("." if p[x, y][3] == 0 else "#" if p[x, y] == INK else "o" for x in range(7)))
for y in (3, 4, 5, 6): p[0, y] = INK                  # its outline whole on the left, and the dark opening under the band
p[6, 3] = INK
for x in range(1, 6): p[x, 6] = (98, 85, 101, 255)
ed = Image.new("RGBA", (13, 14)); ed.alpha_composite(r, (6, 0)); ed.alpha_composite(ImageOps.mirror(r), (0, 0)); ed.save(T / "ed.png")
