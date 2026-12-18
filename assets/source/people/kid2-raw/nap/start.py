"""The start pictures of the kid asleep in the pool deck's low chair (deck 11; the user, 2026-12-18): the game's own chair (`sunlounger`, as the
ship's sheet has it), and the same with his stand bent into it as a rough, both 64 x 64 on green at the game's size, the floor under row 58."""
import json
import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
sys.path.insert(0, str(ROOT / "tools"))
from build_people import people_sheet

GREEN, FLOOR, CHAIR_X = (0, 177, 64, 255), 58, 24


def frame_of(name):
    d = json.loads((ROOT / "assets/ship/ship.json").read_text(encoding="utf8"))["frames"]
    f = (d[name] if isinstance(d, dict) else next(q for q in d if q["filename"] == name))["frame"]
    return Image.open(ROOT / "assets/ship/ship.png").convert("RGBA").crop((f["x"], f["y"], f["x"] + f["w"], f["y"] + f["h"]))


def turned(im, a):
    q = im.resize((im.width * 4, im.height * 4), 0).rotate(a, expand=True, resample=0)
    q = q.resize((q.width // 4, q.height // 4), 0)
    return q.crop(q.getbbox())


chair = frame_of("sunlounger")
m = json.loads((ROOT / "assets/sprites/people.json").read_text(encoding="utf8"))
n = m["people"]["kid"]["stand"]
k = people_sheet().crop(((n % 36) * 80, (n // 36) * 80, (n % 36) * 80 + 80, (n // 36) * 80 + 80))
k = k.crop(k.getbbox())
body, legs = turned(k.crop((0, 0, 34, 34)), 28), turned(k.crop((4, 33, 26, 46)), 60)
for name, kid in (("chair", False), ("start", True)):
    c = Image.new("RGBA", (64, 64), GREEN)
    c.alpha_composite(chair, (CHAIR_X - chair.width // 2, FLOOR - chair.height))
    if kid:
        c.alpha_composite(legs, (CHAIR_X + 11, FLOOR - legs.height))
        c.alpha_composite(body, (CHAIR_X - 17, FLOOR - 9 - body.height))
    c.convert("RGB").save(HERE / f"{name}.png")
print(chair.size)
