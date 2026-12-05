"""Row 86: where his round's forward (left) end could go, marked on the game's own picture of deck 6's corridor, 50 to
64.5 m (`tools/walk.py strip 6 50 70 --name r86`), the approved aft end (62.65 m), his door ajar and the pillows drawn as
in the rough. -> r86-left-end.png (2x)"""
import json
import sys
import importlib.util
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "tools"))
import walk  # noqa: E402

spec = importlib.util.spec_from_file_location("r", HERE / "r86_rough.py"); r = importlib.util.module_from_spec(spec); spec.loader.exec_module(r)
base = Image.open(walk.OUT / "r86-strip.png").convert("RGB")
x0 = walk.x_of(50)
P = lambda m: round(walk.x_of(m) - x0)
atlas = Image.open(r.ROOT / "assets/ship/ship.png").convert("RGBA")
g = json.loads((r.ROOT / "assets/ship/ship.json").read_text(encoding="utf8"))["frames"]["door-cabin-ajar-bg"]["frame"]
aj = atlas.crop((g["x"], g["y"], g["x"] + g["w"], g["y"] + g["h"])); base.paste(aj, (P(r.DOOR) - aj.width // 2, r.FLOOR - aj.height), aj)
wall = base.getpixel((P(r.DOOR - 1.6), r.FLOOR - 70))
D = ImageDraw.Draw(base); wsh = lambda c: tuple(int(v * 0.8 + wc * 0.2) for v, wc in zip(c, wall))
r.pillows(D, P(r.DOOR) - 36, wsh)
img = base.crop((0, 0, P(64.6), base.height))
Z = 2
big = img.resize((img.width * Z, img.height * Z), Image.NEAREST)
d = ImageDraw.Draw(big)
F = r.FLOOR * Z
def mark(m, text, col, row):
    x = P(m) * Z
    d.line((x, F - 150, x, F + 8), fill=col, width=2)
    r.plate(d, (x + 3, F - 150 + row * 14), text, col)
# His approved aft end, and the turn points to choose from (his middle where he turns; his arms reach 21 px ahead).
mark(r.AFT_TURN, f"aft end {r.AFT_TURN:.2f} m (approved)", (0, 200, 0), 0)
mark(r.FWD_TURN, f"now {r.FWD_TURN:.2f} m", (200, 200, 200), 1)
for k, (m, lab) in enumerate([(55.4, "A 55.4 m: round 7.3 m"), (52.9, "B 52.9 m: round 9.8 m"), (51.5, "C 51.5 m: round 11.2 m (the plan's first)")]):
    mark(m, lab, (255, 220, 0), 2 + k)
d.text((4, big.height - 14), "deck 6, 50 to 64.5 m; his door 60.9 m (ajar), the pillows by it; the maid's open door at 48.9 m is just off the left edge", fill=(0, 0, 0))
big.save(HERE / "r86-left-end.png")
