"""Topsiders' bar (deck 11) taller, by rule from the sheet's own (tall-4/frame_1.png): its posts ROWS px longer, so that the barman's head is under its
roof, and its two inner, darker posts (the far ones) out. Run before tools/build_ship_art.py."""
from pathlib import Path
from PIL import Image
H = Path(__file__).resolve().parent
ROWS, INNER = 20, ((13, 15), (44, 46))         # (the inner posts' columns from the picture's own left edge, both ends in)
im = Image.open(H.parent / "tall-4" / "frame_1.png").convert("RGBA")
x0, y0, x1, y1 = im.getbbox(); im = im.crop((x0, y0, x1, y1))
solid = lambda y: sum(im.getpixel((x, y))[3] > 0 for x in range(im.width))
rows = [y for y in range(im.height) if solid(y) <= 14]          # (the rows with nothing but the posts in them)
top, foot = rows[0], rows[-1] + 1
for a, b in INNER:
    for x in range(a, b + 1):
        for y in range(top, foot): im.putpixel((x, y), (0, 0, 0, 0))
at = (top + foot) // 2 + 1
out = Image.new("RGBA", (im.width, im.height + ROWS), (0, 0, 0, 0))
out.paste(im.crop((0, 0, im.width, at)), (0, 0))
for k in range(ROWS): out.paste(im.crop((0, at - 2 + k % 4, im.width, at - 1 + k % 4)), (0, at + k))
out.paste(im.crop((0, at, im.width, im.height)), (0, at + ROWS))
out.save(H / "frame_0.png"); print(im.size, "posts' rows", top, foot, "->", out.size)
