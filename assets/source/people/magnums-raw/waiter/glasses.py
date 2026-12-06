"""Magnum's waiter's side view (row 32, 2026-12-06): the user, "Just copy the glasses from the back view to his tray on
the side view". Edit B's own two glasses (x 39 to 52, rows 12 to 17, over the tray's top at row 18) cleared, and the
back view's two (back-b.png, x 7 to 19, rows 9 to 13: the cups down to their stems' start) laid on the tray, their
lowest row on row 17, over the tray's middle. Into side.png.

    python assets/source/people/magnums-raw/waiter/glasses.py"""
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
DX, DY = 32, 4


def main():
    side = Image.open(HERE / "side-b.png").convert("RGBA")
    back = Image.open(HERE / "back-b.png").convert("RGBA")
    px = side.load()
    for y in range(12, 18):
        for x in range(39, 53):
            px[x, y] = (0, 0, 0, 0)
    bp = back.load()
    for y in range(9, 14):
        for x in range(7, 20):
            if bp[x, y][3]:
                px[x + DX, y + DY] = bp[x, y]
    side.save(HERE / "side.png")
    s = Image.new("RGB", (3 * 384, 384), (88, 56, 40))
    for i, im in enumerate((Image.open(HERE / "side-b.png").convert("RGBA"), side, back)):
        b = im.resize((384, 384), Image.NEAREST)
        s.paste(b, (i * 384, 0), b)
    s.save(HERE.parents[4] / "docs/part-11-round-3/deck7/r32-waiter-glasses.png")


if __name__ == "__main__":
    main()
