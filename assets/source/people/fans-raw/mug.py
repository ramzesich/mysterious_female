"""The sitting fan's empty mug: his own beer mug (in-c) without its beer, hung by its handle from the hand over his far knee,
in place of the grey bag the generator drew there.    tries/c-chin.png -> tries/c-wait.png"""
from pathlib import Path
from PIL import Image
D = Path(__file__).resolve().parent / "tries"
src, im = (Image.open(D / n).convert("RGBA") for n in ("in-c.png", "c-chin.png"))
OUT = (18, 18, 14, 255)
# The bag out: everything past his leg's outline, over his sandal.
for y in range(62, 73):
    for x in range(73, 81):
        im.putpixel((x, y), (0, 0, 0, 0))
for x in (71, 72):
    im.putpixel((x, 72), (0, 0, 0, 0))
im.putpixel((73, 62), OUT); im.putpixel((73, 63), OUT)
# The mug: its glass by hand, 7 wide and 9 high, a lit edge, a shine, a little foam left at its bottom.
GLASS = {"#": OUT, "r": (236, 242, 244, 255), "g": (176, 197, 206, 255), "d": (138, 160, 172, 255), "w": (250, 252, 252, 255), "f": (226, 221, 190, 255)}
MUG = ["..#####.",
       ".#rrrrr#",
       "##gwggd#",
       "#.#wggd#",
       "#.#gggd#",
       "#.#gwgd#",
       "##gwggd#",
       ".#ffffd#",
       "..#####."]
X, Y = 72, 62
for j, row in enumerate(MUG):
    for i, c in enumerate(row):
        if c != "." and not (X + i <= 72 and im.getpixel((X + i, Y + j))[3]):
            im.putpixel((X + i, Y + j), GLASS[c])
# His fingers round its handle.
for x, y, c in ((72, 63, (234, 168, 131, 255)), (72, 64, (181, 116, 88, 255)), (73, 64, OUT), (72, 65, OUT)):
    im.putpixel((x, y), c)
im.save(D / "c-wait.png")
