"""The rolling cup a little smaller (the user, 2026-12-05): the generated 14 px lid (cup-edit-14.png, PixelLab's clean-up of
the old lid shrunk by majority; an outline row put back under its red side) turned with its straw as tools/build_cup.py
turns the old one (the straw 7 rows, to the hole), beside the old cup and her standing frame, at 1x and 5x.
Into cup-preview.png beside this file.
    python docs/part-11-round-3/deck6/leftovers/cup_preview.py"""
import math
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[4]
OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "tools"))
import build_cup as C  # noqa: E402


def new_base():
    im = Image.open(OUT / "cup-edit-14.png").convert("RGBA").crop((9, 8, 23, 23))
    out = Image.new("RGBA", (im.width, im.height + 1))
    out.alpha_composite(im)
    dark = im.getpixel((4, 14))
    for x in range(5, 9):
        out.putpixel((x, 15), dark)
    return out


def frames_of(lid, mid, r, rows):
    C.LID, C.LID_MID, C.LID_R = lid, mid, r
    C.straw_px_old = C.straw_px

    def straw_up():
        im = Image.new("RGBA", (lid.width + 2 * C.PAD, lid.height + 2 * C.PAD))
        im.alpha_composite(lid, (C.PAD, C.PAD))
        cx = mid[0] + C.PAD
        for row in range(rows):
            for side, x in ((0, int(cx - 0.5)), (1, int(cx + 0.5))):
                px = C.STRAW_TIP if row == 0 else C.STRAW_END if row >= rows - 2 else (C.STRAW_RED if row % 2 == side else C.STRAW_WHITE)
                im.putpixel((x, row + C.PAD), px)
        return im
    C.REST = straw_up()
    C.BASE = Image.new("RGBA", C.REST.size)
    C.BASE.alpha_composite(lid, (C.PAD, C.PAD))
    return [C.cup_at(2 * math.pi * i / 8) for i in range(8)]


def main():
    old = frames_of(Image.open(ROOT / "assets/source/things/tries/deck6/cup-base.png").convert("RGBA"), (7.5, 8.0), 6.6, 9)
    lid = new_base()
    lid.save(OUT / "cup-new-base.png")
    new = frames_of(lid, (6.5, 7.0), 5.6, 7)
    her = Image.open(ROOT / "assets/sprites/her.png").convert("RGBA").crop((0, 0, 84, 84))
    Z = 5
    W = 84 + 8 * 24
    sheet = Image.new("RGBA", (W * Z, 2 * 90 * Z), (39, 37, 58, 255))
    for k, frames in enumerate((old, new)):
        row = Image.new("RGBA", (W, 90), (39, 37, 58, 255))
        row.alpha_composite(her, (0, 90 - 84 - 2))
        for i, f in enumerate(frames):
            f = f.crop((0, 0, f.width, f.getbbox()[3]))
            row.alpha_composite(f, (84 + i * 24, 88 - f.height))
        sheet.alpha_composite(row.resize((W * Z, 90 * Z), Image.NEAREST), (0, k * 90 * Z))
    sheet.save(OUT / "cup-preview.png")
    print([f.getbbox() for f in old[:1]], [f.getbbox() for f in new[:1]])


if __name__ == "__main__":
    main()
