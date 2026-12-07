"""The waiter's glasses for his gag (row 32, 2026-12-07): each cut whole out of his approved back view (waiter/back-b.png),
the cup, its stem and its foot, into red.png and green.png; and the smash's start picture, the red glass tipped on its
side as it meets the floor (the bottom row of a 48 x 32 canvas), into start-red.png.

    python assets/source/people/magnums-raw/smash/inputs.py"""
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
BACK = Image.open(HERE.parent / "waiter/back-b.png").convert("RGBA")


def glass(x0, stem, top, cols):
    """The cup's rows (top to 13) at cols x0.., the stem (two px, rows 14 and 15), the foot (rows 16 and 17)."""
    im = Image.new("RGBA", (cols, 18 - top))
    for y in range(top, 14):
        for x in range(x0, x0 + cols):
            im.putpixel((x - x0, y - top), BACK.getpixel((x, y)))
    for y in (14, 15):
        for x in (stem, stem + 1):
            im.putpixel((x - x0, y - top), BACK.getpixel((x, y)))
    for x in range(stem - 1, stem + 3):
        im.putpixel((x - x0, 16 - top), BACK.getpixel((x, 16)))
    for x in (stem, stem + 1):
        im.putpixel((x - x0, 17 - top), BACK.getpixel((x, 17)))
    return im


def main():
    red, green = glass(7, 9, 10, 6), glass(13, 15, 9, 7)
    red.save(HERE / "red.png")
    green.save(HERE / "green.png")
    tip = red.rotate(-90, Image.NEAREST, expand=True)
    st = Image.new("RGBA", (48, 32))
    st.alpha_composite(tip, (20, 32 - tip.height))
    st.save(HERE / "start-red.png")
    s = Image.new("RGB", (3 * 200, 128), (88, 56, 40))
    for i, im in enumerate((red, green, st)):
        k = 10 if i < 2 else 4
        b = im.resize((im.width * k, im.height * k), Image.NEAREST)
        s.paste(b, (i * 200 + 5, 5), b)
    s.save(HERE / "inputs.png")


if __name__ == "__main__":
    main()
