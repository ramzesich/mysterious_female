"""Row 73's granny: her built `bite` frames (the people sheet's own cells, 80 x 80) enlarged 8x on a grid, each column and row
labelled in `FISTS` terms (px ahead of the cell's middle, px up from its bottom edge), to set the fruit in her hand by eye:
hands.png. With --fists, the fruit (origin 0.5, 0.6, as the game sets it) laid at each frame's `FISTS` (people.js): fists.png.

    python assets/source/people/scooter-raw/hands.py [--fists]"""
import json, re, sys
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(HERE.parent / "tries-eat"))
import fists as F  # noqa: E402

m = json.load(open(ROOT / "assets/sprites/people.json"))
sheet = Image.open(ROOT / "assets/sprites/people.png").convert("RGBA")
cell, cols = m["cell"], m["cols"]
frames = m["people"]["scooter"]["anims"]["bite"]
X0, X1, Y0, Y1 = 26, 50, 28, 56      # the crop, cell px
Z = 12
fists = None
if "--fists" in sys.argv:
    src = (ROOT / "src/world/people.js").read_text(encoding="utf8")
    fists = json.loads(re.search(r"\n    scooter: (\[\[.*?\]\]),", src).group(1))
tiles = []
for i, f in enumerate(frames):
    c = sheet.crop(((f % cols) * cell, (f // cols) * cell, (f % cols + 1) * cell, (f // cols + 1) * cell))
    if fists:
        fx, fy = fists[i]
        pic = F.BITES[0 if i < 3 else 1 if i < 6 else 2]
        c.alpha_composite(pic, (cell // 2 + fx - 5, cell - fy - 6))
    bg = Image.new("RGBA", c.size, (236, 226, 196, 255))
    bg.alpha_composite(c)
    t = bg.crop((X0, Y0, X1, Y1)).resize(((X1 - X0) * Z, (Y1 - Y0) * Z), Image.NEAREST).convert("RGB")
    d = ImageDraw.Draw(t)
    for x in range(X0, X1):
        d.line([((x - X0) * Z, 0), ((x - X0) * Z, t.height)], fill=(200, 200, 200) if (x - cell // 2) % 5 else (90, 90, 255))
    for y in range(Y0, Y1):
        d.line([(0, (y - Y0) * Z), (t.width, (y - Y0) * Z)], fill=(200, 200, 200) if (cell - y) % 5 else (90, 90, 255))
    for x in range(X0, X1):
        if (x - cell // 2) % 2 == 0:
            d.text(((x - X0) * Z + 1, 1), str(x - cell // 2), fill=(0, 0, 160))
    for y in range(Y0, Y1):
        if (cell - y) % 2 == 0:
            d.text((1, (y - Y0) * Z + 1), str(cell - y), fill=(0, 0, 160))
    d.text((t.width - 30, t.height - 12), f"f{i}", fill=(160, 0, 0))
    tiles.append(t)
w, h = tiles[0].size
out = Image.new("RGB", (4 * (w + 6), 2 * (h + 6)), (255, 255, 255))
for i, t in enumerate(tiles):
    out.paste(t, ((i % 4) * (w + 6), (i // 4) * (h + 6)))
out.save(HERE / ("fists.png" if fists else "hands.png"))
