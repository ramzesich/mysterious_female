"""The shaft's forward end, longer, with its fan, drawn flat into the game's own picture of the place: what the fan was
generated from (README.md). `rough-turned.png` the fan seen a little turned to us, `rough-edge.png` strictly edge on.

    python assets/source/shaft/vent/roughs.py
"""
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
OX, TOP = 3584, 48                          # the built strip's left end in the world; the run's rows in it
X0, W, H = 3536, 128, 56                    # the picture: world 3536 to 3664
INK, DARK, STEEL, MID, LIT, PALE, VOID = "#2e222f", "#3e3546", "#4a4458", "#57506a", "#7f708a", "#9babb2", "#0d0b14"


def place():
    strip = Image.open(ROOT / "assets/ship/shaft/strip.png").convert("RGBA")
    strip.alpha_composite(Image.open(ROOT / "assets/ship/shaft/front.png").convert("RGBA"))
    im = Image.new("RGBA", (W, H), VOID)
    im.alpha_composite(strip.crop((3606 - OX, TOP, X0 + W - OX, TOP + H)), (3606 - X0, 0))
    # (the longer part: a plain length's own steel, up to the old end's flange)
    j = 3606 + 96 * 9 - OX
    im.alpha_composite(strip.crop((j + 34, TOP, j + 96, TOP + H)), (3606 - 62 - X0, 0))
    return im.convert("RGB")


def rough(turned):
    im = place()
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 7, H), fill=VOID)
    d.rectangle((6, 8, 9, 47), fill=INK)                        # the end's cap
    cx, cy = 18, 28
    if turned:
        d.rectangle((10, 10, 17, 45), fill=DARK)
        d.ellipse((cx - 10, cy - 18, cx + 10, cy + 17), fill=INK, outline=LIT, width=2)
        for (x, y) in ((cx - 1, cy - 14), (cx + 6, cy - 2), (cx + 1, cy + 13), (cx - 6, cy + 1)):
            d.polygon([(cx, cy), (x - 3, y), (x + 3, y - 1)], fill=LIT)
        d.ellipse((cx - 2, cy - 4, cx + 2, cy + 4), fill=PALE)
        for r in (0.45, 0.75):
            d.ellipse((cx + 3 - 10 * r, cy - 17 * r, cx + 3 + 10 * r, cy + 17 * r), outline=PALE)
        d.line((cx + 3, cy - 17, cx + 3, cy + 17), fill=PALE)
        d.line((cx - 6, cy, cx + 12, cy), fill=PALE)
    else:
        d.rectangle((10, 10, 14, 45), fill=DARK)
        d.rectangle((10, 23, 17, 32), fill=LIT)                  # the motor
        d.rectangle((18, 12, 20, 43), fill=PALE)                 # the blades, edge on
        d.rectangle((17, 25, 22, 30), fill=MID)
        d.arc((14, 9, 36, 46), -90, 90, fill=PALE)               # the guard, from the side
        for y in range(13, 45, 4):
            d.line((25, y, 25 + int(10 * (1 - ((y - 28) / 18) ** 2) ** .5), y), fill=LIT)
        d.rectangle((23, 9, 25, 46), fill=STEEL)
    return im


for name, t in (("rough-turned", True), ("rough-edge", False)):
    rough(t).save(HERE / f"{name}.png")
