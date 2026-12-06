"""The loose corner lying on the deck (2026-12-06, the user: "make the loose end lay on the ground. Now it looks like a
snake going out and back in"): roughed on CJ with its hanging corner taken out (rough_states.bare()): the corner drapes
from the stack's forward top down its front to the deck and lies crumpled along it forward, 8 to 10 px high (the
walkway railing's bottom band hides the floor's lowest 5 px), its frayed rope end at its tip. To be redrawn by an edit.
Into rough-lying.png.

    python assets/source/things/tarp/rough_lying.py"""
from pathlib import Path

from PIL import ImageDraw

from rough_states import DARK, LIGHT, MID, OUTL, ROPE, bare

HERE = Path(__file__).resolve().parent
F = 79


def main():
    im = bare()
    d = ImageDraw.Draw(im)
    pts = [(100, 42), (95, 50), (93, 62), (90, F - 8), (76, F - 10), (60, F - 8), (46, F - 10), (30, F - 7), (18, F - 6),
           (16, F), (40, F), (70, F), (92, F), (100, F - 6)]
    d.polygon(pts, fill=MID, outline=OUTL)
    d.line([(97, 46), (94, F - 8)], fill=DARK)
    for x0, x1 in ((80, 66), (56, 42), (34, 22)):
        d.line([(x0, F - 7), (x1, F - 3)], fill=DARK)
    d.line([(88, F - 9), (64, F - 8)], fill=LIGHT)
    d.line([(17, F - 4), (10, F - 2)], fill=ROPE, width=2)
    im.save(HERE / "rough-lying.png")
    im.resize((im.width * 4, im.height * 4)).save(HERE / "rough-lying-4x.png")


if __name__ == "__main__":
    main()
