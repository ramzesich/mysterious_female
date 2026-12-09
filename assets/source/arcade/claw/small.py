"""The Arcade's claw machine in the world (the user, 2026-12-09: JC, then of three small tries "I like this one", tries/small-3.png),
mended as the user asked: "1. Fix its claw (the right side of it should be like the left)" -- its right prong drawn as the left one
mirrored about the hub's middle (x 28), the glass put back where the old one was; "2. Replace its delivery opening with the one from
the version that you chose" -- small-1's prize door (one plain row out, so it fits the 13 rows) under the drop box, the old door's
place filled with the cabinet's pink. -> world.png (tools/build_arcade.py washes it 24%).  python small.py"""
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
im = Image.open(HERE / "tries" / "small-3.png").convert("RGBA")
GLASS = {(184, 175, 224), (199, 192, 231), (173, 164, 214)}
AXIS = 28
# 1. the claw: right of the hub's middle, rows 16 to 26
for y in range(16, 27):
    for x in range(AXIS + 1, AXIS + 8):
        p, m = im.getpixel((x, y)), im.getpixel((2 * AXIS - x, y))
        if m[:3] not in GLASS:
            im.putpixel((x, y), m)
        elif p[:3] not in GLASS:
            im.putpixel((x, y), (184, 175, 224, 255))
# 2. the prize door
PINK = (253, 110, 159, 255)
for y in range(50, 63):
    for x in range(23, 45):           # (from x 23: the old door's left edge line too)
        im.putpixel((x, y), PINK)
s1 = Image.open(HERE / "tries" / "small-1.png").convert("RGBA")
door = s1.crop((37, 46, 50, 60))
door = Image.fromarray(__import__("numpy").delete(__import__("numpy").array(door), 9, axis=0))   # row 55 of small-1: plain
im.alpha_composite(door, (33, 50))
im.save(HERE / "world.png")
im.resize((im.width * 8, im.height * 8), Image.NEAREST).save(Path("C:/Users/ramze/AppData/Local/Temp/collect/small-fixed-x8.png"))
print(door.size)
