"""The sauna's bench straight on, no slant (the user, 2026-12-15: "a view from the side, not a bit at an angle as they are now"): a rough for PixelLab, 96 x 64 on green, the
floor on row 56, 52 px wide (two of them stand where the old two stood). Its seat as high as the old one's, its slab 13 to 17 px over the floor: the massage's guest
sits on it facing us, her towel's hem 14 px up. rough.png"""
from pathlib import Path
from PIL import Image, ImageDraw
HERE = Path(__file__).resolve().parent
INK, WOOD, LIGHT, DARK = (74, 44, 34), (206, 160, 106), (228, 190, 138), (160, 112, 70)
im = Image.new("RGB", (96, 64), (0, 177, 64)); d = ImageDraw.Draw(im); F, L, R = 56, 22, 73


def board(x0, y0, x1, y1):
    d.rectangle((x0, y0, x1, y1), fill=INK); d.rectangle((x0 + 1, y0 + 1, x1 - 1, y1 - 1), fill=WOOD); d.line((x0 + 1, y0 + 1, x1 - 1, y0 + 1), fill=LIGHT)


for x in (L + 4, R - 8):                       # (the back's posts, behind its slats)
    board(x, F - 36, x + 4, F - 17)
for up in (35, 29, 23):                        # (three slats, the wall between them)
    board(L, F - up, R, F - up + 4)
for x in (L + 3, R - 8):                       # (the legs, and a rail between them)
    board(x, F - 14, x + 5, F - 1)
d.rectangle((L + 9, F - 7, R - 9, F - 5), fill=DARK)
board(L - 1, F - 18, R + 1, F - 13)            # (the seat's front edge)
im.save(HERE / "rough.png"); im.resize((960, 640), 0).save(HERE / "now.png")
