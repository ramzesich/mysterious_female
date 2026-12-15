"""The Spinnaker Lounge's pieces drawn flat by rule at the game's size, for PixelLab to redraw in place (README.md).

The room: deck 12, 44 to 57.5 m, 648 px wide, 128 px from the ceiling to the floor. Three parts of its back, side by side:
`lounge` (its left edge at 12), `band` (268) and `bar` (524), each pillar at an end of `band`, so that the joins are at a
pillar's edge. The glass is one flat blue (GLASS): the game shows the live sea there. Plain white lamps on the bandstand's
bar: the game colours them. `counter` and `seats` stand in front, on transparency.

    python assets/source/spinnaker/roughs.py"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).parent
H = 128
GLASS = (140, 206, 244)
TOP, SILL = 18, 84                  # the windows' top (the ceiling's beam over it) and their sill
BEAM, BEAM_D, BEAM_L = (164, 92, 50), (116, 62, 36), (200, 126, 74)
CREAM, CREAM_D, CREAM_L = (232, 224, 204), (198, 186, 160), (248, 244, 232)
CHERRY, CHERRY_D, CHERRY_L = (148, 76, 40), (110, 52, 30), (182, 104, 60)
BLIND, BLIND_D, BLIND_L = (156, 116, 128), (124, 88, 102), (178, 138, 148)
BRASS, BRASS_D = (228, 176, 80), (150, 100, 44)
DARK = (46, 36, 42)
PARTS = {"lounge": (12, 256), "band": (268, 256), "bar": (524, 116)}


def ceiling(d, w, off):
    """Cream slats between wood beams, small lamps in them, a wood beam along the room's edge. `off`: the part's left edge."""
    d.rectangle((0, 0, w - 1, 13), fill=(218, 208, 190))
    for x in range(w):
        if (x + off) % 4 == 0:
            d.line((x, 0, x, 13), fill=(150, 134, 120))
        if (x + off) % 4 == 1:
            d.line((x, 0, x, 13), fill=(240, 232, 216))
    for x in range(-(off % 128) + 58, w + 8, 128):
        d.rectangle((x, 0, x + 5, 13), fill=BEAM), d.line((x, 0, x, 13), fill=BEAM_L), d.line((x + 5, 0, x + 5, 13), fill=BEAM_D)
    for x in range(-(off % 64) + 28, w + 8, 64):
        d.rectangle((x - 3, 9, x + 3, 11), fill=(120, 106, 98)), d.rectangle((x - 2, 9, x + 2, 10), fill=(255, 240, 186))
    d.rectangle((0, 13, w - 1, 17), fill=BEAM), d.line((0, 13, w, 13), fill=BEAM_L), d.line((0, 17, w, 17), fill=BEAM_D)


def windows(im, a, b, drop, step=46, lean=28):
    """Tall leaning panes in white frames between a and b; mauve blinds let down `drop` (a list, pane by pane) of the way."""
    lay = Image.new("RGB", im.size, GLASS)
    d = ImageDraw.Draw(lay)
    xs = list(range(a - lean - step, b + step, step))
    slant = lambda x, y: x + lean * (1 - (y - TOP) / (SILL - TOP))
    for n, x in enumerate(xs):
        foot = TOP + (SILL - TOP) * drop[n % len(drop)]
        d.polygon([(slant(x, TOP), TOP), (slant(x, TOP) + step, TOP), (slant(x, foot) + step, foot), (slant(x, foot), foot)], fill=BLIND)
        folds = max(2, round((foot - TOP) / 10))
        for k in range(1, folds + 1):
            y = round(TOP + (foot - TOP) * k / folds)
            d.line((slant(x, y), y, slant(x, y) + step, y), fill=BLIND_D), d.line((slant(x, y - 1), y - 1, slant(x, y - 1) + step, y - 1), fill=BLIND_L)
    for x in xs:
        for y in range(TOP, SILL + 1):
            q = round(slant(x, y))
            for k, c in enumerate(((204, 208, 214), (250, 250, 250), (250, 250, 250), (236, 238, 240), (176, 182, 192))):
                d.point((q + k, y), fill=c)
    im.paste(lay.crop((a, TOP, b, SILL)), (a, TOP))
    d = ImageDraw.Draw(im)
    d.rectangle((a, SILL, b - 1, SILL + 2), fill=(250, 250, 248)), d.line((a, SILL + 3, b - 1, SILL + 3), fill=CREAM_D)


def dado(d, a, b):
    d.rectangle((a, SILL + 3, b - 1, H - 1), fill=CREAM)
    for x in range(a + 12, b, 32):
        d.line((x, SILL + 5, x, H - 6), fill=CREAM_D), d.line((x + 1, SILL + 5, x + 1, H - 6), fill=CREAM_L)
    d.rectangle((a, H - 5, b - 1, H - 1), fill=CHERRY_D)


def rail(d, a, b):
    d.line((a, 93, b - 1, 93), fill=BRASS), d.line((a, 94, b - 1, 94), fill=BRASS_D)
    for x in range(a + 18, b, 46):
        d.line((x, 95, x, 97), fill=BRASS_D)


def pillar(d, x):
    d.rectangle((x, 18, x + 11, H - 1), fill=CREAM), d.line((x, 18, x, H - 1), fill=CREAM_L), d.rectangle((x + 9, 18, x + 11, H - 1), fill=CREAM_D)
    d.rectangle((x, 18, x + 11, 25), fill=BEAM), d.line((x, 25, x + 11, 25), fill=BEAM_D)
    d.rectangle((x, H - 8, x + 11, H - 1), fill=CREAM_D), d.line((x, H - 8, x + 11, H - 8), fill=CREAM_L)


def cherry(d, a, b):
    """Cherry wood panels from the beam to the floor."""
    d.rectangle((a, 18, b - 1, H - 1), fill=CHERRY)
    n = max(1, round((b - a) / 34))
    for i in range(n):
        x0, x1 = a + (b - a) * i // n, a + (b - a) * (i + 1) // n - 1
        d.line((x1, 18, x1, H - 6), fill=CHERRY_D)
        for y0, y1 in ((22, 86), (91, H - 9)):
            d.rectangle((x0 + 3, y0, x1 - 4, y1), outline=CHERRY_D), d.line((x0 + 4, y1, x1 - 4, y1), fill=CHERRY_L), d.line((x1 - 4, y0 + 1, x1 - 4, y1), fill=CHERRY_L)
    d.rectangle((a, H - 5, b - 1, H - 1), fill=CHERRY_D)


def lounge():
    im = Image.new("RGB", (256, H), CREAM)
    d = ImageDraw.Draw(im)
    dado(d, 70, 256), windows(im, 70, 256, (.42, .58, .36, .5)), rail(d, 70, 256)
    ceiling(d, 256, 12), cherry(d, 0, 70)
    d.rectangle((66, 18, 69, H - 1), fill=BEAM), d.line((69, 18, 69, H - 1), fill=BEAM_D)
    # The framed poster: a carnival mask over a sea, no words.
    d.rectangle((17, 41, 51, 84), fill=(30, 26, 32)), d.rectangle((19, 43, 49, 82), fill=(240, 230, 206))
    d.polygon([(23, 50), (34, 54), (46, 49), (45, 60), (38, 65), (34, 61), (29, 65), (24, 61)], fill=(86, 60, 142))
    d.rectangle((27, 56, 31, 58), fill=(240, 230, 206)), d.rectangle((37, 56, 41, 58), fill=(240, 230, 206))
    d.line((45, 49, 48, 45), fill=(206, 64, 70)), d.rectangle((22, 71, 46, 74), fill=(58, 130, 164)), d.rectangle((27, 77, 41, 78), fill=(206, 64, 70))
    return im


def band():
    im = Image.new("RGB", (256, H), CREAM)
    d = ImageDraw.Draw(im)
    dado(d, 0, 256), windows(im, 0, 256, (.78, .7, .84, .74)), ceiling(d, 256, 268)
    # The coloured glass over the stage in its wood ring, and the bar of lamps under it.
    d.rectangle((20, 11, 235, 25), fill=BEAM), d.line((20, 11, 235, 11), fill=BEAM_L), d.line((20, 25, 235, 25), fill=BEAM_D)
    for i, x in enumerate(range(24, 232, 13)):
        c = ((226, 84, 58), (246, 186, 70), (110, 176, 92), (70, 142, 196), (156, 92, 170))[i % 5]
        d.rectangle((x, 14, x + 11, 22), fill=c), d.line((x + 1, 15, x + 10, 15), fill=tuple(min(255, v + 46) for v in c))
    d.rectangle((18, 28, 237, 29), fill=(62, 56, 66))
    for x in range(41, 216, 29):
        d.rectangle((x - 1, 26, x + 1, 31), fill=(62, 56, 66)), d.rectangle((x - 4, 32, x + 4, 38), fill=(212, 210, 216)), d.line((x + 4, 32, x + 4, 38), fill=(150, 146, 156))
        d.rectangle((x - 3, 39, x + 3, 41), fill=(255, 255, 255))
    # The railing behind the stage: cream posts with globe lamps, a wood handrail, black arcs.
    for x in range(12, 245, 14):
        d.arc((x - 22, 98, x + 6, 152), 270, 360, fill=DARK), d.arc((x + 6, 98, x + 34, 152), 180, 270, fill=DARK)
    d.rectangle((12, H - 6, 243, H - 1), fill=CHERRY_D)
    d.rectangle((12, 96, 243, 98), fill=BEAM), d.line((12, 96, 243, 96), fill=BEAM_L)
    for x in (34, 96, 158, 220):
        d.rectangle((x - 4, 94, x + 4, H - 1), fill=CREAM), d.line((x - 4, 94, x - 4, H - 1), fill=CREAM_L), d.rectangle((x + 3, 94, x + 4, H - 1), fill=CREAM_D)
        d.rectangle((x - 5, 92, x + 5, 94), fill=CREAM_L), d.line((x - 5, 94, x + 5, 94), fill=CREAM_D)
        d.ellipse((x - 4, 83, x + 4, 91), fill=(255, 246, 214), outline=(226, 200, 146))
    # Two speakers hung from the bar's ends.
    for x in (22, 233):
        d.rectangle((x - 1, 26, x + 1, 32), fill=(62, 56, 66)), d.rectangle((x - 6, 32, x + 6, 52), fill=(38, 34, 42))
        d.ellipse((x - 4, 41, x + 4, 49), fill=(78, 74, 86)), d.ellipse((x - 2, 34, x + 2, 38), fill=(78, 74, 86))
    pillar(d, 0), pillar(d, 244)
    return im


def bar():
    im = Image.new("RGB", (116, H), CHERRY)
    d = ImageDraw.Draw(im)
    cherry(d, 0, 116), ceiling(d, 116, 524)
    # The bottles' shelves in their lit niche, behind the barman.
    d.rectangle((7, 62, 94, 108), fill=CHERRY_D), d.rectangle((9, 64, 92, 108), fill=(74, 44, 38))
    for y in (79, 94):
        d.rectangle((9, y - 1, 92, y + 1), fill=(236, 190, 116))
        for i in range(11):
            x, h = 12 + i * 7 + (i % 2), 9 + (i * 5 + y) % 4
            c = ((84, 134, 92), (204, 138, 58), (176, 198, 214), (150, 54, 60), (226, 206, 150))[(i * 3 + y) % 5]
            d.rectangle((x, y - h + 3, x + 3, y - 2), fill=c), d.rectangle((x + 1, y - h - 1, x + 2, y - h + 3), fill=c)
    # Three globe lamps hang over the counter.
    for x in (22, 51, 80):
        d.line((x, 18, x, 34), fill=DARK), d.rectangle((x - 2, 33, x + 2, 35), fill=BRASS_D)
        d.ellipse((x - 5, 35, x + 5, 45), fill=(255, 246, 214), outline=(226, 200, 146))
    return im


def counter():
    """The bar's counter with its two stools, 88 x 40 on transparency; its top 32 px over the floor."""
    im = Image.new("RGBA", (96, 40))
    d = ImageDraw.Draw(im)
    d.rectangle((2, 8, 93, 11), fill=(250, 247, 242)), d.line((2, 11, 93, 11), fill=(196, 188, 182))
    d.rectangle((5, 12, 90, 39), fill=(224, 216, 206))
    for x in range(5, 90, 17):
        d.line((x, 12, x, 36), fill=(196, 186, 176)), d.line((x + 4, 14, x + 13, 34), fill=(208, 198, 190))
    d.rectangle((5, 36, 90, 39), fill=CHERRY_D)
    for x in (12, 62):
        d.rectangle((x, 9, x + 19, 21), fill=DARK), d.line((x + 1, 10, x + 18, 10), fill=(88, 78, 88)), d.rectangle((x - 1, 20, x + 20, 23), fill=(62, 52, 60))
        for k in (x, x + 18):
            d.rectangle((k, 24, k + 1, 39), fill=DARK)
        d.line((x + 2, 33, x + 17, 33), fill=BRASS)
    return im


