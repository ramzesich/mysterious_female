# The two lifts as flat roughs: the pier with its two glass tubes on deck 5 (floor to the slab over it), one deck of the
# pier above that with its two open channels (it repeats up the atrium), and a glass car on green.
from PIL import Image, ImageDraw
BURL, BURL_HI, BURL_DK = (158, 69, 57), (190, 92, 60), (110, 39, 39)
BLACK, RAILC, CHROME, CHROME_HI, CHROME_DK = (22, 24, 30), (62, 66, 78), (170, 180, 190), (230, 236, 240), (98, 106, 120)
BRASS, GLASS, GLASS_HI = (217, 164, 59), (120, 170, 196), (214, 236, 246)
GREEN = (0, 255, 0)
W = 160
def pier(d, h):
    d.rectangle([0, 0, W - 1, h - 1], fill=BURL)
    for x0, x1 in ((0, 20), (64, 96), (140, 160)):                    # the burl piers, a lit side each
        d.rectangle([x0 + 2, 0, x0 + 5, h - 1], fill=BURL_HI)
        d.line([x1 - 1, 0, x1 - 1, h - 1], fill=BURL_DK)
    for cx in (42, 118):                                              # a black channel, two guide rails in it
        d.rectangle([cx - 21, 0, cx + 21, h - 1], fill=BLACK)
        for rx in (cx - 14, cx + 13): d.rectangle([rx, 0, rx + 1, h - 1], fill=RAILC)
        d.line([cx - 22, 0, cx - 22, h - 1], fill=BRASS); d.line([cx + 22, 0, cx + 22, h - 1], fill=BRASS)
def upper():
    im = Image.new("RGB", (W, 144), BURL); d = ImageDraw.Draw(im)
    pier(d, 144)
    for y in (0, 72):                                                 # the panels' brass seams, one on the module's joint
        for x0, x1 in ((0, 20), (64, 96), (140, 160)): d.line([x0, y, x1 - 1, y], fill=BRASS)
    for cx in (42, 118):
        for y in (36, 108): d.rectangle([cx - 21, y, cx + 21, y + 1], fill=RAILC)   # a cross-brace in the channel
    return im
def lower():
    h = 128
    im = Image.new("RGB", (W, h), BURL); d = ImageDraw.Draw(im)
    pier(d, h)
    for y in (0, 64):
        for x0, x1 in ((0, 20), (64, 96), (140, 160)): d.line([x0, y, x1 - 1, y], fill=BRASS)
    for cx in (42, 118):                                              # a glass tube in front of each channel
        over = Image.new("RGBA", (W, h)); o = ImageDraw.Draw(over)
        o.rectangle([cx - 36, 0, cx + 36, h - 1], fill=(150, 205, 235, 60))
        o.rectangle([cx - 30, 0, cx - 27, h - 1], fill=(255, 255, 255, 110))
        o.rectangle([cx + 22, 0, cx + 23, h - 1], fill=(255, 255, 255, 70))
        im.paste(Image.alpha_composite(im.convert("RGBA"), over).convert("RGB"))
        d = ImageDraw.Draw(im)
        for ex in (cx - 36, cx + 36): d.line([ex, 0, ex, h - 1], fill=GLASS_HI)
        d.rectangle([cx - 37, h - 6, cx + 37, h - 1], fill=CHROME); d.line([cx - 37, h - 6, cx + 37, h - 6], fill=CHROME_HI); d.line([cx - 37, h - 1, cx + 37, h - 1], fill=CHROME_DK)
        d.rectangle([cx - 37, 0, cx + 37, 3], fill=CHROME); d.line([cx - 37, 3, cx + 37, 3], fill=CHROME_DK)
        d.rectangle([cx - 36, 62, cx + 36, 63], fill=CHROME)
    return im
def car():
    w, h = 64, 96
    im = Image.new("RGB", (w, h), GREEN); d = ImageDraw.Draw(im)
    x0, x1, top, bot = 4, 59, 8, 87                                   # a cabin 56 wide, 80 tall, its floor at row 87
    d.rounded_rectangle([x0, top - 6, x1, top + 4], radius=5, fill=CHROME)          # its roof cap
    d.line([x0 + 4, top - 5, x1 - 4, top - 5], fill=CHROME_HI)
    d.rectangle([x0, top + 4, x1, bot - 6], fill=GLASS)                              # the glass
    d.rectangle([x0 + 5, top + 8, x0 + 8, bot - 12], fill=GLASS_HI)
    d.rectangle([x1 - 12, top + 8, x1 - 11, bot - 30], fill=GLASS_HI)
    for ex in (x0, x1 - 1): d.rectangle([ex, top + 4, ex + 1, bot - 6], fill=CHROME)  # its corner posts
    d.rectangle([x0 + 2, bot - 36, x1 - 2, bot - 35], fill=BRASS)                    # a brass handrail inside
    d.rounded_rectangle([x0, bot - 6, x1, bot + 6], radius=5, fill=CHROME)          # its floor and rounded underside
    d.line([x0, bot - 6, x1, bot - 6], fill=CHROME_HI); d.rectangle([x0 + 6, bot + 4, x1 - 6, bot + 6], fill=CHROME_DK)
    for lx in (x0 + 14, x1 - 14): d.rectangle([lx - 1, top + 5, lx + 1, top + 6], fill=(255, 240, 190))  # ceiling lights
    return im
u, l, c = upper(), lower(), car()
u.save("art/rough-pier-upper.png"); l.save("art/rough-pier-lower.png"); c.save("art/rough-car.png")
S = Image.new("RGB", (160 * 4 * 2 + 64 * 4 + 24, 144 * 4), (40, 40, 40))
S.paste(l.resize((640, 512), Image.NEAREST), (0, 0)); S.paste(u.resize((640, 576), Image.NEAREST), (652, 0)); S.paste(c.resize((256, 384), Image.NEAREST), (1304, 0))
S.save("art/rough-lifts-4x.png")
print("ok")
