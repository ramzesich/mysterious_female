"""A flat rough of the binoculars' view of the Gdański Klub Morsów: the composition only (sizes, places)."""
import math, random
from pathlib import Path
from PIL import Image, ImageDraw
OUT = Path(r"C:\Users\ramze\AppData\Local\Temp\d6i")
SRC = Path(r"C:\Users\ramze\Development\mysterious_female-fill-ship\assets\source\sky\tries")
W, H = 600, 320          # the whole picture: the view (480 x 270) and 60 / 25 px to look round
im = Image.new("RGBA", (W, H))
d = ImageDraw.Draw(im)
def lerp(a, b, t): return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))
SKY_TOP, HAZE = (95, 184, 240), (205, 238, 255)
SHORE = 166               # the sand's foot at the water
for y in range(0, 134):
    d.line([(0, y), (W, y)], fill=lerp(SKY_TOP, HAZE, y / 134))
for y in range(134, SHORE):
    d.line([(0, y), (W, y)], fill=HAZE)
for name, x, y in (("mid-soft/2.png", 70, 30), ("mid-soft/5.png", 330, 56), ("between-soft/1.png", 470, 14)):
    c = Image.open(SRC / name).convert("RGBA")
    im.alpha_composite(c, (x, y))
rnd = random.Random(4)
# the dunes and the pines behind the beach
for x in range(W):
    top = 128 + round(4 * math.sin(x / 37) + 3 * math.sin(x / 11))
    d.line([(x, top), (x, 150)], fill=(84, 126, 100))
    if rnd.random() < 0.45:
        h = rnd.randint(4, 12)
        d.line([(x, top - h), (x, top)], fill=(55, 78, 74))
for x in range(W):
    dt = 144 + round(3 * math.sin(x / 23))
    d.line([(x, dt), (x, 156)], fill=(222, 206, 160))
d.rectangle([0, 156, W, SHORE - 1], fill=(240, 226, 186))
# towels and bags on the sand
for x, c in ((150, (180, 60, 60)), (182, (60, 110, 190)), (420, (240, 200, 60))):
    d.rectangle([x, SHORE - 3, x + 12, SHORE - 1], fill=c)
# the pier, out from the sand on the right, toward us a little
for i in range(24):
    x = 470 + i * 5
    y = SHORE - 4 + i * 0.9
    d.rectangle([x, round(y) - 2, x + 5, round(y)], fill=(140, 110, 80))
    d.line([(x + 2, round(y)), (x + 2, round(y) + 5)], fill=(90, 70, 55))
# the sea
for y in range(SHORE, H):
    t = (y - SHORE) / (H - SHORE)
    d.line([(0, y), (W, y)], fill=lerp((159, 210, 240), (90, 168, 230), min(1, t * 1.6)))
for i in range(900):
    y = rnd.randint(SHORE + 2, H - 1)
    t = (y - SHORE) / (H - SHORE)
    x = rnd.randint(0, W)
    d.line([(x, y), (x + 1 + int(6 * t), y)], fill=(225, 245, 255))
# the swimmers: skin, a blue cap with a white pompom; the water line across them
SKIN, CAP = (235, 170, 140), (40, 110, 190)
def swimmer(x, water, above, arms=False, splash=False):
    head = water - above
    d.rectangle([x - 4, head + 7, x + 4, water], fill=SKIN)          # shoulders, chest
    d.ellipse([x - 3, head, x + 3, head + 7], fill=SKIN)              # head
    d.chord([x - 4, head - 2, x + 4, head + 5], 180, 360, fill=CAP)   # the cap
    d.rectangle([x - 4, head + 1, x + 4, head + 2], fill=(30, 85, 160))
    d.ellipse([x - 1, head - 4, x + 1, head - 2], fill=(250, 250, 250))
    if arms:
        d.line([(x - 4, head + 9), (x - 6, head - 4)], fill=SKIN, width=2)
        d.line([(x + 4, head + 9), (x + 6, head - 4)], fill=SKIN, width=2)
    if splash:
        for k in range(7):
            d.point((x + rnd.randint(-9, 9), water - rnd.randint(1, 7)), fill=(255, 255, 255))
    d.line([(x - 7, water), (x + 7, water)], fill=(240, 250, 255))
pass  # swimmer(212, 184, 22, arms=True)
pass  # swimmer(268, 190, 22, arms=True)
pass  # swimmer(318, 180, 10)
pass  # swimmer(362, 194, 9)
pass  # swimmer(410, 186, 16, splash=True)
im.save(OUT / "D5-shore-flat.png")
# in the binoculars, centred, on black
view = im.crop((60, 25, 540, 295))
mask = Image.new("L", (480, 270), 0)
md = ImageDraw.Draw(mask)
R, D = 118, 96
for cx in (240 - D, 240 + D):
    for y in range(-R, R):
        hw = math.floor(math.sqrt(R * R - (y + 0.5) ** 2))
        md.rectangle([cx - hw, 135 + y, cx + hw - 1, 135 + y], fill=255)
out = Image.new("RGB", (480, 270))
out.paste(view.convert("RGB"), (0, 0), mask)
out.resize((960, 540), Image.NEAREST).save(OUT / "D5-shore-binoc.png")
print(OUT / "D5-shore-binoc.png")
