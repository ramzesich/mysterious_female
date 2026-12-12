"""The flat roughs PixelLab redrew into the atrium's walls (README.md beside this has the jobs): run it in a scratch
folder; it writes rough-a/b/c.png (the first round's three looks, 240 x 128: `wall-cream.png` is c, `tries/burl.png` a,
`tries/windows-first.png` b) and rough2-windows/fluted/counter.png (the second round: `windows.png`,
`guest-services-wall.png`, `guest-services-counter.png`). One deck's wall: the ceiling at row 0, the floor line under
row 127."""


def first_round():
    # Flat roughs of the atrium's back wall, three looks, 240 x 128 (one deck's wall: ceiling at row 0, the floor line under row 127).
    from PIL import Image, ImageDraw
    W, H = 240, 128
    BURL, BURL_D, BURL_L = (150, 58, 23), (112, 40, 18), (182, 90, 34)
    BRASS, BRASS_L = (217, 164, 59), (246, 214, 120)
    CREAM, CREAM_D = (241, 232, 207), (214, 200, 168)
    WHITE, SEAM, SHADE = (250, 247, 240), (176, 170, 158), (205, 198, 184)
    GOLD, GOLD_L, GOLD_D = (205, 180, 120), (236, 220, 170), (160, 132, 78)
    DRAPE, DRAPE_D, DRAPE_L = (156, 148, 134), (120, 113, 102), (188, 181, 168)
    SKY, SKY_L, SEA, SEA_D = (176, 216, 240), (214, 236, 248), (58, 112, 164), (40, 84, 136)
    SKIRT = (72, 38, 26)
    GLOW = (251, 185, 84)

    def cornice(d):
        d.rectangle([0, 0, W - 1, 1], fill=CREAM_D)
        d.rectangle([0, 2, W - 1, 3], fill=GLOW)
        d.rectangle([0, 4, W - 1, 5], fill=(253, 222, 160))
        d.rectangle([0, 6, W - 1, 8], fill=WHITE)
        d.rectangle([0, 9, W - 1, 9], fill=SHADE)
        d.rectangle([0, 10, W - 1, 11], fill=WHITE)

    def skirting(d, y=120):
        d.rectangle([0, y, W - 1, H - 1], fill=SKIRT)
        d.rectangle([0, y, W - 1, y], fill=BRASS)

    def column(d, x=6, w=28):
        d.rectangle([x, 12, x + w - 1, H - 1], fill=BURL)
        d.rectangle([x, 12, x + 3, H - 1], fill=BURL_D)
        d.rectangle([x + w - 5, 12, x + w - 1, H - 1], fill=BURL_D)
        d.rectangle([x + 8, 12, x + 11, H - 1], fill=BURL_L)
        # a narrow collar under the cornice, the wide champagne band at the foot, a base ring
        for y0, y1 in ((12, 15), (98, 121)):
            d.rectangle([x - 1, y0, x + w, y1], fill=GOLD)
            d.rectangle([x - 1, y0, x + 3, y1], fill=GOLD_D)
            d.rectangle([x + w - 4, y0, x + w, y1], fill=GOLD_D)
            d.rectangle([x + 8, y0, x + 12, y1], fill=GOLD_L)
            d.line([x - 1, y0, x + w, y0], fill=GOLD_D)
            d.line([x - 1, y1, x + w, y1], fill=GOLD_D)
        d.rectangle([x - 2, 124, x + w + 1, H - 1], fill=BURL_D)

    def band(d, y0=12, y1=33, step=48, x0=40):
        d.rectangle([0, y0, W - 1, y1], fill=WHITE)
        for x in range(x0 % step, W, step):
            d.line([x, y0, x, y1], fill=SEAM)
        d.line([0, y1 + 1, W - 1, y1 + 1], fill=SHADE)
        d.line([0, y1 + 2, W - 1, y1 + 2], fill=WHITE)
        d.line([0, y1 + 3, W - 1, y1 + 3], fill=SEAM)

    def look_a():
        im = Image.new("RGB", (W, H), BURL); d = ImageDraw.Draw(im)
        cornice(d)
        for x in range(40 % 64, W, 64):
            d.line([x, 12, x, 119], fill=BRASS)
        d.line([0, 66, W - 1, 66], fill=BRASS)
        d.line([0, 12, W - 1, 12], fill=BURL_D)
        skirting(d); column(d)
        return im

    def look_b():
        im = Image.new("RGB", (W, H), CREAM); d = ImageDraw.Draw(im)
        cornice(d); band(d)
        d.rectangle([0, 112, W - 1, 119], fill=WHITE)      # the sill and the low wall under the windows
        d.line([0, 112, W - 1, 112], fill=SHADE)
        for p in range(40 - 96, W, 96):                     # a bay: a burl pilaster, then two tall lights with drapes
            a, b = p + 12, p + 96
            for x0, x1 in ((a, a + 40), (a + 44, b)):
                d.rectangle([x0, 37, x1 - 1, 111], fill=SKY)
                d.rectangle([x0, 37, x1 - 1, 52], fill=SKY_L)
                d.rectangle([x0, 82, x1 - 1, 111], fill=SEA)
                d.rectangle([x0, 96, x1 - 1, 111], fill=SEA_D)
                d.rectangle([x0, 37, x1 - 1, 111], outline=WHITE)
            d.rectangle([a + 40, 37, a + 43, 111], fill=WHITE)
            for x0, x1 in ((a + 1, a + 9), (b - 10, b - 2)):  # the drapes, gathered at each side
                d.rectangle([x0, 38, x1, 111], fill=DRAPE)
                for x in range(x0, x1 + 1, 3):
                    d.line([x, 38, x, 111], fill=DRAPE_D)
                d.line([x0 + 1, 38, x0 + 1, 111], fill=DRAPE_L)
            d.rectangle([p, 12, p + 11, 119], fill=BURL)
            d.line([p, 12, p, 119], fill=BURL_D); d.line([p + 11, 12, p + 11, 119], fill=BURL_D)
            d.line([p + 5, 12, p + 5, 119], fill=BRASS)
        skirting(d); column(d)
        return im

    def look_c():
        im = Image.new("RGB", (W, H), CREAM); d = ImageDraw.Draw(im)
        cornice(d); band(d)
        for p in range(88 - 96 * 2, W, 96):                 # large raised panels, a dado rail
            d.rectangle([p + 6, 44, p + 89, 92], outline=CREAM_D)
            d.rectangle([p + 7, 45, p + 88, 91], outline=WHITE)
            d.rectangle([p + 6, 102, p + 89, 114], outline=CREAM_D)
            d.rectangle([p + 7, 103, p + 88, 113], outline=WHITE)
        d.line([0, 97, W - 1, 97], fill=BRASS)
        d.line([0, 98, W - 1, 98], fill=CREAM_D)
        skirting(d); column(d)
        return im

    for name, im in (("a", look_a()), ("b", look_b()), ("c", look_c())):
        im.save(f"rough-{name}.png")
        im.resize((W * 3, H * 3), Image.NEAREST).save(f"rough-{name}-3x.png")
    sheet = Image.new("RGB", (W * 3, H * 3 * 3 + 20), "white")
    for i, n in enumerate("abc"):
        sheet.paste(Image.open(f"rough-{n}-3x.png"), (0, i * (H * 3 + 10)))
    sheet.save("roughs-sheet.png")


