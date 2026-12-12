"""Item 6 two golfer tries beside Bumbusik on one floor line, as built (shrunk by the people build's own rule):
docs/part-11-round-3/deck9/r6-tries.png."""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image, ImageDraw  # noqa: E402
from build_people import shrunk  # noqa: E402
from palettize import palettize  # noqa: E402
import json  # noqa: E402

T = ROOT / "assets/source/people/golfer-raw/tries"
SCALE = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0
her = Image.open(ROOT / "assets/sprites/her.png").convert("RGBA")
cell = json.load(open(ROOT / "assets/sprites/her.json"))["cell"]
stand = her.crop((0, 0, cell, cell))
stand = stand.crop(stand.getbbox())
figs = [("her", stand)]
for n in ("A", "B"):
    for d in ("east", "west", "south", "north"):
        im = shrunk(palettize(Image.open(T / f"{n}-{d}.png").convert("RGBA")), SCALE)
        figs.append((f"{n} {d}", im.crop(im.getbbox())))
gap = 10
W = sum(f.width for _, f in figs) + gap * (len(figs) + 1)
H = max(f.height for _, f in figs) + 12
c = Image.new("RGBA", (W, H), (236, 226, 196, 255))
x = gap
for _, f in figs:
    c.alpha_composite(f, (x, H - 4 - f.height))
    x += f.width + gap
Z = 5
big = c.resize((W * Z, H * Z), Image.NEAREST)
d = ImageDraw.Draw(big)
x = gap
for name, f in figs:
    d.text((x * Z, 4), f"{name} {f.height}px", fill=(0, 0, 0))
    x += f.width + gap
d.line([(0, (H - 4) * Z), (W * Z, (H - 4) * Z)], fill=(120, 90, 60), width=2)
big.convert("RGB").save(Path(__file__).parent / "r6-tries.png")
print([(n, f.size) for n, f in figs])
