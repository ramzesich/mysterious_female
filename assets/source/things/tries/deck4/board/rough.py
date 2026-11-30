"""46 made over (the user, 2026-11-30: "drop this idea. Instead, let's do an electrician working on some power board on
the wall in the corridor, same location. Sparks are coming out of the open board"): the rough. The game's own picture
of deck 4 at 186.5 to 190.8 m (the cart and the small picture taken out: ../pipe/canvas.png, floor on row 150, 48 px a
metre), and drawn by rule on its wall a steel power board at 189.3 m, chest to head high on her (rows 74 to 114, above the handrail), its
door swung open to the right flat on its hinges, its inside rows of breakers, a main switch, cables. For a redraw that
keeps every shape."""
from pathlib import Path
from PIL import Image, ImageDraw
H = Path(__file__).parent
im = Image.open(H.parent / "pipe" / "canvas.png").convert("RGB")
d = ImageDraw.Draw(im)
OUT, ST, ST_L, ST_D = (46, 34, 47), (150, 158, 172), (196, 204, 214), (98, 104, 120)
IN, IN_D = (64, 70, 84), (40, 44, 56)
L, R, T, B = 120, 146, 74, 114                       # the cabinet: x 120 to 146 (189.0 to 189.5 m), above the handrail (row 118)
d.rectangle((L, T, R, B), fill=OUT)
d.rectangle((L + 1, T + 1, R - 1, B - 1), fill=ST)
d.line((L + 1, T + 1, R - 1, T + 1), fill=ST_L); d.line((L + 1, T + 1, L + 1, B - 1), fill=ST_L)
d.line((L + 1, B - 1, R - 1, B - 1), fill=ST_D)
d.rectangle((L + 3, T + 3, R - 3, B - 3), fill=IN_D)  # its open front
d.rectangle((L + 4, T + 4, R - 4, B - 4), fill=IN)
# The main switch, red, top left; three rows of breakers, black with white toggles.
d.rectangle((L + 6, T + 6, L + 11, T + 13), fill=(180, 36, 44)); d.rectangle((L + 8, T + 7, L + 9, T + 10), fill=(240, 220, 210))
for row in range(3):
    y = T + 17 + row * 7
    d.rectangle((L + 5, y, R - 5, y + 4), fill=(28, 28, 36))
    for x in range(L + 6, R - 5, 3):
        d.rectangle((x, y + 1, x + 1, y + 3), fill=(232, 232, 236))
d.rectangle((L + 14, T + 6, R - 6, T + 12), fill=(28, 28, 36))       # a meter
d.rectangle((L + 15, T + 7, R - 7, T + 9), fill=(120, 200, 150))
# Cables out of its foot, down the wall in a conduit to the floor.
d.rectangle((L + 9, B, L + 15, 149), fill=OUT); d.rectangle((L + 10, B, L + 14, 149), fill=ST_D)
d.line((L + 10, B, L + 10, 149), fill=ST)
# The door swung open to the right, flat on its hinges (x 147 to 172), its inside face, a wiring sheet on it.
DL, DR = R + 1, R + 26
d.rectangle((DL, T, DR, B), fill=OUT)
d.rectangle((DL + 1, T + 1, DR - 1, B - 1), fill=ST_D)
d.line((DL + 1, T + 1, DR - 1, T + 1), fill=ST); d.line((DR - 1, T + 1, DR - 1, B - 1), fill=(80, 86, 100))
d.rectangle((DL + 5, T + 6, DR - 5, T + 24), fill=(236, 232, 214)); d.rectangle((DL + 5, T + 6, DR - 5, T + 24), outline=(150, 140, 120))
for y in range(T + 9, T + 23, 3):
    d.line((DL + 7, y, DR - 8, y), fill=(120, 120, 140))
d.polygon([(DL + 12, T + 28), (DL + 8, T + 35), (DL + 16, T + 35)], fill=(244, 200, 40), outline=OUT)   # the yellow warning
d.point((DL + 12, T + 31), fill=OUT); d.point((DL + 12, T + 33), fill=OUT)
for y in (T + 4, B - 6):                                                                                    # its hinges
    d.rectangle((R - 1, y, R + 2, y + 3), fill=(60, 60, 72))
base = Image.open(H.parent / "pipe" / "canvas.png").convert("RGB")
for y in range(116, 122):                                     # the handrail in front of the conduit
    for x in range(L + 9, L + 16):
        p = base.getpixel((x, y))
        if p[0] - p[2] > 30 and y in range(117, 121):
            im.putpixel((x, y), p)
im.save(H / "rough.png")
im.crop((90, 70, 190, 152)).resize((500, 410), Image.NEAREST).save(H / "rough-x5.png")
print(H / "rough-x5.png")
