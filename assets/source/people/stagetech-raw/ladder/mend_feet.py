"""Ladder 5's feet on one floor line (the user: "The ladder's legs are uneven now"): seen from the front-left, its near
front foot ends on row 83, its far front foot on 82 and its back foot on 80. Each is brought down to 83 by its own
pixels: the far front foot (x 0..7, rows 78..82) one row down, its rail's row 77 repeated over it; the back foot (x 37..46,
rows 76..80) three rows down and one px aft, its leg's rows 73..75 repeated one px aft over it, so that the leg keeps its
slant. Then (the user: "Also fix the left-most leg at the bottom part, it looks off. It should continue the same angle")
the far front leg, which runs 1 px forward every 5 rows down to row 70 and then stood straight and a px thinner for its
last 9 rows: its rows 75..78 its own 5 px row 72, a px forward, its foot (rows 79..83) a px forward too; the picture one
column wider on the left for it (so everything else is 1 px aft of ladder5.png: compose.py's LADDER_X is one less).
Into ladder5-mended.png."""
from PIL import Image

src = Image.open("ladder5.png").convert("RGBA")
out = src.copy()


def block(im, x0, x1, y0, y1):
    return im.crop((x0, y0, x1 + 1, y1 + 1))


def clear(im, x0, x1, y0, y1):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            im.putpixel((x, y), (0, 0, 0, 0))


# the far front foot: rows 78..82 down to 79..83, row 78 its rail's row 77
foot = block(src, 0, 7, 78, 82)
clear(out, 0, 7, 78, 82)
out.alpha_composite(foot, (0, 79))
out.alpha_composite(block(src, 0, 7, 77, 77), (0, 78))
# the back foot: rows 76..80 down to 79..83 and 1 px aft; rows 76..78 its leg's 73..75, 1 px aft
foot = block(src, 37, 46, 76, 80)
leg = block(src, 37, 46, 73, 75)
clear(out, 37, 47, 76, 83)
out.alpha_composite(leg, (38, 76))
out.alpha_composite(foot, (38, 79))
# the far front leg at its own slant: one column more on the left
wide = Image.new("RGBA", (out.width + 1, out.height), (0, 0, 0, 0))
wide.alpha_composite(out, (1, 0))
foot = block(wide, 1, 8, 79, 83)                 # (its foot, x 0..7 of ladder5.png)
row = block(wide, 3, 7, 72, 72)                  # (its 5 px row, x 2..6)
clear(wide, 0, 8, 75, 83)
for y in range(75, 79):
    wide.alpha_composite(row, (2, y))
wide.alpha_composite(foot, (0, 79))
out = wide
out.save("ladder5-mended.png")
for y in range(70, 84):
    print(y, ''.join('#' if out.getpixel((x, y))[3] else '.' for x in range(out.width)))
