"""The salon's styling station made again (the user, 2026-12-15: "The props are disproportionate, and so is the lady sitting there"): a rough,
112 x 96 on green, the floor on row 88: a dressing table with its lit mirror at a seated face's height against the wall, and in front of it the
new dryer's own chair with its sitter (11DJ's pixels, his dryer taken off), for PixelLab to make into the client. station.png."""
from pathlib import Path
from PIL import Image, ImageDraw
HERE = Path(__file__).resolve().parent
GREEN = (0, 177, 64, 255)
INK, STEEL, MINT, DARK, TOP = (46, 34, 47, 255), (178, 186, 190, 255), (126, 176, 154, 255), (90, 128, 116, 255), (236, 238, 232, 255)
MX = 60                                        # the mirror's middle


def sitter():
    from place import cut
    im = cut(HERE / "gen/sit-2.png"); px = im.load()
    for y in range(96):
        for x in range(96):
            if x <= 34 and not (x >= 33 and y > 56) and not (y > 55 and x > 36) or y <= 33 or (y > 80 and x < 42):
                px[x, y] = (0, 0, 0, 0)
    return im


def rough(him=True):
    im = Image.new("RGBA", (112, 96), GREEN); d = ImageDraw.Draw(im)
    d.rectangle((MX - 25, 12, MX + 25, 53), fill=INK); d.rectangle((MX - 24, 13, MX + 24, 52), fill=STEEL)
    d.rectangle((MX - 19, 18, MX + 19, 51), fill=INK); d.rectangle((MX - 18, 19, MX + 18, 51), fill=(168, 212, 224, 255))
    d.line((MX - 10, 44, MX + 10, 24), fill=(214, 238, 242, 255), width=3)
    for k in range(5):
        d.rectangle((MX - 22, 18 + 8 * k, MX - 21, 19 + 8 * k), fill=(255, 240, 190, 255)); d.rectangle((MX + 21, 18 + 8 * k, MX + 22, 19 + 8 * k), fill=(255, 240, 190, 255))
    d.rectangle((MX - 29, 54, MX + 29, 58), fill=INK); d.rectangle((MX - 28, 55, MX + 28, 57), fill=TOP)
    d.rectangle((MX - 27, 59, MX + 27, 87), fill=INK)
    for x0 in (MX - 26, MX + 1):
        for y0 in (59, 69, 79):
            d.rectangle((x0, y0, x0 + 25, y0 + 8), fill=MINT); d.rectangle((x0 + 10, y0 + 4, x0 + 15, y0 + 4), fill=TOP)
    for x0, c in ((MX + 16, (214, 92, 92)), (MX + 20, (240, 190, 90)), (MX + 24, (110, 120, 190))):
        d.rectangle((x0, 47, x0 + 2, 53), fill=c + (255,))
    if him:
        im.alpha_composite(sitter(), (MX - 56, 0))
    return im


if __name__ == "__main__":
    r = rough(); r.convert("RGB").save(HERE / "station.png")
    r.resize((1120, 960), 0).convert("RGB").save(HERE / "now.png")
