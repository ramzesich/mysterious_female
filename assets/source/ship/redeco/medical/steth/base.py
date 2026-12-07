"""D-composed.png with its stethoscope taken out (the wall there is one colour), the hooks' rail carried on to x 380: steth/base.png the
96 x 96 crop from (288, 20) the stethoscope is inpainted into (mask x 79..95, y 35..62 there: below the rail)."""
from pathlib import Path
from PIL import Image
H = Path(__file__).resolve().parent
im = Image.open(H.parent / "D-composed.png").convert("RGB")
p = im.load()
for y in range(55, 83):
    for x in range(367, 384):
        p[x, y] = (233, 231, 228)
for y in range(52, 55):
    for x in range(374, 381):
        p[x, y] = p[372, y]
im.save(H / "room-base.png")
im.crop((288, 20, 384, 116)).save(H / "base.png")
