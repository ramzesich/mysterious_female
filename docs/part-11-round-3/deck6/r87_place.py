"""Row 87: the place, marked on the game's own picture of deck 6, 34 to 50 m (`tools/walk.py strip 6 34 50 --name r87`):
the sticker door, the jet's reach as the plan has it (40.9 to 42.9 m, under the robot's top, 49 px), the robot's lane
and the deck above's tag kids. -> r87-place.png (2x)"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "tools"))
import walk  # noqa: E402

base = Image.open(walk.OUT / "r87-strip.png").convert("RGB")
x0 = walk.x_of(34)
P = lambda m: round(walk.x_of(m) - x0)
F = walk.TOP
Z = 2
big = base.resize((base.width * Z, base.height * Z), Image.NEAREST)
d = ImageDraw.Draw(big)
def lab(x, y, t, c):
    w = d.textlength(t)
    d.rectangle((x - 2, y - 1, x + w + 2, y + 10), fill=(0, 0, 0)); d.text((x, y), t, fill=c)
# the jet: from the door's edge aft, 2 m, at about her knees, under the robot's top
y = (F - 22) * Z
d.line((P(40.9) * Z, y, P(42.9) * Z, y + 6), fill=(90, 170, 255), width=4)
d.line((P(40.9) * Z, (F - 49) * Z, P(46) * Z, (F - 49) * Z), fill=(255, 220, 0), width=1)
lab(P(42.95) * Z + 4, y - 4, "the jet, 40.9 to 42.9 m, 1.2 s every ~4.5 s", (90, 170, 255))
lab(P(43.5) * Z, (F - 49) * Z - 14, "the robot's top, 49 px", (255, 220, 0))
lab(P(40.3) * Z, 6, "the sticker door, 40.9 m", (255, 255, 255))
lab(P(47.2) * Z, 6, "the maid's door, 48.9 m", (200, 200, 200))
d.line((P(34) * Z, (F + 14) * Z, P(46) * Z, (F + 14) * Z), fill=(255, 120, 120), width=3)
lab(P(36) * Z, (F + 14) * Z - 14, "the robot's lane (to 46 m, its own row)", (255, 120, 120))
big.save(HERE / "r87-place.png")
print(HERE / "r87-place.png")
