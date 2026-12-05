"""Row 86: the sleepwalker made afresh with the duvet piled on his head (h1, h2: pro, try b's style, 96 px canvas), beside
try b and her standing, on one floor line at the game's px, and her at the top of her jump (feet 65 px up).
-> fresh-check.png (4x)"""
import json
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
m = json.loads((ROOT / "assets/sprites/her.json").read_text(encoding="utf8"))
sheet = Image.open(ROOT / "assets/sprites/her.png").convert("RGBA")
cw, ch = m["cell"] if isinstance(m["cell"], list) else (m["cell"], m["cell"])
cols = m["cols"]
cell = lambda k: (lambda c: c.crop(c.getbbox()))(sheet.crop(((k % cols) * cw, (k // cols) * ch, (k % cols + 1) * cw, (k // cols + 1) * ch)))
apex, stand = cell(m["anims"]["apex"][0]), cell(m["anims"]["stand"][0] if "stand" in m["anims"] else 0)
trim = lambda p: (lambda im: im.crop(im.getbbox()))(Image.open(p).convert("RGBA"))
figs = [("her", stand), ("b", trim(HERE / "tries/b/east.png"))]
for t in ("h1", "h2"):
    for v in ("east", "south", "north"):
        figs.append((f"{t} {v}", trim(HERE / "tries" / t / f"{v}.png")))
FLOOR = 110
W = sum(f.width + 8 for _, f in figs) + 60
out = Image.new("RGBA", (W, FLOOR + 14), (232, 222, 202, 255))
d = ImageDraw.Draw(out)
d.rectangle((0, FLOOR, W, FLOOR + 3), fill=(70, 75, 120, 255))
x = 6
for name, f in figs:
    out.alpha_composite(f, (x, FLOOR - f.height))
    d.text((x, FLOOR + 4), f"{name} {f.height}", fill=(0, 0, 0, 255))
    x += f.width + 8
out.alpha_composite(apex, (x + 4, FLOOR - 65 - apex.height))
d.line((0, FLOOR - 65, W, FLOOR - 65), fill=(0, 160, 255, 255))
out.resize((out.width * 4, out.height * 4), Image.NEAREST).save(HERE / "fresh-check.png")
