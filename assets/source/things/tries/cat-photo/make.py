"""The cat photo (deck 6, the Photo Gallery, `sec_cat_photo`; the secrets' refinement 21, the user, 2026-12-06): try 2
(`try2-redraw.png`, the approved mock redrawn) set into the gallery's own frame and mat, taken pixel for pixel from its
sunset photo (`style-sunset.png`, the inside x 3-22, y 3-21: 20 x 19, try 2's own size), and the pieces its clips are
made from. The photo's sky, sea and deck are flat bands, one colour a row: the photo without him is drawn by rule from
them, and he is what differs from them.

Writes here: `inside.png` (try 2's photo, 20 x 19), `empty.png` (the same without him), `cat.png` (him alone),
`photo.png` (framed, 26 x 25, full colour), and the clips' sets: `set-yawn.png` (20 x 20: the photo, its last row
repeated), `set-leave.png` and `leave-end.png` (48 x 20: the deck carried on to the right, with him and without)."""
from collections import Counter
from pathlib import Path

from PIL import Image

HERE = Path(__file__).parent
IN = (3, 3)                 # the inside's top left in the frame
DARK = 0x60                 # his pixels are darker than any band


def bands(im):
    """Each row's band colour: its commonest colour that is not his (none of his is light)."""
    px, out = im.load(), []
    for y in range(im.height):
        c = Counter(px[x, y] for x in range(im.width) if max(px[x, y][:3]) > DARK)
        out.append(c.most_common(1)[0][0])
    return out


def main():
    inside = Image.open(HERE / "try2-redraw.png").convert("RGBA").crop((6, 6, 26, 25))
    inside.save(HERE / "inside.png")
    row = bands(inside)
    empty = Image.new("RGBA", inside.size)
    cat = Image.new("RGBA", inside.size, (0, 0, 0, 0))
    pi, pe, pc = inside.load(), empty.load(), cat.load()
    for y in range(inside.height):
        for x in range(inside.width):
            pe[x, y] = row[y]
            if pi[x, y] != row[y]:
                pc[x, y] = pi[x, y]
    empty.save(HERE / "empty.png")
    cat.save(HERE / "cat.png")
    frame = Image.open(HERE / "style-sunset.png").convert("RGBA").crop((1, 1, 27, 26))
    photo = frame.copy()
    photo.paste(inside, IN)
    photo.save(HERE / "photo.png")
    # The sets: one row more at the foot (the last band again; cut off after), and for his walk out the deck carried on
    # 28 px to the right of the photo's edge, so that he has somewhere to walk to.
    def grown(w, with_cat):
        im = Image.new("RGBA", (w, 20))
        p = im.load()
        for y in range(20):
            for x in range(w):
                p[x, y] = row[min(y, len(row) - 1)]
        if with_cat:
            im.alpha_composite(cat, (0, 0))
        return im
    grown(20, True).save(HERE / "set-yawn.png")
    grown(48, True).save(HERE / "set-leave.png")
    grown(48, False).save(HERE / "leave-end.png")
    print("bands:", ["%02x%02x%02x" % c[:3] for c in row])


if __name__ == "__main__":
    main()
