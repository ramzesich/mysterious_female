"""The two pictures the clips are pinned to, 64 x 64 on one green: him asleep in the game's chair (`asleep.png`: `nap.png`, cut from `still-a-s7.png`, over
`chair.png`) and standing before it with his back to it (`standing.png`: his built stand, his soles on the same floor, row 58)."""
import json
import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[4] / "tools"))
from build_people import people_sheet

STAND_X = 28            # his stand's left edge: his shoes at the chair's foot (the whole of him, 34 px wide, inside the picture)
chair = Image.open(HERE / "chair.png").convert("RGBA")
a = chair.copy()
a.alpha_composite(Image.open(HERE / "nap.png").convert("RGBA"))
a.convert("RGB").save(HERE / "asleep.png")
n = json.loads((HERE.parents[4] / "assets/sprites/people.json").read_text(encoding="utf8"))["people"]["kid"]["stand"]
k = people_sheet().crop(((n % 36) * 80, (n // 36) * 80, (n % 36) * 80 + 80, (n // 36) * 80 + 80))
box = k.getbbox()
s = chair.copy()
s.alpha_composite(k.crop(box), (STAND_X, 58 - (box[3] - box[1])))
s.convert("RGB").save(HERE / "standing.png")
print("stand in its cell", box)
