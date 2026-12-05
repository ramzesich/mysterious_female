"""The new kid (try B) at the game's scale (0.76, the old kid's 45 px) on one floor line beside the old kid, the Splash
Academy's king and knight and her standing, a line every 4 px. -> compare.png (x4)"""
import json
import sys
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from build_people import shrunk  # noqa: E402

m = json.loads((ROOT / "assets/sprites/people.json").read_text(encoding="utf8"))
sh = Image.open(ROOT / "assets/sprites/people.png").convert("RGBA")
C, cols = m["cell"], m["cols"]
cell = lambda n: sh.crop(((n % cols) * C, (n // cols) * C, (n % cols) * C + C, (n // cols) * C + C))
her = json.loads((ROOT / "assets/sprites/her.json").read_text(encoding="utf8"))
hs = Image.open(ROOT / "assets/sprites/her.png").convert("RGBA")
fr = her["frames"][0]["frame"] if isinstance(her.get("frames"), list) else None
figs = []
new = shrunk(Image.open(HERE / "tries/B/east.png").convert("RGBA"), 0.76)
figs.append(("new B", new))
for name in ("kid", "splash_king", "splash_knight"):
    figs.append((name, cell(m["people"][name]["stand"])))
H = 84
W = Image.new("RGBA", (70 * (len(figs) + 1), H), (233, 223, 204, 255))
for i, (n, f) in enumerate(figs):
    b = f.getbbox()
    part = f.crop(b)
    W.alpha_composite(part, (i * 70 + 35 - part.width // 2, H - 4 - part.height))
    print(n, "height", b[3] - b[1])
# her standing: the first cell of her sheet
cellw = 84
hp = hs.crop((0, 0, cellw, cellw)); b = hp.getbbox(); part = hp.crop(b)
W.alpha_composite(part, (len(figs) * 70 + 35 - part.width // 2, H - 4 - part.height))
print("her height", b[3] - b[1])
Z = 4
big = W.convert("RGB").resize((W.width * Z, H * Z), Image.NEAREST)
d = ImageDraw.Draw(big)
for y in range(H - 4, 0, -4):
    d.line((0, y * Z, big.width, y * Z), fill=(150, 170, 200) if (H - 4 - y) % 16 else (60, 90, 160), width=1)
for i, (n, f) in enumerate(figs + [("her", None)]):
    d.text((i * 70 * Z + 6, 4), n, fill=(0, 0, 0))
big.save(HERE / "compare.png")
