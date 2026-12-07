"""The deck 7 auction crates (try 1, `try-1.png`, the user's choice, 2026-12-06: "Try 1, but let's fix the arrows and the
glasses, they are distorted"): the generator's stencils on each crate's upper and lower panel painted out with the
panel's own grain (the same rows a few px along) and drawn again by pixels in the stencil's own colour, symmetric on
the panel's middle: "this way up" (two arrows over a bar) and the wine glass. Writes `crates.png`, cut to what is drawn.
Then the user's own touch to the glasses in Paint, `crates-by-hand.png` (magenta #FF00FF empty; never written by a
tool), when it is there: the game's picture `assets/ship/auction-crates.png` is made from it, else from `crates.png`."""
from pathlib import Path

from PIL import Image

HERE = Path(__file__).parent
ARROWS = ['..#.....#..', '.###...###.', '#####.#####', '..#.....#..', '..#.....#..', '..#.....#..', '..#.....#..', '...........',
          '###########']
GLASS = ['######', '######', '######', '######', '.####.', '..##..', '..##..', '..##..', '..##..', '######']

im = Image.open(HERE / "try-1.png").convert("RGBA")
im = im.crop(im.getbbox())
px = im.load()
INK = px[12, 8]                             # (the generator's stencil colour, inside its arrow's shaft)
for crate in (0, 32):                       # each crate's left edge (two of 30 px, 2 apart)
    # Paint out: rows 6 to 14 and 23 to 32, columns 9 to 19 of the crate (the panel is 4 to 25), from the same row
    # outside them: 5 px to the left for the left half, 6 to the right for the right.
    for y0, y1 in ((6, 15), (23, 33)):
        for y in range(y0, y1):
            for x in range(9, 20):
                px[crate + x, y] = px[crate + x - 5 if x < 15 else crate + x + 6, y]
    for rows, top, left in ((ARROWS, 6, 9), (GLASS, 23, 12)):
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                if ch == "#":
                    px[crate + left + dx, top + dy] = INK
im.save(HERE / "crates.png")
print(im.size, INK)
OUT = HERE.parents[3] / "ship" / "auction-crates.png"
hand = HERE / "crates-by-hand.png"
if hand.exists():
    im = Image.open(hand).convert("RGBA")
    im.putdata([(0, 0, 0, 0) if p[:3] == (255, 0, 255) else p for p in im.getdata()])
    print("from the user's crates-by-hand.png")
# (Washed 12% toward the corridor's wall, as `muted` in tools/build_ship_art.py does: the user, 2026-12-07.)
WASH, WALL = 0.12, (0xE9, 0xDF, 0xCC)
im.putdata([(*(round(c + (w - c) * WASH) for c, w in zip(p, WALL)), p[3]) if p[3] else p for p in im.getdata()])
im.save(OUT)
