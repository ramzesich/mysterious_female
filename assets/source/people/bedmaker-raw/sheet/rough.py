"""10F (deck 10, the bedmaker's sheet; docs/part-11-round-3-log.md, "Deck 10"): the start picture's rough. Her own
built standing frame (people sheet cell `stand`), turned to face forward (left), on a flat green set with a floor band,
a bundle of white sheet drawn flat at her gloves, for `edit_image_pro_flash` to redraw in place.

    python assets/source/people/bedmaker-raw/sheet/rough.py
"""
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
sys.path.insert(0, str(ROOT / "tools"))
from build_people import people_sheet   # noqa: E402

W, H, FLOOR = 192, 112, 100          # the canvas, her floor row (the band under it is the floor)
MID = 160                             # her middle's column
GREEN, FLOORC = (40, 200, 70, 255), (24, 120, 44, 255)


def stand():
    meta = json.loads((ROOT / "assets/sprites/people.json").read_text(encoding="utf8"))
    n, cols, c = meta["people"]["bedmaker"]["stand"], meta["cols"], meta["cell"]
    return people_sheet().crop(((n % cols) * c, (n // cols) * c, (n % cols) * c + c, (n // cols) * c + c)).transpose(Image.FLIP_LEFT_RIGHT)


def set_():
    im = Image.new("RGBA", (W, H), GREEN)
    ImageDraw.Draw(im).rectangle((0, FLOOR, W, H), fill=FLOORC)
    return im


if __name__ == "__main__":
    im = set_()
    im.alpha_composite(stand(), (MID - 40, FLOOR - 80))
    d = ImageDraw.Draw(im)
    # (the bundle: a gathered sheet held at her chest, in front of her gloves)
    d.ellipse((MID - 22, FLOOR - 42, MID - 5, FLOOR - 24), fill=(246, 246, 240, 255), outline=(170, 178, 190, 255))
    d.line((MID - 18, FLOOR - 35, MID - 9, FLOOR - 31), fill=(205, 210, 218, 255))
    im.save(HERE / "rough-start.png")
    set_().save(HERE / "set.png")
    print("rough-start.png", im.size)
