"""46's pipe and valve, the rough: the game's own picture of deck 4 at 186.5 to 190.8 m (the cart and the small picture
taken out: spot-cleared.png), the inpaint's pipe under the ceiling and its open panel kept (inpaint-1.png, rows 20 to
52, x 108 to 180), and drawn by rule a copper pipe down the wall from it into the floor with a brass valve at waist
height, its red lever pointing forward, toward the plumber. For a redraw that keeps every shape."""
from pathlib import Path
from PIL import Image, ImageDraw
H = Path(__file__).parent
base = Image.open(H / "canvas.png").convert("RGB")
inp = Image.open(H / "inpaint-1.png").convert("RGB")
im = base.copy()
# The pipe under the ceiling and the panel, from the inpaint, where it differs from the place.
for y in range(20, 53):
    for x in range(108, 181):
        a, b = inp.getpixel((x, y)), base.getpixel((x, y))
        if sum(abs(p - q) for p, q in zip(a, b)) > 40:
            im.putpixel((x, y), a)
d = ImageDraw.Draw(im)
CU, CU_D, CU_L, OUT = (196, 112, 72), (140, 72, 52), (232, 160, 112), (52, 36, 40)
BR, BR_D, BR_L, RED, RED_D = (200, 160, 80), (140, 100, 50), (236, 208, 128), (204, 44, 48), (130, 28, 36)
# The pipe down the wall: x 114 to 119, from under the ceiling pipe (row 31) to the floor (138).
d.rectangle((113, 30, 120, 138), fill=OUT)
d.rectangle((114, 30, 119, 138), fill=CU)
d.line((114, 30, 114, 138), fill=CU_L); d.line((119, 30, 119, 138), fill=CU_D)
for y in (60, 126):                    # two clamps to the wall
    d.rectangle((112, y, 121, y + 2), fill=(150, 156, 170)); d.line((112, y + 2, 121, y + 2), fill=(90, 96, 110))
# The valve's body: rows 100 to 112.
d.rectangle((110, 99, 123, 113), fill=OUT)
d.rectangle((111, 100, 122, 112), fill=BR)
d.line((111, 100, 122, 100), fill=BR_L); d.line((111, 112, 122, 112), fill=BR_D); d.line((122, 100, 122, 112), fill=BR_D)
d.rectangle((114, 104, 119, 108), fill=BR_D)      # the stem's nut
# Its lever, forward (left), level: x 96 to 111, rows 104 to 107, a knob at its end.
d.rectangle((96, 103, 111, 108), fill=OUT)
d.rectangle((97, 104, 111, 107), fill=RED)
d.line((97, 107, 111, 107), fill=RED_D)
d.rectangle((94, 102, 99, 109), fill=OUT); d.rectangle((95, 103, 98, 108), fill=RED_D)
im.save(H / "rough.png")
im.crop((80, 10, 190, 145)).resize((550, 675), Image.NEAREST).save(H / "rough-x5.png")
print(H / "rough-x5.png")