def second_round():
    # Round 2 roughs: the window bay as on the ship (narrow panes, a crossbar, full drapes and sheers), Guest Services'
    # fluted wall with its small lights and a wall screen, and its counter (on green).
    from PIL import Image, ImageDraw
    H = 128
    BURL, BURL_D = (150, 58, 23), (112, 40, 18)
    BRASS = (217, 164, 59)
    CREAM, CREAM_D = (241, 232, 207), (214, 200, 168)
    WHITE, SEAM, SHADE = (250, 247, 240), (176, 170, 158), (205, 198, 184)
    DRAPE, DRAPE_D, DRAPE_L = (150, 142, 128), (112, 105, 95), (186, 178, 164)
    SHEER = (226, 236, 242)
    SKY, SKY_L, SEA, SEA_D = (176, 216, 240), (214, 236, 248), (58, 112, 164), (40, 84, 136)
    SKIRT = (72, 38, 26)
    GLOW = (251, 185, 84)

    def cornice(d, W):
        d.rectangle([0, 0, W - 1, 1], fill=CREAM_D)
        d.rectangle([0, 2, W - 1, 3], fill=GLOW)
        d.rectangle([0, 4, W - 1, 5], fill=(253, 222, 160))
        d.rectangle([0, 6, W - 1, 8], fill=WHITE)
        d.rectangle([0, 9, W - 1, 9], fill=SHADE)
        d.rectangle([0, 10, W - 1, 11], fill=WHITE)

    def window(d, x0, w):
        """A window from x0, w wide: jambs, three panes, a crossbar, drapes and sheers at both sides."""
        x1 = x0 + w - 1
        d.rectangle([x0, 37, x1, 111], fill=WHITE)
        gx0, gx1 = x0 + 2, x1 - 2
        d.rectangle([gx0, 39, gx1, 111], fill=SKY)
        d.rectangle([gx0, 39, gx1, 54], fill=SKY_L)
        d.rectangle([gx0, 84, gx1, 111], fill=SEA)
        d.rectangle([gx0, 98, gx1, 111], fill=SEA_D)
        inner = gx1 - gx0 + 1
        p = (inner - 6) // 3
        for m in (gx0 + p, gx1 - p - 2):
            d.rectangle([m, 39, m + 2, 111], fill=WHITE)
        d.rectangle([gx0, 55, gx1, 56], fill=WHITE)
        for a, b, s0, s1 in ((gx0, gx0 + 11, gx0 + 12, gx0 + 17), (gx1 - 11, gx1, gx1 - 17, gx1 - 12)):
            d.rectangle([s0, 39, s1, 111], fill=SHEER)
            d.rectangle([a, 38, b, 111], fill=DRAPE)
            for x in range(a + 1, b + 1, 3):
                d.line([x, 38, x, 111], fill=DRAPE_D)
            for x in range(a + 2, b + 1, 6):
                d.line([x, 38, x, 111], fill=DRAPE_L)

    def windows():
        W = 240
        im = Image.new("RGB", (W, H), CREAM); d = ImageDraw.Draw(im)
        cornice(d, W)
        d.rectangle([0, 12, W - 1, 33], fill=WHITE)
        for x in range(40 % 48, W, 48): d.line([x, 12, x, 33], fill=SEAM)
        d.line([0, 34, W - 1, 34], fill=SHADE); d.line([0, 35, W - 1, 35], fill=WHITE); d.line([0, 36, W - 1, 36], fill=SEAM)
        d.rectangle([0, 112, W - 1, 119], fill=WHITE); d.line([0, 112, W - 1, 112], fill=SHADE)
        for x0 in (-64, 32, 128, 224): window(d, x0, 84)
        for p in (20, 116, 212):
            d.rectangle([p, 12, p + 11, 119], fill=BURL)
            d.line([p, 12, p, 119], fill=BURL_D); d.line([p + 11, 12, p + 11, 119], fill=BURL_D)
            d.line([p + 5, 12, p + 5, 119], fill=BRASS)
        d.rectangle([0, 120, W - 1, H - 1], fill=SKIRT); d.line([0, 120, W - 1, 120], fill=BRASS)
        return im

    TAUPE, TAUPE_L, TAUPE_D = (86, 74, 68), (128, 114, 104), (62, 52, 50)
    def fluted():
        W = 208
        im = Image.new("RGB", (W, H), TAUPE); d = ImageDraw.Draw(im)
        cornice(d, W)
        d.rectangle([0, 12, W - 1, 13], fill=TAUPE_D)
        ends = [62, 96, 74, 104, 54, 88, 66, 100, 58, 92, 72, 104, 60]
        for i, x in enumerate(range(4, W - 6, 16)):
            e = ends[i % len(ends)]
            d.ellipse([x - 5, e + 1, x + 10, e + 22], fill=(150, 124, 100))       # the small light's pool on the wall
            d.ellipse([x - 2, e + 1, x + 7, e + 12], fill=(232, 190, 128))
            d.rectangle([x, 14, x + 5, e], fill=TAUPE_L)
            d.line([x, 14, x, e], fill=(146, 132, 120)); d.line([x + 5, 14, x + 5, e], fill=TAUPE_D)
            d.rectangle([x + 1, e, x + 4, e + 1], fill=(255, 236, 180))
        # a wall screen in a dark frame
        d.rectangle([150, 42, 181, 63], fill=(34, 30, 36)); d.rectangle([152, 44, 179, 61], fill=(58, 110, 200))
        d.rectangle([154, 47, 170, 49], fill=(200, 226, 250)); d.rectangle([154, 52, 176, 53], fill=(140, 190, 240))
        d.rectangle([0, 122, W - 1, H - 1], fill=TAUPE_D)
        return im

    GREEN = (0, 200, 60)
    def counter():
        W, Hc = 128, 56
        im = Image.new("RGB", (W, Hc), GREEN); d = ImageDraw.Draw(im)
        x0, x1, top, bot = 12, 115, 17, Hc - 1                    # 104 wide, 38 tall to its top's upper edge
        d.rectangle([x0, top + 5, x1, bot], fill=(146, 136, 126))
        for x in range(x0 + 3, x1, 6):
            d.line([x, top + 6, x, bot - 4], fill=(112, 102, 96))
            d.line([x + 1, top + 6, x + 1, bot - 4], fill=(172, 162, 150))
        d.rectangle([x0, bot - 3, x1, bot], fill=(52, 44, 44))
        d.rectangle([x0 - 2, top, x1 + 2, top + 2], fill=(30, 28, 34))
        d.line([x0 - 2, top, x1 + 2, top], fill=(92, 90, 100))
        d.rectangle([x0 - 1, top + 3, x1 + 1, top + 4], fill=BRASS)
        for mx in (26, 84):                                        # two monitors seen from the side of the staff
            d.rectangle([mx, top - 12, mx + 15, top - 3], fill=(30, 28, 34))
            d.rectangle([mx + 1, top - 11, mx + 14, top - 4], fill=(48, 46, 58))
            d.rectangle([mx + 6, top - 3, mx + 9, top - 1], fill=(30, 28, 34))
        d.rectangle([60, top - 8, 68, top - 1], fill=(236, 236, 230))   # a small card holder
        d.line([61, top - 6, 67, top - 6], fill=(90, 110, 160)); d.line([61, top - 4, 66, top - 4], fill=(150, 150, 150))
        return im

    for name, im in (("windows", windows()), ("fluted", fluted()), ("counter", counter())):
        im.save(f"rough2-{name}.png")
    sheet = Image.new("RGB", (240 * 3, (128 + 128 + 56) * 3 + 40), "white"); y = 0
    for n in ("windows", "fluted", "counter"):
        im = Image.open(f"rough2-{n}.png"); sheet.paste(im.resize((im.width * 3, im.height * 3), Image.NEAREST), (0, y)); y += im.height * 3 + 20
    sheet.save("roughs2-sheet.png")


first_round()
second_round()
