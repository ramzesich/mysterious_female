"""The set the couple's clips are made on (11DH, the user, 2026-12-15): 144 x 104, green, the floor on row 92, the table's middle at x 72, her chair's at 52 and his at 92. The chairs
flat magenta, the table flat yellow, as the reader's (reader11-raw/sets.py): a clip moves only the two and cut.py finds her chair's place; the game draws its own. set-flat.png."""
from pathlib import Path
from PIL import Image
import two as Q
HERE = Path(__file__).resolve().parent
W, H, FLOOR, TABLE, CHAIR, HIS = 144, 104, 92, 72, 52, 92
GREEN, MAGENTA, YELLOW = (0, 177, 64, 255), (255, 0, 255, 255), (255, 255, 0, 255)


def flat(im, colour):
    out = Image.new("RGBA", im.size)
    out.paste(Image.new("RGBA", im.size, colour), (0, 0), im.split()[3].point(lambda a: 255 if a > 127 else 0))
    return out


def furniture(im, chair=CHAIR, wood=False):
    c, t = Q.R.piece("patio-chair"), Q.R.piece("patio-table")
    for p, x, col in ((c, chair, MAGENTA), (c.transpose(Image.FLIP_LEFT_RIGHT), HIS, MAGENTA), (t, TABLE, YELLOW)):
        im.alpha_composite(p if wood else flat(p, col), (x - p.width // 2, FLOOR - p.height))


def scene(chair=CHAIR, wood=False, people=("her-3-sat", "him-3-sat")):
    im = Image.new("RGBA", (W, H), GREEN)
    furniture(im, chair, wood)
    for n in people:
        im.alpha_composite(Image.open(HERE / f"still/{n}.png").convert("RGBA"), (0, FLOOR - 72))
    return im


if __name__ == "__main__":
    scene().convert("RGB").save(HERE / "set-flat.png")
