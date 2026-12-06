"""Row 93's stage tech on his ladder (2026-12-06): try 2 (him and the lamp, `edit_image_pro_flash` of rough.png, seed 2)
cut from its green, set on the tall ladder5.png (the user, of him on ladder 1's top: "No, ladder has to be higher. He has
to stand on the side of it, top part"; of him on ladder 3's step, "I approve him and the lamp, and the ladder's height.
The ladder has to be generated from a bit of a side angle, so that the stairs would be seen and he would stand on them":
ladder 5, ladder 3 seen a little from the front-left, its treads between two front rails): his shoes on the tread 59 px
over the floor (its rows 24..28, x 9..22), their soles a row into its top surface, the ladder's top part behind him at
his hips; he and the lamp go down 3 px together (his hands stay on it) and the lamp's plate is 3 rows deeper (its top row
repeated), so that it is still flush with the ceiling. Into still.png (green ground, the ceiling strip) and man.png, lamp.png, ladder.png
(each on transparency, in the still's px)."""
from pathlib import Path

from PIL import Image

G, CEIL = (0, 200, 0, 255), (41, 40, 48, 255)
W, H, FLOOR = 88, 136, 135
SHIFT = 3                                 # (his soles' row 74 in try 2 to 77: the tread's top surface is rows 76..78)
LADDER_X = 24                             # (the mended ladder's left, a column wider than ladder 5: its tread x 10..23, 34..47, under his shoes' middle, 40.5)


def green(c):
    # (the ground and its fringe: any px clearly greener than it is red or blue; his clothes, skin and the steel are not)
    return c[1] > 120 and c[0] < 90 and c[2] < 90 or c[1] > 60 and c[1] > c[0] + 35 and c[1] > c[2] + 35


t = Image.open("try2.png").convert("RGBA")
tp = t.load()
layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
lp = layer.load()
for y in range(8, 75):  # (try 2's rows down to his shoes; its ladder below them is not taken)
    for x in range(W):
        if not green(tp[x, y]):
            lp[x, y + SHIFT] = tp[x, y]
for y in range(8, 8 + SHIFT):                     # the lamp's plate made SHIFT rows deeper, flush with the ceiling
    for x in range(W):
        if not green(tp[x, 8]):
            lp[x, y] = tp[x, 8]
# the lamp: its plate and rim (rows 8..17 of the layer), the hands (black gloves, skin) left to him
man, lamp = layer.copy(), Image.new("RGBA", (W, H), (0, 0, 0, 0))
mp, lap = man.load(), lamp.load()
for y in range(8, 18):
    for x in range(36, 62):
        c = lp[x, y]
        if c[3] and (abs(c[0] - c[1]) < 14 and abs(c[1] - c[2]) < 20 and c[0] > 90 or c[0] > 200 and c[1] > 200):
            lap[x, y] = c
            mp[x, y] = (0, 0, 0, 0)
# (The lamp whole, where his gloves hide it in try 2: the generator's own lamp in the flinch's frame 4, his hands away
# from it (../clips/lamp-whole.png, the same plate px for px but 4), its rim and lens filled in under the plate; the
# approved px kept.)
whole = Image.open(Path(__file__).resolve().parent.parent / "clips" / "lamp-whole.png").convert("RGBA")
for y in range(H):
    for x in range(W):
        if not lap[x, y][3] and whole.getpixel((x, y))[3]:
            lap[x, y] = whole.getpixel((x, y))
# (The lamp made better at its own size, 17 x 13 at the same place (the user: "the lamp has to look better (having the
# same dimensions)"): ../lamp/make.py's lamp-better.png in place of the one from try 2.)
if Path("lamp-better.png").exists():
    lamp = Image.open("lamp-better.png").convert("RGBA")
# (The user's own Paint edit, ladder-by-hand.png (magenta #FF00FF empty), in place of the mended one while it is there;
# never written by a tool. Made 2026-12-06 from ladder5-mended.png at the user's "Open the ladder, 1x, in Paint".)
if Path("ladder-by-hand.png").exists():
    lad = Image.open("ladder-by-hand.png").convert("RGBA")
    lad.putdata([(0, 0, 0, 0) if c[:3] == (255, 0, 255) else c for c in lad.getdata()])
else:
    lad = Image.open("ladder5-mended.png").convert("RGBA")   # (its three feet on the floor line: mend_feet.py)
ladder = Image.new("RGBA", (W, H), (0, 0, 0, 0))
ladder.alpha_composite(lad, (LADDER_X, FLOOR - 83))
still = Image.new("RGBA", (W, H), G)
for y in range(8):
    for x in range(W):
        still.putpixel((x, y), CEIL)
for im in (ladder, lamp, man):
    still.alpha_composite(im)
still.save("still.png")
man.save("man.png")
lamp.save("lamp.png")
ladder.save("ladder.png")
print("man", man.getbbox(), "lamp", lamp.getbbox(), "ladder", ladder.getbbox())
