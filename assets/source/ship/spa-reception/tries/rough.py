"""The drinks stand's rough: drinks-2's cabinet, over it a dispenser of 15 x 22 px and three glasses of 5 x 6 drawn flat: drinks-rough.png"""
from PIL import Image, ImageDraw
im = Image.open("drinks-2.png").convert("RGBA"); T = 46                # (the worktop's outline row)
px = im.load()
print([(y, [px[x, y][3] for x in (10, 50)]) for y in range(40, 50)])
top = next(y for y in range(30, 60) if px[57, y][3] and px[8, y][3]); print("worktop", top)
im.paste((0, 0, 0, 0), (0, 0, 64, top)); d = ImageDraw.Draw(im)
INK, GL, GL2, MET = (46, 34, 47, 255), (155, 205, 224, 255), (196, 228, 238, 255), (150, 150, 158, 255)
x, b = 15, top - 1                                              # the dispenser: foot, jar, lid, knob
d.rectangle((x + 1, b - 2, x + 15, b), fill=MET, outline=INK)
d.rectangle((x, b - 17, x + 16, b - 3), fill=GL, outline=INK); d.rectangle((x + 2, b - 15, x + 3, b - 6), fill=GL2)
d.rectangle((x + 1, b - 20, x + 15, b - 18), fill=MET, outline=INK); d.rectangle((x + 7, b - 22, x + 9, b - 21), fill=INK)
for sx, sy, c in ((5, 14, (120, 190, 100, 255)), (10, 13, (245, 215, 90, 255)), (6, 9, (245, 215, 90, 255)), (11, 8, (120, 190, 100, 255))):
    d.rectangle((x + sx, b - sy, x + sx + 2, b - sy + 2), fill=c); im.putpixel((x + sx + 1, b - sy + 1), (235, 245, 215, 255))
d.rectangle((x + 7, b - 5, x + 9, b - 4), fill=MET); d.point((x + 8, b - 3), fill=INK)
for gx in (36, 42, 48):
    d.rectangle((gx, b - 6, gx + 4, b), fill=GL, outline=INK)
im.save("drinks-rough.png")
