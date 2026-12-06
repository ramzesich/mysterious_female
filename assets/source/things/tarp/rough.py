"""The walkway's tarp stack, the rough to be redrawn (2026-12-06, row 78 made over as BW): deck chairs stacked under an
olive-khaki canvas tarp lashed with rope, one corner loose and hanging at its forward (left) end; flat by rule at its
game size on the walkway wall's grey, its feet on the bottom row. 256 x 80, the stack in the right 150 px, room on the
left for the corner's flaps (each a later edit of the same picture). Into rough.png.

    python assets/source/things/tarp/rough.py"""
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
WALL = (201, 206, 211)
CANVAS, DARK, LIGHT, ROPE, OUTL = (150, 146, 104), (112, 110, 76), (182, 176, 132), (110, 78, 52), (70, 66, 50)
CHAIR, CHAIR_D = (236, 236, 232), (150, 154, 160)
W, H = 256, 80
F = H - 1                                   # the floor row
X0, X1 = 100, 248                           # the stack


def main():
    im = Image.new("RGB", (W, H), WALL)
    d = ImageDraw.Draw(im)
    # Chair legs and the stack's lowest slats showing under the tarp's hem.
    for x in range(X0 + 6, X1 - 4, 18):
        d.line([(x, F - 9), (x - 3, F)], fill=CHAIR_D, width=2)
        d.line([(x + 8, F - 9), (x + 11, F)], fill=CHAIR_D, width=2)
    d.rectangle([X0 + 2, F - 11, X1 - 2, F - 9], fill=CHAIR, outline=CHAIR_D)
    # The tarp: a long lump over the stacked chairs, its top a little uneven where chair backs push it up.
    top = F - 44
    body = [(X0, F - 10), (X0 + 2, top + 8), (X0 + 12, top + 2), (X0 + 40, top), (X0 + 70, top + 3), (X0 + 100, top - 1),
            (X1 - 14, top + 2), (X1, top + 10), (X1 + 2, F - 10)]
    d.polygon(body, fill=CANVAS, outline=OUTL)
    d.line([(X0 + 12, top + 3), (X1 - 14, top + 3)], fill=LIGHT)
    for x in range(X0 + 20, X1 - 10, 24):                                  # folds
        d.line([(x, top + 6), (x - 6, F - 12)], fill=DARK)
    # Two rope lashings over it, down to the deck.
    for x in (X0 + 44, X1 - 40):
        d.line([(x, top - 1), (x + 2, F)], fill=ROPE, width=2)
    # The loose corner, hanging down its forward end, its rope end loose.
    corner = [(X0 + 2, top + 8), (X0 - 8, top + 14), (X0 - 10, F - 14), (X0 + 2, F - 18)]
    d.polygon(corner, fill=DARK, outline=OUTL)
    d.line([(X0 - 9, F - 15), (X0 - 13, F - 8)], fill=ROPE, width=1)
    im.save(HERE / "rough.png")
    im.resize((W * 4, H * 4), Image.NEAREST).save(HERE / "rough-4x.png")


if __name__ == "__main__":
    main()
