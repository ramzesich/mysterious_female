"""Magnum's pianist and his piano, the flat rough (the user, 2026-12-05: "generate a nice side looking piano player with
their piano. Remove the piano prop"; of the first four tries: "Two pianos on three of the pictures. Some of the pianos
are angled. Let's make it properly"). One grand piano in strict side elevation drawn by rule at the game's size (48 px a
metre: its case 1.8 m), its lid propped, the keys at the pianist's hands; the man from his own sprite (`man-cell.png`,
`pianist` play frame 0), the piece of piano drawn into that sprite taken out. Into `rough.png` (140 x 84, the floor the
bottom row), for PixelLab to redraw with every shape kept.
"""
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
W, H, FLOOR = 140, 84, 83
INK, CASE, SHEEN, LIGHT = (24, 20, 28, 255), (46, 34, 47, 255), (62, 53, 70, 255), (98, 85, 101, 255)
KEY, BRASS = (240, 240, 236, 255), (205, 160, 70, 255)

cell = Image.open(HERE / "man-cell.png").convert("RGBA")
OX, OY = -18, H - 80
man = Image.new("RGBA", cell.size)
for y in range(cell.height):
    for x in range(cell.width):
        r, g, b, a = cell.getpixel((x, y))
        if not a:
            continue
        # (Right of his body, x 44 on: the sprite's own piano; only his hands kept there, by their skin's warmth.)
        skin = r > 150 and r > b + 40 and y < 62
        light = min(r, g, b) > 150
        if x >= 44 and y >= 46 and not (skin or (light and x < 48 and y < 54)):
            continue
        man.putpixel((x, y), (r, g, b, a))

im = Image.new("RGBA", (W, H))
d = ImageDraw.Draw(im)
# The case: 1.8 m from the keys' front to the tail, its rim 14 px deep, its top 35 px over the floor.
X0, X1, TOP, BOT = 37, 124, FLOOR - 31, FLOOR - 19
d.rectangle((X0, TOP, X1, BOT), fill=CASE, outline=INK)
d.line((X0 + 1, TOP + 1, X1 - 1, TOP + 1), fill=SHEEN)
d.line((X0 + 1, BOT - 2, X1 - 1, BOT - 2), fill=SHEEN)
# The tail's end rounded a little.
for y, cut in ((TOP, 2), (TOP + 1, 1), (BOT, 2), (BOT - 1, 1)):
    d.line((X1 - cut + 1, y, X1, y), fill=(0, 0, 0, 0))
# The lid propped open: a wedge from the fallboard to the tail, its stick under it.
d.polygon([(X0 + 8, TOP), (X1 - 4, TOP - 26), (X1, TOP - 24), (X1, TOP)], fill=CASE, outline=INK)
d.line((X0 + 10, TOP - 1, X1 - 4, TOP - 25), fill=LIGHT)
d.line((96, TOP - 1, 99, TOP - 14), fill=INK, width=2)
# The music desk over the keys.
d.rectangle((X0 + 3, TOP - 7, X0 + 9, TOP - 1), fill=CASE, outline=INK)
# The keys at his hands: white keys' front edge and the black keys over it, the keyslip under.
KY = 58
d.rectangle((29, KY, X0 + 2, KY + 2), fill=KEY, outline=INK)
for x in range(31, X0 + 2, 2):
    d.point((x, KY), fill=INK)
d.rectangle((29, KY + 3, X0 + 2, KY + 5), fill=CASE, outline=INK)
# Two legs (front and tail), brass casters; the pedal lyre in the middle with its pedals.
for lx in (X0 + 4, X1 - 8):
    d.rectangle((lx, BOT + 1, lx + 3, FLOOR - 2), fill=CASE, outline=INK)
    d.rectangle((lx, FLOOR - 1, lx + 3, FLOOR), fill=BRASS)
d.rectangle((60, BOT + 1, 63, FLOOR - 3), fill=CASE, outline=INK)
d.line((57, FLOOR - 2, 66, FLOOR - 2), fill=BRASS)
im.alpha_composite(man, (OX, OY))
im.save(HERE / "rough.png")
big = Image.new("RGBA", (W * 5, H * 5), (92, 60, 44, 255))
big.alpha_composite(im.resize((W * 5, H * 5), Image.NEAREST))
big.save(HERE / "rough-5x.png")
