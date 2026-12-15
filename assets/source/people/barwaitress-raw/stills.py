"""Her two standing pictures finished by hand: the column of mugs (four of one whole mug; the generated one's top mug covered her mouth), and without.
tries/load.png, tries/free.png.    python assets/source/people/barwaitress-raw/stills.py
(She had a brass whistle between her lips until the user took it out, 2026-12-15: "Visually, the whistle makes little sense to be in her mouth all the time".
The first clips were made with it: clean.py takes it out of them.)"""
from pathlib import Path
from PIL import Image

D = Path(__file__).resolve().parent / "tries"


def hard(n):
    im = Image.open(D / n).convert("RGBA")
    im.putalpha(im.getchannel("A").point(lambda v: 255 * (v > 127)))
    return im


# One mug, 7 x 6, its rim, its glass with two shines, its handle on the right; the column is four of it, so that every mug is whole.
G = {"#": (46, 50, 62, 255), "o": (99, 109, 121, 255), "g": (155, 163, 176, 255), "l": (204, 210, 219, 255), "w": (249, 249, 250, 255)}
MUG = ["o####..",
       "olwlgl.",
       "ogwlg.l",
       "ogwlg.l",
       "oglggl.",
       "ogggg.."]
COLUMN = (53, 37)       # its top left in `load`


def column(im, dx=0, dy=0, sway=(0, 0, 0, 0)):
    """The four mugs at their place in the still, moved by dx, dy; `sway` each mug's own step along, the top one first."""
    for k in range(4):
        for j, row in enumerate(MUG):
            for i, c in enumerate(row):
                if c != ".":
                    im.putpixel((COLUMN[0] + i + dx + sway[k], COLUMN[1] + 6 * k + j + dy), G[c])


def bare(im, dx=0, dy=0):
    """The generated column out of a picture (its greys, right of her shirt, down to her hands), and what was drawn over it."""
    for y in range(24 + dy, 60 + dy):
        for x in range(52 + dx, 66 + dx):
            p = im.getpixel((x, y))
            if p[3] and not (p[0] > p[2] + 40):
                im.putpixel((x, y), (0, 0, 0, 0))


load = hard("carry-3.png")
for y in range(28, 37):
    for x in range(52, 64):
        load.putpixel((x, y), (0, 0, 0, 0))
bare(load)
column(load)
load.save(D / "load.png")
free = hard("in-east.png")      # (the same, her hands empty)
free.save(D / "free.png")
