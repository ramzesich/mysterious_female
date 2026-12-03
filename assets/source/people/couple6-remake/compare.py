"""The deck 6 rail couple made again (row 82, the user, 2026-12-03: "We need to regenerate this pair, all their
sprites. Right now they look disproportional"): Bumbusik, today's two (side and front, from the built people's sheet)
and each candidate's side and front views, on one floor line at the game's px, with each one's height.

    python compare.py        (from this folder)
Into compare.png (4x).
"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT / "tools"))
import check_people as cp  # noqa: E402

meta, sheet, her = cp.load()


def built(name, view):
    i = meta["people"][name].get(view, meta["people"][name]["stand"])
    return cp.frame(meta, sheet, i)


def trim(im):
    return im.crop(im.getbbox())


figs = [("HER", trim(her))]
for who, cands in (("atriumwoman", ["woman-a", "woman-b"]), ("railman", ["man-a", "man-b"])):
    figs += [(f"{who} now", trim(built(who, "stand"))), ("front", trim(built(who, "front")))]
    for c in cands:
        figs += [(c, trim(Image.open(HERE / c / "east.png").convert("RGBA"))),
                 ("front", trim(Image.open(HERE / c / "south.png").convert("RGBA")))]
H = 80
W = sum(f.width + 10 for _, f in figs) + 10
out = Image.new("RGBA", (W, H + 14), (146, 182, 214, 255))
d = ImageDraw.Draw(out)
x = 10
for name, f in figs:
    out.alpha_composite(f, (x, H - f.height))
    d.text((x, H + 2), f"{f.height}", fill=(0, 0, 0, 255))
    x += f.width + 10
her_top = H - figs[0][1].height
for k in (0, 17):
    d.line([(0, her_top + k), (W, her_top + k)], fill=(255, 255, 0, 160))
out = out.resize((out.width * 4, out.height * 4), Image.NEAREST)
d = ImageDraw.Draw(out)
x = 10
for name, f in figs:
    d.text((x * 4, 2), name, fill=(0, 0, 0, 255))
    x += f.width + 10
out.save(HERE / "compare.png")
print([(n, f.size) for n, f in figs])
