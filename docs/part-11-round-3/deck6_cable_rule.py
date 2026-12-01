"""The guitarist's cable, drawn by rule (a line, as the game draws its ropes), as the user described it (2026-12-01):
"Just draw a guitar cable from the appropriate place on his guitar, going down to the floor, then near the amp it goes
up above the amp a little bit and then a 180 turn and down into the top of the amp. The two ends should have the
standard cable connectors visible, that are attached to the guitar and the amp."

In the world's px of the take (docs/editor/take-windjammer): the guitarist faces forward (mirrored) at x 7399, his
picture's bottom at 1284; the guitar's body in his mirrored picture spans x 24-35, y 27-44, its jack on the body's aft
lower edge (35, 41); the amp at x 7437, bottom 1285, its top panel at its row 6 (x 5-27), the handle on rows 3-5
(x 12-20), the input on the panel's forward end (its x 8). The floor line is 1280; the cable lies on the floor's face
(1282). A 2 px cable, dark, its upper edge lit; each end a jack plug: a silver barrel (2 x 3) and a black strain
relief (2 x 2) where it meets the cable.

    python docs/part-11-round-3/deck6_cable_rule.py
Into assets/source/things/tries/deck6/cable-rule.png and cable-rule.json (its top left in the world).
"""
import json
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "assets/source/things/tries/deck6"

GUITARIST = (7399, 1284)           # his picture's middle and bottom (64 x 64)
AMP = (7437, 1285)                 # the amp's (32 x 32)
JACK = (GUITARIST[0] - 32 + 35, GUITARIST[1] - 64 + 41)     # the guitar's jack, the body's aft lower edge
INPUT = (AMP[0] - 16 + 8, AMP[1] - 32 + 6)                  # the amp's input on its top panel's forward end
FLOOR_FACE = 1279                  # (3 px higher than first drawn: the user, "the bottom part of the cable: lift it two pixels", then "1 px more")

CORE, LIT = (28, 26, 34, 255), (86, 82, 98, 255)
SILVER, SHADE, RELIEF = (206, 210, 218, 255), (138, 142, 152, 255), (18, 16, 22, 255)


def path():
    """The cable's middle line, world px: the plug's end at the jack, down to the floor, along it aft, up the amp's
    forward side past its top, a small turn over, down into the input."""
    jx, jy = JACK
    ix, iy = INPUT
    rise = ix - 6                  # up the amp's forward side, just clear of its cabinet
    top = iy - 7                   # a little above the amp's top (its handle stands 3 px over the panel)
    pts = [(jx, jy + 5), (jx + 1, jy + 9), (jx + 2, FLOOR_FACE - 6), (jx + 4, FLOOR_FACE - 1), (jx + 8, FLOOR_FACE)]
    pts += [(rise - 5, FLOOR_FACE), (rise - 1, FLOOR_FACE - 2), (rise, FLOOR_FACE - 6)]
    pts += [(rise, top + 3), (rise + 1, top + 1), (rise + 3, top), (ix - 2, top), (ix, top + 1), (ix + 1, top + 3)]
    pts += [(ix + 1, iy - 5)]      # down to the input's plug
    return pts


def main():
    jx, jy = JACK
    ix, iy = INPUT
    x0, y0 = min(jx, ix) - 6, min(jy, iy) - 12
    x1, y1 = max(jx, ix) + 8, FLOOR_FACE + 3
    im = Image.new("RGBA", (x1 - x0, y1 - y0), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    rel = [(x - x0, y - y0) for x, y in path()]
    d.line(rel, fill=CORE, width=2, joint="curve")
    d.line([(x, y - 1) for x, y in rel[4:7]], fill=LIT, width=1)         # the lying part's lit upper edge
    d.line([(x - 1, y) for x, y in rel[8:9] + rel[9:10]], fill=LIT, width=1)
    # the guitar's plug: a barrel into the jack, its relief under it, the cable on from there
    bx, by = jx - x0 - 1, jy - y0
    d.rectangle((bx, by, bx + 1, by + 2), fill=SILVER)
    d.point((bx + 1, by + 2), fill=SHADE)
    d.rectangle((bx, by + 3, bx + 1, by + 4), fill=RELIEF)
    # the amp's plug: a barrel standing in the input, its relief over it
    ax, ay = ix - x0, iy - y0
    d.rectangle((ax, ay - 3, ax + 1, ay - 1), fill=SILVER)
    d.point((ax + 1, ay - 1), fill=SHADE)
    d.rectangle((ax, ay - 5, ax + 1, ay - 4), fill=RELIEF)
    im.save(OUT / "cable-rule.png")
    json.dump({"x": x0, "y": y0, "w": im.width, "h": im.height, "jack": JACK, "input": INPUT}, open(OUT / "cable-rule.json", "w"))
    print(OUT / "cable-rule.png", im.size, (x0, y0))


if __name__ == "__main__":
    main()
