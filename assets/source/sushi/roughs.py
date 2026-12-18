"""The Sushi Bar (deck 12, 174 to 182 m) drawn flat by rule at the game's size, for the user's choice, then for PixelLab to redraw in place. 384 x 128 px, the ceiling to the floor.
    ship (12BE, **the user's**): the ship's own (public gallery, reference/asian-12/, not in the repository): the striped counter and canopy, dark panels, yellow stools, the window's round table.
    timber (12BF): a timber bar: plaster and posts, a round moon window, a lit shelf, the galley's split curtain.
The chef stands at x 192 behind the counter (its top 40 px up), the diners at its ends, Bumbot's picture's middle at x 290, 66 px up."""
from PIL import Image, ImageDraw
W, H = 384, 128
R = lambda d, a, y0, b, y1, c: d.rectangle((a, y0, b, y1), fill=c)
INK, SLATE, SLATEL, SLATED = (30, 32, 42), (74, 78, 94), (92, 97, 114), (56, 59, 73)
CREAM, CREAMD, BLUSH, BLUSHL = (232, 222, 200), (204, 190, 166), (206, 166, 146), (226, 192, 172)
YEL, YELD, GLASS, GLASSL, GLASSD = (244, 206, 60), (204, 152, 40), (143, 204, 242), (206, 232, 238), (112, 150, 160)
WOOD, WOODL, WOODD = (164, 112, 72), (196, 146, 98), (120, 78, 52)
PINE, PINEL, PINED, PLAST, PLASTD = (206, 164, 112), (228, 192, 142), (160, 118, 78), (238, 230, 212), (216, 206, 186)
CEIL, CEILD, GLOW, WARM, NAVY, NAVYL, NAVYD = (236, 234, 226), (204, 202, 196), (255, 240, 190), (250, 214, 140), (48, 62, 104), (70, 88, 136), (34, 44, 78)
RED, GRN, GRND, ORG, STEEL, STEELL = (196, 62, 56), (98, 148, 96), (64, 108, 76), (240, 140, 84), (150, 158, 168), (200, 206, 212)
L = {"S": ["01110", "10001", "10000", "01110", "00001", "10001", "01110"], "U": ["10001"] * 6 + ["01110"], "H": ["10001"] * 3 + ["11111"] + ["10001"] * 3, "I": ["1"] * 7}
def word(d, x, y, t, c, s=2, gap=2):
    for ch in t:
        g = L[ch]
        for j, r in enumerate(g):
            for i, v in enumerate(r):
                if v == "1": R(d, x + i * s, y + j * s, x + i * s + s - 1, y + j * s + s - 1, c)
        x += (len(g[0]) + gap) * s
    return x
def ceil(d): R(d, 0, 0, W, 8, CEIL); R(d, 0, 8, W, 9, CEILD)
def case(d, a, b):
    """The glass case on the counter (rows 88 to 97, its top 40 px over the floor as now, so that the chef's hands clear it): the fish on ice."""
    R(d, a, 88, b, 97, GLASSL); R(d, a, 88, b, 88, (240, 248, 248)); R(d, a, 89, a, 97, GLASSD); R(d, b, 89, b, 97, GLASSD); R(d, a + 1, 96, b - 1, 97, CEIL)
    for k, x in enumerate(range(a + 4, b - 7, 9)): R(d, x, 93, x + 6, 95, (ORG, RED, (250, 226, 214), GRN)[k % 4]); R(d, x + 1, 93, x + 5, 93, ((250, 176, 128), (224, 104, 92), (255, 246, 240), (140, 186, 128))[k % 4])
def stool(d, x, c, cd, leg, back=0):
    """A high stool in strict profile: its seat 24 px up, a low back on `back`'s side."""
    R(d, x - 8, 103, x + 8, 105, c); R(d, x - 8, 105, x + 8, 105, cd); R(d, x - 7, 106, x - 6, 127, leg); R(d, x + 6, 106, x + 7, 127, leg); R(d, x - 6, 118, x + 6, 118, leg)
    if back: q = x + back * 8; R(d, min(q, q + back), 96, max(q, q + back), 104, c)
