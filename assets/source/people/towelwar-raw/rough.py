"""The rough of the tug for the redraw: VY (the coral diva) facing aft and VZ (the turquoise sporty lady) facing forward, 77 px
apart as in the approved moving rough, a flat towel between their hands, its top 33 px up. 128 x 72, their soles on row 69.
One file a towel colour: rough-<colour>.png.

    python assets/source/people/towelwar-raw/rough.py"""
from pathlib import Path
from PIL import Image, ImageDraw
HERE = Path(__file__).resolve().parent
W, H, FLOOR = 128, 72, 70
XL, XR = 26, 103          # their middles
TOP = FLOOR - 33
TOWELS = {"yellow": ((250, 200, 60), (255, 250, 235)), "red": ((214, 60, 60), (255, 250, 245)), "navy": ((45, 60, 120), (250, 250, 255))}
a = Image.open(HERE / "tries/diva-B-east.png").convert("RGBA")
b = Image.open(HERE / "tries/sporty-A-west.png").convert("RGBA")
a, b = a.crop(a.getbbox()), b.crop(b.getbbox())
for n, (c1, c2) in TOWELS.items():
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x0, x1 = XL + 12, XR - 12
    d.rectangle([x0, TOP, x1, TOP + 10], fill=c2 + (255,), outline=(30, 25, 40, 255))
    for x in range(x0 + 4, x1 - 3, 10):
        d.rectangle([x, TOP + 1, x + 4, TOP + 9], fill=c1 + (255,))
    im.alpha_composite(a, (XL - a.width // 2, FLOOR - a.height))
    im.alpha_composite(b, (XR - b.width // 2, FLOOR - b.height))
    im.save(HERE / f"rough-{n}.png")
