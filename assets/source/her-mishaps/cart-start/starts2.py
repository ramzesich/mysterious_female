"""The porter's gags' new lead-ins (F1, the user's play, 2026-11-29: "it looks like she is hopping on them on purpose
by herself (almost falling on the floor, then hopping on top of the bags ...). It has to look natural"). The first
clips began with her standing by the cart, then a crouch (8a) or an upright rise (8c) before she was on the bags.
The start pictures of the new ones, on the old frames' canvas (128 x 136, the floor row 115, the cart's middle where
the build places the clip by it):

- `start-8a-run.png`: her own run frame from her built sheet, her middle 16 px short of the cart's (where the game has
  her at the hit: 15 to 18 px measured), the cart's middle at column 70;
- `start-8c-back.png`: her standing frame, her back to the cart, her middle 18 px from the cart's (17.6 measured), the
  cart's middle at column 52.

    python assets/source/her-mishaps/cart-start/starts2.py
"""
import json
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
R = HERE.parents[3]
atlas = Image.open(R / "assets/ship/ship.png").convert("RGBA")
fr = json.load(open(R / "assets/ship/ship.json"))["frames"]
sheet = Image.open(R / "assets/sprites/her.png").convert("RGBA")
meta = json.load(open(R / "assets/sprites/her.json"))
W, H, FLOOR, CELL = 128, 136, 115, meta["cell"]


def piece(n):
    f = fr[n]["frame"]
    return atlas.crop((f["x"], f["y"], f["x"] + f["w"], f["y"] + f["h"]))


def her(n):
    x, y = (n % meta["cols"]) * CELL, (n // meta["cols"]) * CELL
    return sheet.crop((x, y, x + CELL, y + CELL))


def cart(img, cx, flip):
    for p, dy in ((piece("luggage-trolley"), 0), (piece("suitcases"), 29)):
        q = p.transpose(Image.FLIP_LEFT_RIGHT) if flip else p
        img.alpha_composite(q, (cx - q.width // 2, FLOOR + 1 - dy - q.height))


def main():
    a = Image.new("RGBA", (W, H))
    cart(a, 70, True)
    a.alpha_composite(her(meta["anims"]["run"][2]), (70 - 16 - CELL // 2, FLOOR + 1 - CELL))
    a.save(HERE / "start-8a-run.png")
    c = Image.new("RGBA", (W, H))
    cart(c, 52, False)
    c.alpha_composite(her(meta["anims"]["stand"][0]), (52 + 18 - CELL // 2, FLOOR + 1 - CELL))
    c.save(HERE / "start-8c-back.png")
    old = Image.open(HERE.parent / "cart-drape/0.png").convert("RGBA")
    s = Image.new("RGBA", (W * 5 + 16, H), (233, 223, 204, 255))
    for i, im in enumerate((a, Image.open(HERE.parent / "cart-drape/5.png").convert("RGBA"), c, Image.open(HERE.parent / "cart-sit/6.png").convert("RGBA"), old)):
        s.alpha_composite(im, (i * (W + 4), 0))
    s.crop((0, 30, s.width, H)).resize((s.width * 3, (H - 30) * 3), Image.NEAREST).save(R / "docs/part-11-round-3/f1/starts.png")
    print(a.getbbox(), c.getbbox(), old.getbbox())


if __name__ == "__main__":
    main()
