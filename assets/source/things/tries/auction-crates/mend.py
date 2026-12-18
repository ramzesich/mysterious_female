"""The deck 7 auction crates (try 1, `try-1.png`, the user's choice, 2026-12-06: "Try 1, but let's fix the arrows and the
glasses, they are distorted"): the generator's stencils on each crate's upper and lower panel painted out with the
panel's own grain (the same rows a few px along) and drawn again by pixels in the stencil's own colour, symmetric on
the panel's middle: "this way up" (two arrows over a bar) and the wine glass. Writes `crates.png`, cut to what is drawn.
Then the user's own touch to the glasses in Paint, `crates-by-hand.png` (magenta #FF00FF empty; never written by a
tool), when it is there: the game's pictures are made from it, else from `crates.png`.
Since 2026-12-18 the game shows two small boxes cut from it by rule (the stairs' blockers, 6: they stand on the flight's
steps, which give 11 px each), `assets/ship/auction-box-glass.png` and `-arrows.png`, 19 x 20: whole rows and columns
left out, none of its pixels changed, the beams and the panel's shade kept all round, the mark in the middle."""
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
OUT = HERE.parents[3] / "ship"
hand = HERE / "crates-by-hand.png"
if hand.exists():
    im = Image.open(hand).convert("RGBA")
    im.putdata([(0, 0, 0, 0) if p[:3] == (255, 0, 255) else p for p in im.getdata()])
    print("from the user's crates-by-hand.png")
# (In their own colours: washed 12% from 2026-12-07, then 8%, then none, the user, 2026-12-18: "Give the crates their original tone".)
# The first crate's columns: a post (its outer 2 px), the shade, 13 of the panel round the mark, the shade, a post.
COLS = [0, 1, 3, *range(8, 21), 26, 28, 29]
# Its rows: the upper panel's mark and the lower one's, each under the top beam and over the bottom one.
BOXES = {"arrows": [*range(0, 17), 37, 38, 40], "glass": [*range(0, 4), *range(21, 33), 36, 37, 38, 40]}
for name, rows in BOXES.items():
    box = Image.new("RGBA", (len(COLS) + 1, len(rows)))      # (an empty column on its right: an even width, so that it lands on whole px)
    for j, y in enumerate(rows):
        for i, x in enumerate(COLS):
            box.putpixel((i, j), im.getpixel((x, y)))
    box.save(OUT / f"auction-box-{name}.png")
