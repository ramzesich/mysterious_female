"""The claw machine's close-up (the Arcade, deck 7; the user, 2026-12-09: IG, IJ, IO, IP, IS, IV): the flat roughs sent to be redrawn.
cabinet-rough.png: the machine's front, 104 x 128, every part that does not move (the claw, the heap and the car are pieces of their own);
toys-style.png: the world picture's toys, the plushes' style. python assets/source/arcade/claw/roughs.py"""
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
W, H = 104, 128
RIM, PINK, LIGHT, PALE, DARK = (134, 37, 76), (251, 117, 169), (252, 191, 219), (253, 220, 233), (185, 76, 124)
GLASS, FLOOR, GREY = (236, 222, 240), (210, 190, 215), (90, 90, 104)


def cabinet():
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W - 1, H - 1), fill=PINK, outline=RIM)
    d.rectangle((2, 2, W - 3, 14), fill=DARK)                        # the marquee
    for i in range(9):
        x = 8 + i * 11
        if i == 4:
            d.polygon([(x, 4), (x + 2, 8), (x + 5, 8), (x + 3, 10), (x + 4, 13), (x, 11), (x - 4, 13), (x - 3, 10), (x - 5, 8), (x - 2, 8)], fill=(255, 214, 80))
        else:
            d.ellipse((x - 2, 6, x + 2, 10), fill=(255, 236, 140))
    d.rectangle((5, 17, W - 6, 79), fill=GLASS, outline=RIM)          # the glass
    d.rectangle((6, 74, W - 7, 78), fill=FLOOR)                        # its floor
    d.line((7, 20, W - 8, 20), fill=GREY)                              # the claw's rail
    d.rectangle((76, 56, W - 7, 78), outline=(150, 120, 170))          # the chute's clear box, its mouth a low wall
    d.line((76, 56, W - 7, 56), fill=(150, 120, 170), width=2)
    d.rectangle((6, 80, W - 7, 98), fill=LIGHT, outline=RIM)           # the control ledge
    d.line((26, 94, 26, 86), fill=GREY, width=2)                       # the joystick
    d.ellipse((23, 82, 29, 88), fill=(220, 40, 60), outline=(90, 20, 30))
    d.ellipse((60, 86, 70, 92), fill=(220, 40, 60), outline=(90, 20, 30))   # the button
    d.rectangle((77, 99, 97, 117), fill=(46, 34, 47), outline=RIM)     # the prize door, under the chute (the user)
    d.rectangle((20, 102, 32, 114), fill=PALE, outline=RIM)            # the coin slot
    d.line((26, 104, 26, 112), fill=RIM)
    return im


if __name__ == "__main__":
    cabinet().save(HERE / "cabinet-rough.png")
    toys = Image.open(HERE.parent / "tries" / "claw-7.png").convert("RGBA").crop((8, 29, 40, 47))
    toys.save(HERE / "toys-style.png")
    print(toys.size)
