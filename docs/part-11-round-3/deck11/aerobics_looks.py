"""Three looks for the studio round the band, flat roughs by rule with stand-ins, nothing generated: aerobics-looks.png."""
import math
import aerobics_ideas as I
from aerobics_ideas import *
BAND = (232, 104, 48); L, RR = 33, 450; T = 12
src = now
def base(paint):
    im = src.copy(); w = Image.new("RGB", im.size); paint(ImageDraw.Draw(w), w)
    # the room's own shade at the top and the ends kept: a wall px of the picture over the plain wall's colour, times the new wall
    plain = (222, 230, 232); o = im.load(); n = w.load()
    for x in range(30, 450):
        for y in range(T, FL):
            k = min(1, src.getpixel((126, y))[0] / plain[0]); o[x, y] = tuple(round(c * k) for c in n[x, y])
    for box in ((82, 95, 120, FL), (351, 66, 384, FL), (392, 108, 407, FL), (36, 36, 76, 52), (364, 56, 376, 62)):
        c = src.crop(box); p = c.load(); q = o
        for x in range(c.width):
            for y in range(c.height):
                if sum(abs(a - b) for a, b in zip(p[x, y], src.getpixel((126, box[1] + y)))) > 24: q[box[0] + x, box[1] + y] = p[x, y]
    d = ImageDraw.Draw(im)
    for x in (196, 219): d.rectangle((x, 50, x + 2, FL - 1), fill=(150, 110, 74))
    for y in range(54, FL - 6, 9): d.line((198, y, 219, y), fill=(190, 146, 100), width=2)
    sh = (290, FL - 24, 336, FL - 1); d.rectangle((sh[0], sh[1], sh[2], sh[1] + 2), fill=(176, 130, 88)); d.rectangle((sh[0], FL - 12, sh[2], FL - 10), fill=(176, 130, 88)); d.rectangle((sh[0], sh[1], sh[0] + 2, FL - 1), fill=(140, 100, 70)); d.rectangle((sh[2] - 2, sh[1], sh[2], FL - 1), fill=(140, 100, 70))
    for bx, by in (((272, 130, 282, 140), FL - 25), ((299, 129, 313, 140), FL - 25), ((317, 130, 331, 140), FL - 25), ((284, 131, 296, 140), FL - 13), ((334, 129, 346, 140), FL - 13)):
        c = src.crop(bx); m = Image.new("L", c.size); m.putdata([255 if sum(abs(a - b) for a, b in zip(p, src.getpixel((126, 120)))) > 40 else 0 for p in c.getdata()]); g = m.getbbox()
        if g: c, m = c.crop(g), m.crop(g); X = {272: 294, 299: 306, 317: 321, 284: 298, 334: 320}[bx[0]]; im.paste(c, (X, by - c.height + 1), m)
    put(im, person("stepper_a", "board", 4), 166); put(im, person("stepper_b"), 262, flip=True); d.line([(208, FL - 22), (254, FL - 19)], fill=BAND, width=2); put(im, her_("stand"), 428, flip=True)
    return im
def mirrors(d, w):
    d.rectangle((0, 0, 480, FL), fill=(236, 214, 184)); d.rectangle((0, 92, 480, FL), fill=(206, 160, 112)); [d.line((x, 94, x, FL), fill=(190, 144, 98)) for x in range(30, 450, 12)]; d.rectangle((0, 90, 480, 92), fill=(150, 108, 74))
    for x in range(84, 346, 44):
        d.rectangle((x, 34, x + 40, 88), fill=(150, 108, 74)); d.rectangle((x + 2, 36, x + 38, 86), fill=(176, 208, 216))
        for k in (6, 12): d.line((x + 2 + k, 86, x + 2 + k + 24, 36 + 0), fill=(206, 228, 232), width=2 if k == 6 else 1)
    d.rectangle((84, 78, 344, 80), fill=(222, 178, 124)); [d.rectangle((x, 78, x + 1, 84), fill=(130, 120, 130)) for x in range(100, 345, 44)]
def eighties(d, w):
    d.rectangle((0, 0, 480, FL), fill=(244, 214, 188)); d.rectangle((0, 100, 480, FL), fill=(64, 142, 148))
    for k, c in enumerate(((232, 104, 88), (244, 176, 84), (250, 232, 200))):
        pts = [(x, 92 - 5 * k - 26 / (1 + math.exp(-(x - 250) / 16))) for x in range(0, 481, 4)]; d.line(pts, fill=c, width=6)
    for x, c in ((132, (232, 104, 88)), (300, (64, 142, 148))):
        d.rectangle((x, 24, x + 26, 60), fill=(90, 70, 84)); d.rectangle((x + 2, 26, x + 24, 58), fill=(250, 236, 210)); d.ellipse((x + 10, 30, x + 15, 35), fill=c); d.line((x + 12, 36, x + 12, 46), fill=c, width=3); d.line((x + 5, 33, x + 12, 39, x + 20, 33), fill=c, width=2); d.line((x + 6, 55, x + 12, 46, x + 20, 53), fill=c, width=2)
    d.ellipse((226, 22, 246, 42), fill=(90, 70, 84)); d.ellipse((228, 24, 244, 40), fill=(252, 246, 232)); d.line((236, 32, 236, 27), fill=(90, 70, 84)); d.line((236, 32, 240, 34), fill=(90, 70, 84))
def sea(d, w):
    d.rectangle((0, 0, 480, FL), fill=(240, 218, 190)); d.rectangle((0, 100, 480, FL), fill=(206, 160, 112)); [d.line((x, 102, x, FL), fill=(190, 144, 98)) for x in range(30, 450, 12)]; d.rectangle((0, 98, 480, 100), fill=(150, 108, 74))
    for x in range(84, 340, 64):
        d.rectangle((x, 28, x + 60, 94), fill=(250, 246, 238)); d.rectangle((x + 3, 31, x + 57, 91), fill=(150, 208, 240)); d.rectangle((x + 3, 66, x + 57, 91), fill=(88, 150, 196)); d.rectangle((x + 3, 63, x + 57, 66), fill=(112, 140, 130)); d.rectangle((x + 29, 31, x + 31, 91), fill=(250, 246, 238))
A = [I.one(base(f), t) for f, t in ((mirrors, "11EH: mirrors and a barre over honey wood"), (eighties, "11EI: eighties colours, two posters and a clock"), (sea, "11EJ: big windows on the sea"))]
o = Image.new("RGB", (1260, 420 * 3 + 12)); [o.paste(i, (0, k * 426)) for k, i in enumerate(A)]; o.save(H / "aerobics-looks.png")
