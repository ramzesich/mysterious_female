"""The set his clips are made on: 96 x 96 green, the floor on row 88, the dryer and the chair flat magenta (as the couple's, hatpair-raw/sets.py),
so that a clip moves only him and the game keeps one dryer. He faces right here; the game has him mirrored.
still/set-bare.png (his eyes shut, no slice), still/set-on.png (the slice on), still/furniture.png, still/bare.png; FURN the furniture's pixels."""
from pathlib import Path
from PIL import Image
HERE = Path(__file__).resolve().parent
GREEN, MAGENTA = (0, 177, 64, 255), (255, 0, 255, 255)
SKIN, SHADE, DEEP, INK, HAIR = (237, 174, 135, 255), (198, 130, 98, 255), (158, 91, 69, 255), (46, 34, 47, 255), (104, 60, 48, 255)
man = Image.open(HERE / "still/man.png").convert("RGBA")


def is_furniture(x, y):
    r, g, b, a = man.getpixel((x, y))
    if not a:
        return False
    if y <= 32 or x <= 33 or (y >= 84 and x <= 37):
        return True
    if not (37 <= x <= 64 and 57 <= y <= 88):
        return False
    if y >= 76:
        return x <= 63 and r - b < 40
    skin = r - b > 40
    if skin:
        return False
    if y in (69, 70):
        return x <= 60
    return r + g + b < 420 and not (x > 62 and y > 70) and not (y < 64 and x > 46)


FURN = {(x, y) for x in range(96) for y in range(96) if is_furniture(x, y)}


def bare():
    """The slice off: a shut eye under a brow."""
    im = man.copy()
    for x in range(46, 52):
        for y in range(38, 43):
            c = man.getpixel((x, y))
            if c[1] > c[0] or (c[1] - c[2] > 25 and sum(c[:3]) > 560):
                im.putpixel((x, y), SKIN)
    for x, y, c in ((47, 38, HAIR), (48, 37, HAIR), (49, 37, HAIR), (50, 38, HAIR), (47, 40, DEEP), (48, 41, INK), (49, 41, INK), (50, 40, DEEP), (47, 42, SKIN), (48, 42, SHADE), (49, 42, SHADE)):
        im.putpixel((x, y), c)
    return im


def on_set(im):
    o = Image.new("RGBA", im.size, GREEN); o.alpha_composite(im)
    for p in FURN:
        o.putpixel(p, MAGENTA)
    return o


if __name__ == "__main__":
    f = Image.new("RGBA", man.size)
    for p in FURN:
        f.putpixel(p, man.getpixel(p))
    f.save(HERE / "still/furniture.png"); b = bare(); b.save(HERE / "still/bare.png")
    on_set(b).convert("RGB").save(HERE / "still/set-bare.png"); on_set(man).convert("RGB").save(HERE / "still/set-on.png")
    o = Image.new("RGBA", (96 * 3, 96), (222, 230, 214, 255))
    for k, i in enumerate((on_set(man), on_set(b), b)):
        o.alpha_composite(i, (96 * k, 0))
    o.crop((20, 10, 288, 92)).resize((268 * 6, 82 * 6), 0).convert("RGB").save(HERE / "now.png")
