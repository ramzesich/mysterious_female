"""The florist of deck 7's forward lobby (deck 7's play-test, 3, GF; the user, 2026-12-07; src/world/florist.js), from
assets/source/people/florist-raw/ (its README has the jobs), in her own colours:

  assets/source/people/florist/   her frames for the people's sheet: her stand and walk hugging the bouquet (its own pixels
                                  laid back in every frame), her back with it showing round her, `fuss` at an urn, `gasp`
  assets/ship/florist/            urn.png; bouquet.png, bouquet-w20.png (in the urn once she is gone); bits.png, 52 px cells:
                                  0 to 3 the bouquet by quarter turns, 4 as it sits on Bumbusik's head, its stems and bow up

    python tools/build_florist.py       then tools/build_people.py, tools/build_heads.py"""
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SRC, PEOPLE, OUT = ROOT / "assets/source/people/florist-raw", ROOT / "assets/source/people/florist", ROOT / "assets/ship/florist"
INK, WALL = (46, 34, 47, 255), (0xE9, 0xDF, 0xCC)
# The bouquet's place in each frame of the walk, from where the still (37, 8) has it (measured; 7 between its neighbours).
AT = {0: (0, 0), 1: (1, 0), 2: (1, 1), 3: (1, 1), 4: (0, 0), 5: (-1, 0), 6: (-1, 1), 7: (-1, 1), 8: (0, 0)}
HEAP = 34                       # its rows that are flowers


def hard(im):
    """No soft edges; the black outlines the game's ink."""
    im = im.convert("RGBA")
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            px[x, y] = (0, 0, 0, 0) if a <= 127 else INK if r + g + b < 60 else (r, g, b, 255)
    return im


def pic(name):
    return hard(Image.open(SRC / f"{name}.png"))


def washed(im, k=0.2):
    o = im.copy()
    px = o.load()
    for y in range(o.height):
        for x in range(o.width):
            if px[x, y][3]:
                px[x, y] = tuple(round(c + (w - c) * k) for c, w in zip(px[x, y], WALL)) + (255,)
    return o


BOUQUET = pic("bouquet-a")


def carrying(name, i):
    """A frame of her hugging it, the flowers the bouquet's own pixels; 80 x 80, her middle column 40."""
    im = pic(name)
    dx, dy = AT[i]
    ox, oy = 37 + dx, 8 + dy
    heap = BOUQUET.crop((0, 0, 40, HEAP))
    mask = {(ox + x, oy + y) for y in range(HEAP) for x in range(40) if heap.getpixel((x, y))[3]}
    px = im.load()
    # (What the generator drew of it past its own outline: forward of her head, and over its top.)
    for x in range(44 + dx, 96):
        for y in range(oy + HEAP - 4):
            if (x, y) not in mask:
                px[x, y] = (0, 0, 0, 0)
    for x in range(40):
        for y in range(oy + 4):
            if (ox + x, y) not in mask:
                px[ox + x, y] = (0, 0, 0, 0)
    im.alpha_composite(heap, (ox, oy))
    return im.crop((0, 0, 80, 80))


def back():
    """Her back to us, the bouquet in front of her showing round her."""
    o = Image.new("RGBA", (80, 80))
    o.alpha_composite(BOUQUET, (20, 8))
    o.alpha_composite(pic("north"), (8, 16))
    return o


def hat():
    """Upside down on her head: the heap cut level over her eyes, its corners rounded."""
    f = BOUQUET.transpose(Image.FLIP_TOP_BOTTOM).crop((0, 0, 40, 34))
    px = f.load()
    for x in range(40):
        low = 33 - (3 if x < 4 or x > 35 else 1 if x < 8 or x > 31 else 0)
        for y in range(low, 34):
            px[x, y] = (0, 0, 0, 0)
        if px[x, low - 1][3]:
            px[x, low - 1] = INK
    return f


def main():
    for d in ("walk", "fuss", "gasp"):
        (PEOPLE / d).mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    carrying("carry-a", 0).save(PEOPLE / "stand.png")
    back().save(PEOPLE / "back.png")
    for i in range(1, 9):
        carrying(f"clips/walk-b/{i}", i).save(PEOPLE / f"walk/{i - 1}.png")
    for clip, n in (("fuss", 25), ("gasp", 13)):
        for i in range(n):
            pic(f"clips/{clip}-a/{i}").save(PEOPLE / f"{clip}/{i}.png")
    washed(pic("urn-a")).save(OUT / "urn.png")
    BOUQUET.save(OUT / "bouquet.png")
    washed(BOUQUET).save(OUT / "bouquet-w20.png")
    bits = Image.new("RGBA", (52 * 5, 52))
    for k in range(4):
        q = BOUQUET.rotate(90 * k, expand=True)         # (1 a quarter turn to the left, 2 upside down, 3 to the right)
        bits.alpha_composite(q, (52 * k + (52 - q.width) // 2, (52 - q.height) // 2))
    h = hat()
    bits.alpha_composite(h, (52 * 4 + 6, 52 - 33))      # (its lowest row the cell's)
    bits.save(OUT / "bits.png")


if __name__ == "__main__":
    main()
