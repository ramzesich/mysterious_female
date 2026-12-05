"""Row 86, the sleepwalker (a middle-aged bald man in the ship's white duvet, other pyjamas; the user, 2026-12-03): Bumbusik, the approved railman
and each try's side, front and back views on one floor line at the game's px, with each one's height; under it the
heads x6 against a ruler (a line every 4 px, the yellow one at 16; hers is 17).

    python compare.py        (from this folder)
Into compare.png (4x) and heads.png (6x).
"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT / "tools"))
import check_people as cp  # noqa: E402

meta, sheet, her = cp.load()


def trim(im):
    return im.crop(im.getbbox())


def built(name, view):
    return cp.frame(meta, sheet, meta["people"][name].get(view, meta["people"][name]["stand"]))


figs = [("HER", trim(her)), ("railman", trim(built("railman", "stand")))]
for c in "abc":
    for v in ("east", "south", "north"):
        figs.append((f"{c} {v}" if v == "east" else v, trim(Image.open(HERE / "tries" / c / f"{v}.png").convert("RGBA"))))
H = 80
W = sum(f.width + 10 for _, f in figs) + 10
out = Image.new("RGBA", (W, H + 14), (146, 182, 214, 255))
d = ImageDraw.Draw(out)
x = 10
for name, f in figs:
    out.alpha_composite(f, (x, H - f.height))
    d.text((x, H + 2), f"{f.height}", fill=(0, 0, 0, 255))
    x += f.width + 10
top = H - figs[0][1].height
for k in (0, 17):
    d.line([(0, top + k), (W, top + k)], fill=(255, 255, 0, 160))
out = out.resize((out.width * 4, out.height * 4), Image.NEAREST)
d = ImageDraw.Draw(out)
x = 10
for name, f in figs:
    d.text((x * 4, 2), name, fill=(0, 0, 0, 255))
    x += f.width + 10
out.save(HERE / "compare.png")

# Heads: side views only, the top 34 rows of each.
Z, w, h = 6, 40, 34
side = [figs[0], figs[1]] + [figs[2 + 3 * k] for k in range(3)]
hd = Image.new("RGB", (len(side) * w * Z, h * Z + 14), (150, 190, 220))
dd = ImageDraw.Draw(hd)
for k, (name, f) in enumerate(side):
    mid = f.width // 2
    im = Image.new("RGBA", (w, h))
    im.alpha_composite(f.crop((max(0, mid - w // 2), 0, min(f.width, mid + w // 2), h)), (max(0, w // 2 - mid), 0))
    hd.paste(im.resize((w * Z, h * Z), Image.NEAREST), (k * w * Z, 0), im.resize((w * Z, h * Z), Image.NEAREST))
    dd.text((k * w * Z + 2, h * Z + 1), f"{name}  {f.height} tall", fill=(0, 0, 0))
for y in range(0, h, 4):
    dd.line([(0, y * Z), (hd.width, y * Z)], fill=(255, 255, 0) if y == 16 else (120, 160, 190), width=2 if y == 16 else 1)
hd.save(HERE / "heads.png")
print([(n, f.size) for n, f in figs])