def ship(sign=True):
    im = Image.new("RGB", (W, H), SLATE); d = ImageDraw.Draw(im); ceil(d)
    for x in (0, 106, 314, 362): R(d, x, 10, x, 127, SLATED); R(d, x + 1, 10, x + 1, 127, SLATEL)
    R(d, 0, 10, W, 12, SLATED); R(d, 0, 120, W, 127, INK); R(d, 0, 119, W, 119, SLATEL)
    # the windows, to the floor nearly, the live sea in them; the round table and its two chairs before them
    R(d, 10, 22, 102, 112, INK); [R(d, x, 25, x + 26, 109, GLASS) for x in (13, 43, 73)]; R(d, 10, 84, 102, 85, CEILD)
    R(d, 44, 100, 68, 102, INK); R(d, 44, 100, 68, 100, SLATEL); d.polygon([(53, 103), (59, 103), (63, 127), (49, 127)], fill=INK); R(d, 50, 98, 54, 99, RED); R(d, 58, 96, 60, 99, CEIL)
    for x, s in ((31, 1), (81, -1)): R(d, x - 8, 108, x + 8, 110, INK); R(d, x - s * 9 - 1, 92, x - s * 9 + 1, 110, INK); [d.line((x + k * 5, 110, x + k * 8, 127), fill=WOOD, width=2) for k in (-1, 1)]
    # the bar's back: a lit shelf of bowls and bottles, the galley's door with its porthole
    R(d, 126, 34, 258, 98, SLATED)
    for y in (52, 68): R(d, 136, y, 218, y + 1, WOODL); R(d, 136, y + 2, 218, y + 2, WOODD)
    for k, x in enumerate(range(140, 214, 9)):
        R(d, x, 46, x + 5, 51, (CREAM, RED, GLASSD)[k % 3]); R(d, x + 1, 46, x + 4, 46, CEIL)
        if k % 4 != 1: R(d, x + 1, 58, x + 4, 67, ((86, 130, 98), CREAM, (70, 88, 136))[k % 3]); R(d, x + 2, 55, x + 3, 58, CEILD)
    R(d, 226, 38, 252, 98, INK); R(d, 228, 40, 250, 98, SLATE); d.ellipse((233, 46, 245, 58), fill=STEELL); d.ellipse((235, 48, 243, 56), fill=WARM)
    # the canopy, striped, its downlights; the name lit on its dark fascia
    R(d, 120, 10, 264, 35, INK); [R(d, 120, y, 264, y + 1, CREAM) for y in (11, 15, 30)]; sign and word(d, 168, 18, "SUSHI", (250, 250, 255), 1, 3)
    for x in range(130, 260, 18): R(d, x, 35, x + 4, 36, GLOW)
    # the counter: a black stone top, cream stripes on black, a kick
    R(d, 132, 98, 252, 127, INK); R(d, 129, 98, 255, 100, INK); R(d, 129, 98, 255, 98, SLATEL); [R(d, 132, y, 252, y + 1, CREAM) for y in range(103, 121, 5)]; case(d, 160, 224)
    for x in (140, 238): R(d, x, 94, x + 8, 97, RED); R(d, x, 94, x + 8, 94, ORG)
    # Bumbot's picture on a blush panel with its copper lamp; the slatted screen at the end
    R(d, 272, 13, 308, 118, BLUSH); R(d, 272, 13, 272, 118, BLUSHL); R(d, 288, 20, 292, 24, INK); d.polygon([(288, 24), (292, 24), (297, 32), (283, 32)], fill=(190, 108, 70)); R(d, 285, 33, 295, 33, GLOW)
    R(d, 320, 13, 356, 127, WOODD); [R(d, x, 15, x + 3, 125, WOOD) for x in range(322, 355, 6)]; [R(d, x, 15, x, 125, WOODL) for x in range(322, 355, 6)]; R(d, 320, 66, 356, 69, WOODD)
    stool(d, 118, YEL, YELD, INK, -1); stool(d, 268, YEL, YELD, INK, 1); return im
