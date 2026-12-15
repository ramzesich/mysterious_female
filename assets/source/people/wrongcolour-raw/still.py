"""The tries of the pair mended: his own head back (his sheet's, its round clear glasses; the tries drew them as black shades), off the green. still/pair-N.png (on green),
still/cut-N.png (alone)"""
from pathlib import Path
from PIL import Image
import pair as P
HERE = Path(__file__).resolve().parent
GREEN = (0, 177, 64, 255)


def key(im):
    im = im.convert("RGBA"); px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, _ = px[x, y]
            if g > 110 and g - r > 100 and g - b > 60:
                px[x, y] = (0, 0, 0, 0)
    return im


def mend(n):
    im = key(Image.open(HERE / f"gen/pair-{n}.png")); px = im.load()
    for y in range(24, 46):
        for x in range(77 if y < 38 else 81, 100):
            px[x, y] = (0, 0, 0, 0)
    head = P.cell(P.P["people"]["stylist"]["anims"]["work"][3]).transpose(Image.FLIP_LEFT_RIGHT)
    im.alpha_composite(head.crop((29, 17, 52, 37)), (29 + 47, 17 + 9))
    return im


if __name__ == "__main__":
    for n in (1, 2):
        c = mend(n); c.save(HERE / f"still/cut-{n}.png"); g = Image.new("RGBA", c.size, GREEN); g.alpha_composite(c); g.convert("RGB").save(HERE / f"still/pair-{n}.png")
