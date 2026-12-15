"""The guest under the hood dryer (deck 11, the spa's salon, 62.3 m; the user, 2026-12-15): a rough for PixelLab, 96 x 96,
the floor on row 88. Today's hood dryer turned to face aft, its hood lifted over a sitter, the husband's approved sit in it
for the size. rough.png; now.png is the piece as it is, beside her."""
import json
import sys
from pathlib import Path
from PIL import Image, ImageDraw
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.append(str(HERE.parent / "reader11-raw"))
import rough as R  # noqa: E402
GREEN = (0, 177, 64, 255)
W = 96
FLOOR = 88


def ship(name):
    a = json.load(open(ROOT / "assets/ship/ship.json"))
    f = a["frames"][name]["frame"] if isinstance(a["frames"], dict) else next(x["frame"] for x in a["frames"] if x["filename"] == name)
    return Image.open(ROOT / "assets/ship/ship.png").convert("RGBA").crop((f["x"], f["y"], f["x"] + f["w"], f["y"] + f["h"]))


def rough(him=True):
    im = Image.new("RGBA", (W, W), GREEN)
    d = ship("hood-dryer").transpose(Image.FLIP_LEFT_RIGHT)
    x, up = 26, 12                                        # (the piece's left edge here; the hood this much higher)
    stand, chair = d.copy(), d.copy()
    stand.paste((0, 0, 0, 0), (16, 0, 44, 52)); chair.paste((0, 0, 0, 0), (0, 0, 12, 52)); chair.paste((0, 0, 0, 0), (0, 0, 44, 20))
    stand.paste((0, 0, 0, 0), (9, 0, 16, 19))             # (its hood off: drawn again below, over his head)
    y = FLOOR - 52
    im.alpha_composite(stand.crop((0, 20, 16, 52)), (x, y + 20))
    for k in range(y - up + 6, y + 22):                   # (the post, on up to the hood's hinge)
        im.alpha_composite(stand.crop((5, 30, 11, 31)), (x + 5, k))
    im.alpha_composite(chair, (x, y))
    if him:
        m = R.cell(R.people["people"]["husband"]["anims"]["idle"][0])
        im.alpha_composite(m, (x + 24 - 27, FLOOR - 80))
        im.alpha_composite(chair.crop((15, 30, 44, 52)), (x + 15, y + 30))
    dr = ImageDraw.Draw(im)
    hx, hy = x + 9, y - up - 6                           # (the hood: a dome over his hair, open at the bottom and the face)
    dr.ellipse((hx, hy, hx + 27, hy + 30), fill=(46, 34, 47, 255)); dr.ellipse((hx + 1, hy + 1, hx + 26, hy + 29), fill=(127, 134, 148, 255))
    dr.ellipse((hx + 5, hy + 3, hx + 15, hy + 10), fill=(180, 188, 198, 255))
    cut = hy + 18
    under = im.copy()
    return im, (hx, cut)


def build(him=True):
    a, (hx, cut) = rough(him)
    # below the hood's rim: what the picture has without the hood
    global ImageDraw
    real = ImageDraw.Draw
    class No:
        def __init__(self, im): pass
        def ellipse(self, *k, **q): pass
    ImageDraw.Draw = No
    b, _ = rough(him)
    ImageDraw.Draw = real
    a.paste(b.crop((0, cut, W, W)), (0, cut))
    ImageDraw.Draw(a).line((hx, cut, hx + 27, cut), fill=(46, 34, 47, 255))
    return a


if __name__ == "__main__":
    r = build(); r.convert("RGB").save(HERE / "rough.png")
    e = build(False); e.convert("RGB").save(HERE / "rough-empty.png")
    o = Image.new("RGB", (2 * W, W)); o.paste(r.convert("RGB"), (0, 0)); o.paste(e.convert("RGB"), (W, 0))
    o.resize((W * 12, W * 6), 0).save(HERE / "now.png")
