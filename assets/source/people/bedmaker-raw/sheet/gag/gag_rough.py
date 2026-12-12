"""10F's gag (her caught under the bedmaker's sheet): the roughs of its two pinned pictures, for one place along the
sheet (`P`, her middle's column on the 256 px canvas; the loop's canvas is laid at column 64, so the bedmaker's middle
is at 224). Start: the loop's frame 15 (the sheet flat, the bedmaker holding its end) with her as a lump under the sheet
(her own standing frame's outline grown and filled white, spreading to the floor). End: the bedmaker's own standing
frame (hands empty: she has let go), her own dizzy sit (`dazed-sit-plain`'s second frame) 40 px forward of `P`, a heap of
sheet drawn flat beside her. On the loop's green set, for `edit_image_pro_flash`.

    python assets/source/people/bedmaker-raw/sheet/gag/gag_rough.py [P]
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
SHEET = HERE.parent
ROOT = SHEET.parents[4]
sys.path.insert(0, str(SHEET))
sys.path.insert(0, str(ROOT / "tools"))
from rough import stand as bedmaker_stand, FLOOR   # noqa: E402

GREEN, FLOORC = (43, 194, 71, 255), (27, 118, 46, 255)     # (the loop's own set, as the generator gave it back)

W, H, SHIFT = 256, 112, 64
WHITE, EDGE = (246, 246, 240, 255), (170, 178, 190, 255)


def her(name, k=0):
    m = json.loads((ROOT / "assets/sprites/her.json").read_text(encoding="utf8"))
    n = m["anims"][name][k] if name in m["anims"] else m["frames"][name]
    c, cols = m["cell"], m["cols"]
    return Image.open(ROOT / "assets/sprites/her.png").convert("RGBA").crop(((n % cols) * c, (n // cols) * c, (n % cols) * c + c, (n // cols) * c + c))


def set_():
    im = Image.new("RGBA", (W, H), GREEN)
    ImageDraw.Draw(im).rectangle((0, FLOOR, W, H), fill=FLOORC)
    return im


def start(P):
    im = set_()
    im.alpha_composite(Image.open(SHEET / "tries" / "loop-s5" / "15.png").convert("RGBA"), (SHIFT, 0))
    fig = her("stand")
    a = np.array(fig)[..., 3] > 0
    ys, xs = np.nonzero(a)
    mask = Image.fromarray((a * 255).astype("uint8")).filter(ImageFilter.MaxFilter(7))
    m = np.array(mask) > 0
    # (spread to the floor: the last 16 rows of her outline widened, as cloth falls)
    bottom = ys.max()
    for y in range(bottom - 16, bottom + 1):
        row = np.nonzero(m[y])[0]
        if len(row):
            grow = int((y - (bottom - 16)) * 1.1)
            m[y, max(0, row.min() - grow):min(m.shape[1], row.max() + grow + 1)] = True
    lump = Image.new("RGBA", fig.size, (0, 0, 0, 0))
    lump.paste(Image.new("RGBA", fig.size, WHITE), (0, 0), Image.fromarray((m * 255).astype("uint8")))
    edge = Image.fromarray(((m & ~(np.array(Image.fromarray((m * 255).astype("uint8")).filter(ImageFilter.MinFilter(3))) > 0)) * 255).astype("uint8"))
    lump.paste(Image.new("RGBA", fig.size, EDGE), (0, 0), edge)
    # her cell (84, feet on its bottom row) with its middle at P, its bottom row on the floor's row
    im.alpha_composite(lump, (P - 42, FLOOR - 84))
    return im


def end(P):
    im = set_()
    im.alpha_composite(bedmaker_stand(), (224 - 40, FLOOR - 80))
    sx = P - 40
    d = ImageDraw.Draw(im)
    d.ellipse((sx + 14, FLOOR - 12, sx + 52, FLOOR + 1), fill=WHITE, outline=EDGE)     # the heap, aft of her
    d.ellipse((sx + 22, FLOOR - 18, sx + 40, FLOOR - 6), fill=WHITE, outline=EDGE)
    im.alpha_composite(her("dazed-sit-plain", 1), (sx - 42, FLOOR - 84))
    return im


def drape(P):
    """The drape's start: the loop's frame 12 (the sheet beginning to fall from its arch) over her own standing frame
    with its middle at P: the sheet in front of her, as it falls over her."""
    im = set_()
    im.alpha_composite(her("stand"), (P - 42, FLOOR - 84))
    im.alpha_composite(Image.open(SHEET / "clips" / "shake" / "12.png").convert("RGBA"), (SHIFT, 0))
    # (the cut frame: its sheet and the bedmaker, no set)
    return im


if __name__ == "__main__":
    P = int(sys.argv[1]) if len(sys.argv) > 1 else 136
    start(P).save(HERE / f"rough-start-{P}.png")
    end(P).save(HERE / f"rough-end-{P}.png")
    drape(P).save(HERE / f"drape-start-{P}.png")
    print("wrote", f"rough-start-{P}.png", f"rough-end-{P}.png")
