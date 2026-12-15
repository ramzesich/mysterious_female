"""The Spinnaker's two guests, flat at the game's size on the room's own seats, to Bumbusik's proportions (head 16 px wide,
seated 47 to 48 px up from the floor), for PixelLab to redraw (the user, 2026-12-15: "They should be proportionate").
Writes `rough.png` here (the lady in the cream armchair, 64 x 64) and in `spin_man-raw/` (the man on the navy sofa, 80 x 64)."""
from pathlib import Path
from PIL import Image, ImageDraw
HERE = Path(__file__).parent
TRIES = HERE.parents[1] / "spinnaker" / "tries"
F = 62                                  # the floor's first row


def on(seat, w):
    im = Image.new("RGBA", (w, 64))
    s = Image.open(TRIES / f"seat-{seat}.png").convert("RGBA")
    im.alpha_composite(s, ((w - s.width) // 2, F - s.height))
    return im


def lady():
    im = on("cream", 64)
    d = ImageDraw.Draw(im)
    c, skin, shade, hair, hair_d = 32, (244, 196, 164), (216, 156, 128), (214, 218, 224), (160, 166, 180)
    navy, navy_l, white, white_d, out = (36, 48, 88), (56, 72, 120), (240, 238, 230), (204, 202, 198), (40, 28, 36)
    # legs: trousers from the lap to the ankles, shoes flat on the floor
    for x in (c - 8, c + 1):
        d.rectangle((x, F - 19, x + 7, F - 5), fill=white, outline=out), d.rectangle((x + 5, F - 14, x + 6, F - 6), fill=white_d)
        d.rectangle((x + 2, F - 4, x + 5, F - 3), fill=skin), d.rounded_rectangle((x, F - 3, x + 7, F - 1), 1, fill=navy, outline=out)
    # trunk, arms bent to the book
    d.rounded_rectangle((c - 9, F - 34, c + 9, F - 18), 3, fill=navy, outline=out)
    for s in (-1, 1):
        a = sorted((c + s * 12, c + s * 8)); d.rounded_rectangle((a[0], F - 32, a[1], F - 20), 2, fill=navy_l, outline=out)
    # head: silver bob to the jaw
    d.rounded_rectangle((c - 8, F - 49, c + 8, F - 34), 6, fill=hair, outline=out)
    d.rounded_rectangle((c - 5, F - 45, c + 5, F - 34), 3, fill=skin), d.rectangle((c - 5, F - 45, c + 5, F - 43), fill=hair)
    d.rectangle((c - 8, F - 41, c - 6, F - 35), fill=hair_d), d.rectangle((c + 6, F - 41, c + 8, F - 35), fill=hair_d)
    for x in (c - 3, c + 3):
        d.rectangle((x - 1, F - 40, x + 1, F - 39), fill=(60, 70, 110))
    d.rectangle((c - 1, F - 36, c + 1, F - 36), fill=(196, 84, 88)), d.rectangle((c - 3, F - 33, c + 3, F - 32), fill=skin)
    # the open book, a hand on each side
    d.polygon([(c - 11, F - 29), (c, F - 27), (c + 11, F - 29), (c + 11, F - 19), (c, F - 17), (c - 11, F - 19)], fill=(34, 110, 72), outline=out)
    d.line((c - 10, F - 30, c, F - 28), fill=white), d.line((c, F - 28, c + 10, F - 30), fill=white), d.line((c, F - 27, c, F - 17), fill=(20, 70, 48))
    for x in (c - 12, c + 9):
        d.rectangle((x, F - 24, x + 3, F - 20), fill=skin, outline=shade)
    return im


def man():
    im = on("navy", 80)
    d = ImageDraw.Draw(im)
    c, skin, shade, beard, out = 52, (240, 184, 150), (208, 140, 112), (240, 240, 244), (40, 28, 32)
    olive, olive_l, grey, grey_l, shirt = (92, 92, 48), (124, 122, 66), (96, 92, 104), (122, 118, 130), (120, 60, 62)
    for x in (c - 9, c + 1):
        d.rectangle((x, F - 19, x + 8, F - 4), fill=grey, outline=out), d.rectangle((x + 2, F - 17, x + 3, F - 6), fill=grey_l)
        d.rounded_rectangle((x - 1, F - 4, x + 8, F - 1), 1, fill=(52, 40, 44), outline=out)
    d.rounded_rectangle((c - 10, F - 34, c + 10, F - 17), 4, fill=olive, outline=out), d.rectangle((c - 4, F - 33, c + 4, F - 19), fill=shirt)
    for s in (-1, 1):
        a = sorted((c + s * 13, c + s * 8)); d.rounded_rectangle((a[0], F - 32, a[1], F - 20), 2, fill=olive_l, outline=out)
    # the saucer in one hand at his lap, the cup on it, the other hand at its handle
    d.rectangle((c - 7, F - 21, c + 6, F - 20), fill=(250, 250, 250), outline=(170, 170, 180)), d.rectangle((c - 3, F - 26, c + 3, F - 22), fill=(250, 250, 250), outline=(150, 150, 164))
    d.rectangle((c - 10, F - 22, c - 7, F - 18), fill=skin, outline=shade), d.rectangle((c + 4, F - 26, c + 8, F - 22), fill=skin, outline=shade)
    # head: bald, white beard, glasses
    d.rounded_rectangle((c - 8, F - 48, c + 8, F - 33), 6, fill=skin, outline=out)
    d.rounded_rectangle((c - 7, F - 40, c + 7, F - 30), 4, fill=beard, outline=(176, 180, 196)), d.rectangle((c - 4, F - 41, c + 4, F - 39), fill=skin)
    for x in (c - 4, c + 4):
        d.rectangle((x - 3, F - 43, x + 2, F - 40), outline=(40, 36, 48), fill=(214, 232, 240))
    d.line((c - 1, F - 42, c + 1, F - 42), fill=(40, 36, 48)), d.rectangle((c - 2, F - 37, c + 2, F - 37), fill=(176, 88, 84))
    d.rectangle((c - 9, F - 44, c - 8, F - 38), fill=beard), d.rectangle((c + 8, F - 44, c + 9, F - 38), fill=beard)
    return im


if __name__ == "__main__":
    lady().save(HERE / "rough.png")
    man().save(HERE.parent / "spin_man-raw" / "rough.png")
