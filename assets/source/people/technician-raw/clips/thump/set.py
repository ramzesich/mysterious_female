"""Row 84, the technician's thump at the printer (2026-12-03): the set for the generator. His pose at the printer
(`../knees-aft.png`: hands on his knees, facing aft, the chair's middle at x 26, the floor on row 60) on a canvas 96
wide, green; the printer's desk and the printer as flat shapes of their game pictures' outlines at their places (the desk
26 px aft of the chair, the printer on its top): the desk magenta and drawn over him, as the game draws it; the printer
blue, behind him. Both are taken out again by `cut.py`.
    python set.py   ->  set.png (and set-real.png: the same with the game's own pictures, to look at)
"""
import json
from pathlib import Path
from PIL import Image

R = Path(__file__).resolve().parents[6]
HERE = Path(__file__).resolve().parent
atlas = Image.open(R / "assets/ship/ship.png").convert("RGBA")
fr = json.loads((R / "assets/ship/ship.json").read_text(encoding="utf8"))["frames"]


def piece(n):
    f = fr[n]["frame"] if isinstance(fr, dict) else next(x for x in fr if x["filename"] == n)["frame"]
    return atlas.crop((f["x"], f["y"], f["x"] + f["w"], f["y"] + f["h"]))


W, H, CHAIR, FLOOR = 96, 64, 26, 60
GREEN, DESK, PRINTER = (0, 255, 0, 255), (255, 0, 255, 255), (40, 80, 255, 255)


def flat(img, colour):
    out = Image.new("RGBA", img.size, (0, 0, 0, 0))
    a = img.getchannel("A").point(lambda v: 255 if v > 0 else 0)
    out.paste(Image.new("RGBA", img.size, colour), (0, 0), a)
    return out


def build(real):
    desk, printer = piece("cafe-desk-bare"), piece("printer-small")
    man = Image.open(HERE.parent / "knees-aft.png").convert("RGBA")
    px = man.load()
    for y in range(man.height):
        for x in range(man.width):
            r, g, b, a = px[x, y]
            if a < 128 or (g > 150 and g > r + 60 and g > b + 60):
                px[x, y] = (0, 0, 0, 0)
    img = Image.new("RGBA", (W, H), GREEN)
    dx = CHAIR + 26 - desk.width // 2
    dy = FLOOR + 1 - desk.height
    p = printer if real else flat(printer, PRINTER)
    img.alpha_composite(p, (CHAIR + 26 - printer.width // 2, dy - printer.height))
    img.alpha_composite(man, (0, 0))
    img.alpha_composite(desk if real else flat(desk, DESK), (dx, dy))
    return img


build(False).save(HERE / "set.png")
build(True).save(HERE / "set-real.png")
big = Image.new("RGBA", (W * 2 + 4, H), (255, 255, 255, 255))
big.paste(build(False), (0, 0)); big.paste(build(True), (W + 4, 0))
big.resize((big.width * 6, big.height * 6), Image.NEAREST).save(HERE / "set-zoom.png")
print(piece("cafe-desk-bare").size, piece("printer-small").size)