def seats():
    """On transparency, from the front: the cream armchair, the round marble table, the cognac armchair, the navy sofa, the
    white table on black crossed legs."""
    im = Image.new("RGBA", (220, 44))
    d = ImageDraw.Draw(im)
    f = 41

    def arm_chair(x, c, w=34):
        hi, lo = tuple(min(255, v + 18) for v in c), tuple(int(v * .78) for v in c)
        d.rounded_rectangle((x + 3, f - 34, x + w - 4, f - 8), 8, fill=c, outline=DARK)
        for k in range(x + 9, x + w - 6, 5):
            d.line((k, f - 31, k, f - 17), fill=lo)
        d.rounded_rectangle((x + 5, f - 16, x + w - 6, f - 5), 2, fill=hi), d.line((x + 5, f - 6, x + w - 6, f - 6), fill=lo)
        for k in (x, x + w - 6):
            d.rounded_rectangle((k, f - 22, k + 5, f - 4), 2, fill=DARK), d.line((k + 1, f - 21, k + 3, f - 21), fill=(112, 92, 92))
            d.rectangle((k + 2, f - 4, k + 3, f), fill=DARK)
    arm_chair(2, (228, 218, 198)), arm_chair(78, (200, 118, 64))
    d.ellipse((42, f - 24, 72, f - 17), fill=(250, 248, 244), outline=(196, 190, 188)), d.line((47, f - 21, 56, f - 19), fill=(214, 210, 208))
    d.rectangle((56, f - 17, 57, f - 2), fill=DARK), d.rectangle((49, f - 1, 64, f), fill=DARK)
    n, hi, lo = (48, 56, 92), (64, 74, 114), (34, 40, 70)
    x = 118
    d.rounded_rectangle((x + 4, f - 34, x + 55, f - 8), 8, fill=n, outline=DARK), d.line((x + 30, f - 32, x + 30, f - 17), fill=lo)
    d.rounded_rectangle((x + 6, f - 16, x + 53, f - 5), 2, fill=hi), d.line((x + 30, f - 16, x + 30, f - 5), fill=lo), d.line((x + 6, f - 6, x + 53, f - 6), fill=lo)
    for k in (x, x + 53):
        d.rounded_rectangle((k, f - 22, k + 6, f - 4), 2, fill=(82, 52, 44)), d.line((k + 1, f - 21, k + 4, f - 21), fill=(130, 92, 78)), d.rectangle((k + 2, f - 4, k + 3, f), fill=DARK)
    d.rectangle((182, f - 22, 217, f - 20), fill=(250, 248, 244)), d.line((182, f - 19, 217, f - 19), fill=(190, 184, 182))
    d.rectangle((184, f - 18, 215, f), outline=DARK), d.line((185, f - 1, 214, f - 17), fill=DARK), d.line((185, f - 17, 214, f - 1), fill=DARK)
    return im


if __name__ == "__main__":
    for name in sys.argv[1:] or ("lounge", "band", "bar", "counter", "seats"):
        globals()[name]().save(HERE / f"rough-{name}.png")
