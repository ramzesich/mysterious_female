"""49's door a little open (the user, 2026-11-30: "when they stop and face the door, the door has to slightly open and
close"): the stewardess's door is the corridor's sticker door `door-cabin-stickers-1-bg`, a picture of its own (36 x 74,
its frame kept, its leaf from x 3 to 32 with the outline), so its ajar picture is made on it, as the game's plain ajar
door (`door-cabin-ajar-bg`, 34 x 74) is made on the plain door: the leaf hinged at its right, its handle side swung in
by a sixth of its width, the room's light in the gap and in the wedges at the leaf's top and foot.

- the leaf: the sticker door's own leaf, its columns narrowed from 3..32 to 8..32 (each column its nearest);
- the gap (columns 3 to 7) and the wedges: the plain ajar door's own pixels, from its gap (columns 4 to 8) and the same
  place along its leaf (its leaf 8..29 against this one's 8..32)."""
import json
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[6]
HERE = Path(__file__).parent
m = json.load(open(ROOT / "assets/ship/ship.json"))["frames"]
sh = Image.open(ROOT / "assets/ship/ship.png").convert("RGBA")


def get(n):
    f = m[n]["frame"]
    return sh.crop((f["x"], f["y"], f["x"] + f["w"], f["y"] + f["h"]))


stk, ajar = get("door-cabin-stickers-1-bg"), get("door-cabin-ajar-bg")
out = stk.copy()
sp, ap, op = stk.load(), ajar.load(), out.load()
GAP = (0xF5, 0xF4, 0x9E)
for y in range(4, 74):
    for x in range(3, 8):                       # the gap, from the plain ajar door's
        op[x, y] = ap[x + 1, y]
    for x in range(8, 33):
        xs = round(32 - (32 - x) * 29 / 24)       # the leaf, narrowed
        xa = round(8 + (x - 8) * 21 / 24)         # the same place on the plain ajar leaf
        wedge = ap[xa, y][:3] == GAP and (y < 6 or y > 66)
        op[x, y] = ap[xa, y] if wedge else sp[xs, y]
out.save(HERE / "door-cabin-stickers-1-ajar-bg.png")
row = Image.new("RGBA", (36 * 3 + 8, 74), (236, 227, 207, 255))
for k, im in enumerate((stk, out, ajar)):
    row.alpha_composite(im, (k * 39, 0))
row.resize((row.width * 5, row.height * 5), Image.NEAREST).save(HERE / "compare-x5.png")
print(HERE / "compare-x5.png")
