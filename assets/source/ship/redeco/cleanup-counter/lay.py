"""The cleaned cabin's chest of drawers (UY) and painting (VD) laid into its picture: lay.png, the room's size, only what
changes (tools/redecorate_rooms.py `laid`): the vacuum's dock and its halo out of the wall and the skirting, the chest cut
from its try by what differs from the bare wall, stood on the floor as the bed is and washed as the room's furniture, the
painting inside its frame. Prints where the clock stands: the chest's middle, its top px over the floor (row 128)."""
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
left, chest = (Image.open(HERE / f"{n}.png").convert("RGB") for n in ("in-left", "counter-uy"))      # the room's 0..96, 48..136
out = Image.new("RGBA", (240, 144))
for y in range(64, 80):
    for x in range(16, 44):
        out.putpixel((x, 48 + y), left.getpixel((2 + x % 6, y)) + (255,))
cut = Image.new("RGBA", (44, 88))
for y in range(41, 80):
    for x in range(3, 30):
        c, w = chest.getpixel((x, y)), left.getpixel((x, y))
        if sum(abs(i - j) for i, j in zip(c, w)) > (90 if y > 73 else 22) and not (y > 73 and c[2] > 120):
            cut.putpixel((x, y), tuple(round(i * 0.7 + w * 0.3) for i, w in zip(c, (233, 222, 200))) + (255,))
# (Its top's pale corner filled from beside it; between its feet only floor.)
for x in (28, 29):
    cut.putpixel((x, cut.getbbox()[1]), cut.getpixel((26, cut.getbbox()[1])))
for y in range(75, 80):
    for x in range(8, 26):
        cut.putpixel((x, y), (0, 0, 0, 0))
box = cut.getbbox()
down = 79 - box[3]
out.alpha_composite(cut, (0, 48 + down))
out.paste(Image.open(HERE / "picture-vd.png").convert("RGBA").crop((18, 22, 46, 41)), (124, 38))
out.save(HERE / "lay.png")
print("cut", box, "down", down, "| the clock: x", (box[0] + box[2]) / 2, "up", 128 - (48 + box[1] + down))
