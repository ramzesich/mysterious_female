"""The aerobics studio's roughs (11EJ), at the game's size, for edit_image_pro_flash: `in_bay` (the whole windowed wall, 256 x 128, its left edge 57 px aft of the
room's, the panes flat blue for the live sea), `in_shelf` (the low shelf), `in_man` (the step class's man alone, his feet on row 66)."""
from pathlib import Path
from PIL import Image, ImageDraw
H = Path(__file__).resolve().parent; R = H.parents[2]; T = H / "tries"
GLASS = (140, 202, 240); WIN = (3, 59, 147, 203); BARS = 115
im = Image.new("RGB", (256, 128), (240, 218, 190)); d = ImageDraw.Draw(im)
d.rectangle((0, 0, 255, 5), fill=(250, 240, 222)); d.line((0, 6, 255, 6), fill=(196, 156, 116))
d.rectangle((0, 86, 255, 127), fill=(206, 160, 112)); d.rectangle((0, 84, 255, 87), fill=(158, 112, 74)); [d.line((x, 88, x, 123), fill=(184, 138, 94)) for x in range(1, 256, 12)]; d.rectangle((0, 124, 255, 127), fill=(158, 112, 74))
for x in WIN:
    d.rectangle((x, 14, x + 50, 80), fill=(250, 246, 238)); d.rectangle((x - 1, 79, x + 51, 82), fill=(232, 222, 206)); d.rectangle((x + 4, 18, x + 46, 76), fill=GLASS); d.rectangle((x + 24, 18, x + 26, 76), fill=(250, 246, 238))
for x in (BARS, BARS + 24): d.rectangle((x, 20, x + 2, 127), fill=(150, 104, 66))
for y in range(24, 122, 9): d.rectangle((BARS + 3, y, BARS + 23, y + 1), fill=(214, 168, 116)); d.line((BARS + 3, y + 2, BARS + 23, y + 2), fill=(140, 98, 66))
im.save(T / "in_bay.png")
s = Image.new("RGBA", (64, 40)); d = ImageDraw.Draw(s)
for y in (14, 27): d.rectangle((8, y, 55, y + 2), fill=(206, 160, 112)); d.line((8, y + 2, 55, y + 2), fill=(140, 98, 66))
for x in (8, 53): d.rectangle((x, 14, x + 2, 39), fill=(150, 104, 66))
d.ellipse((24, 2, 35, 13), fill=(196, 56, 52)); d.rectangle((13, 5, 17, 13), fill=(90, 176, 150)); d.rectangle((14, 3, 16, 5), fill=(240, 240, 240))
d.rectangle((41, 8, 43, 13), fill=(130, 140, 150)); d.rectangle((49, 8, 51, 13), fill=(130, 140, 150)); d.rectangle((44, 10, 48, 11), fill=(90, 96, 106))
d.ellipse((14, 18, 22, 26), fill=(140, 90, 170)); d.rectangle((18, 18, 32, 26), fill=(150, 100, 180)); d.ellipse((40, 19, 49, 26), fill=(62, 62, 74)); d.rectangle((42, 17, 47, 20), outline=(62, 62, 74))
s.save(T / "in_shelf.png")
m = Image.open(R / "assets/source/people/stepper_b/stand.png").convert("RGBA").crop((24, 1, 41, 62)); o = Image.new("RGBA", (80, 72)); o.alpha_composite(m, (24, 6)); o.save(T / "in_man.png")
sheet = Image.new("RGB", (256 * 4, 128 * 4 + 300), (222, 230, 232)); sheet.paste(im.resize((1024, 512), 0)); a = s.resize((448, 280), 0); sheet.paste(a, (0, 516), a); a = o.resize((320, 288), 0); sheet.paste(a, (520, 516), a); sheet.save(T / "look.png")