def timber():
    im = Image.new("RGB", (W, H), PLAST); d = ImageDraw.Draw(im); ceil(d)
    R(d, 0, 10, W, 14, PINED); R(d, 0, 11, W, 12, PINE); R(d, 0, 92, W, 127, PINE); R(d, 0, 92, W, 93, PINED); [R(d, x, 94, x, 121, PINED) for x in range(6, W, 8)]; R(d, 0, 122, W, 127, PINED)
    for x in (4, 118, 262, 318, 374): R(d, x, 14, x + 5, 127, PINED); R(d, x + 1, 14, x + 3, 127, WOOD); R(d, x + 1, 14, x + 1, 127, WOODL)
    # the moon window: the live sea, a pine branch by it; a low chest with the bonsai
    d.ellipse((26, 26, 98, 98), fill=WOODD); d.ellipse((29, 29, 95, 95), fill=WOODL); d.ellipse((31, 31, 93, 93), fill=GLASS); R(d, 31, 62, 93, 62, WOOD); R(d, 61, 31, 62, 93, WOOD)
    R(d, 38, 108, 86, 127, WOODD); R(d, 36, 106, 88, 108, WOOD); R(d, 36, 106, 88, 106, WOODL); R(d, 61, 110, 62, 126, PINED)
    R(d, 54, 101, 72, 105, NAVY); R(d, 61, 92, 63, 101, WOODD); [d.ellipse(e, fill=GRN) for e in ((46, 86, 62, 93), (58, 79, 74, 87), (66, 88, 80, 94))]; [R(d, a, y, b, y, GRND) for a, y, b in ((49, 93, 60), (61, 87, 72), (69, 94, 78))]
    # the bar's back: shelves of bottles, lit from under; the galley behind its navy split curtain
    R(d, 126, 30, 214, 98, WOODD)
    for y in (46, 64): R(d, 128, y, 212, y + 1, PINEL); R(d, 128, y + 2, 212, y + 2, WARM)
    for k, x in enumerate(range(131, 208, 8)): R(d, x, 37, x + 4, 45, (CREAM, GRN, NAVYL, (232, 226, 214), RED)[k % 5]); R(d, x + 1, 34, x + 3, 37, CEILD); R(d, x, 57, x + 5, 63, (PLAST, NAVYL, RED)[k % 3]); R(d, x, 57, x + 5, 57, CEIL)
    R(d, 218, 30, 258, 98, INK); R(d, 216, 28, 260, 30, WOOD)
    for x in range(219, 256, 10): R(d, x, 31, x + 8, 60, NAVY); R(d, x, 31, x, 60, NAVYL); R(d, x + 8, 31, x + 8, 60, NAVYD)
    d.ellipse((229, 38, 247, 54), outline=CEIL, width=2)
    # paper lanterns along a beam; the name on a hung board
    for x in (134, 250): R(d, x, 14, x, 17, INK); R(d, x - 6, 18, x + 6, 32, (238, 120, 84)); R(d, x - 4, 20, x + 4, 30, WARM); R(d, x - 4, 17, x + 4, 17, INK); R(d, x - 4, 33, x + 4, 33, INK); [R(d, x - 6, y, x + 6, y, (204, 88, 66)) for y in (22, 27)]
    for x in (170, 214): R(d, x, 14, x, 17, INK)
    R(d, 160, 17, 224, 34, WOODD); R(d, 161, 18, 223, 33, (84, 54, 42)); word(d, 169, 22, "SUSHI", PLAST, 1, 4); R(d, 169, 22 + 8, 215, 30, RED)
    # the counter: pale wood, a thick top, upright slats
    R(d, 132, 98, 252, 127, PINE); [R(d, x, 104, x + 1, 121, PINED) for x in range(135, 251, 6)]; [R(d, x + 2, 104, x + 2, 121, PINEL) for x in range(135, 251, 6)]; R(d, 128, 98, 256, 101, PINEL); R(d, 128, 102, 256, 103, PINED); R(d, 132, 122, 252, 127, WOODD); case(d, 160, 224)
    for x in (140, 238): R(d, x, 94, x + 8, 97, NAVY); R(d, x, 94, x + 8, 94, NAVYL)
    stool(d, 118, NAVY, NAVYD, WOODD); stool(d, 268, NAVY, NAVYD, WOODD)
    # a paper screen, lit, at the end
    R(d, 328, 26, 370, 121, WOODD); [R(d, x, y, x + 10, y + 13, (252, 244, 220)) for x in (330, 343, 356) for y in range(28, 118, 15)]; return im
if __name__ == "__main__":
    from pathlib import Path
    O = Path(__file__).resolve().parent
    for n, f in (("ship", ship), ("timber", timber)): f().save(O / f"rough-{n}.png")
    r = ship(False); r.crop((107, 0, 363, 128)).save(O / "send-bar.png")                 # the bar, the picture's panel, the screen
    o = Image.new("RGB", (128, 128)); o.paste(r.crop((0, 0, 107, 128)), (0, 0)); o.paste(r.crop((363, 0, 384, 128)), (107, 0)); o.save(O / "send-window.png")   # the window's end and the aft end side by side
