"""The manicure table made again in the stations' look: a rough, 96 x 64 on green, the floor on row 56: a desk to her waist (28 px), a padded stool either
side, the lamp and the bottles on it. nails.png"""
from pathlib import Path
from PIL import Image, ImageDraw
HERE = Path(__file__).resolve().parent
INK, MINT, WHITE, STEEL, PAD = (49, 36, 44), (124, 171, 147), (236, 236, 232), (178, 186, 190), (60, 56, 58)
im = Image.new("RGB", (96, 64), (0, 177, 64)); d = ImageDraw.Draw(im)
d.rectangle((26, 28, 69, 32), fill=INK); d.rectangle((27, 29, 68, 31), fill=WHITE)
d.rectangle((47, 33, 67, 55), fill=INK)
for y in (33, 41, 49):
    d.rectangle((48, y, 66, y + 6), fill=MINT); d.line((54, y + 3, 60, y + 3), fill=WHITE)
d.rectangle((28, 33, 30, 55), fill=INK); d.line((29, 33, 29, 55), fill=STEEL)
for x in (14, 81):
    d.rectangle((x - 8, 36, x + 8, 40), fill=INK); d.rectangle((x - 7, 37, x + 7, 39), fill=PAD)
    d.rectangle((x - 1, 41, x + 1, 53), fill=STEEL); d.rectangle((x - 7, 53, x + 7, 55), fill=INK); d.line((x - 6, 54, x + 6, 54), fill=STEEL)
d.line((58, 28, 58, 17), fill=INK); d.line((58, 17, 48, 13), fill=INK); d.rectangle((42, 12, 50, 15), fill=STEEL); d.rectangle((55, 26, 61, 27), fill=INK)
for x, c in ((29, (214, 92, 92)), (33, (240, 150, 170)), (37, (150, 90, 180))):
    d.rectangle((x, 24, x + 2, 27), fill=c); d.point((x + 1, 23), fill=INK)
d.rectangle((41, 26, 52, 27), fill=(240, 226, 230))
im.save(HERE / "nails.png")
