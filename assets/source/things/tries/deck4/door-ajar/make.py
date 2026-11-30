"""49's door a little open (the user, 2026-11-30: "the door has to slightly open and close"; then, of my first one: "Study
how the door frame and the opened door look like in the towels case and do the same for the minibar case").

The towels' door is the game's plain ajar door (`door-cabin-ajar-bg`): the frame as the shut door's; in the opening the
room's light; the leaf in perspective, hinged at its right, its swung edge farther from us (shorter: rows 8 to 70 where
the hinge side runs 5 to 72), its top and foot slanting to it, a dark outline all round, a shaded strip of its thickness
along the hinge. The stewardess's door is the corridor's sticker door (`door-cabin-stickers-1-bg`, 36 x 74, its opening
x 3 to 32 from row 3, where the plain one's is x 4 to 29 from row 4). So: every pixel of the sticker door's opening takes
the plain ajar door's pixel at the same place (scaled across, a row up), what it is there (light, outline, the strip);
where that is the leaf's face, the sticker door's own leaf is drawn in, its handle and stickers, warped into the leaf's
shape column by column (across from the swung edge to the hinge, down from the leaf's top edge to its foot there). The
frame round the opening is the sticker door's own."""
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
sp, ap = stk.load(), ajar.load()
FACE = {(0xD7, 0x92, 0x6F), (0xB8, 0x7B, 0x6C)}           # the leaf's face and its inset lines
# The plain ajar leaf's face: its columns 9 to 27, each from its top edge to its foot.
cols = {}
for xp in range(9, 28):
    rows = [y for y in range(5, 73) if ap[xp, y][:3] in FACE]
    cols[xp] = (min(rows), max(rows))
out = stk.copy()
op = out.load()
for y in range(3, 74):
    for x in range(3, 33):
        xp = min(29, max(4, round(4 + (x - 3) * 25 / 29)))
        yp = min(73, y + 1)
        c = ap[xp, yp]
        # (inside the leaf's outline all is the sticker door's own leaf: the plain one's number plate and handle too)
        if xp in cols and cols[xp][0] <= yp <= cols[xp][1]:
            t, b = cols[xp]
            # (across by the target column itself, not the plain door's nearest: else columns repeat and skip)
            u = min(1, max(0, (4 + (x - 3) * 25 / 29 - 9) / 18))
            v = (yp - t) / max(1, b - t)
            op[x, y] = sp[round(4 + u * 27), round(4 + v * 69)]
        else:
            op[x, y] = c
out.save(HERE / "door-cabin-stickers-1-ajar-bg.png")
row = Image.new("RGBA", (36 * 4 + 12, 74), (236, 227, 207, 255))
for k, im in enumerate((get("door-cabin-bg"), ajar, stk, out)):
    row.alpha_composite(im, (k * 39, 0))
row.resize((row.width * 5, row.height * 5), Image.NEAREST).save(HERE / "compare-x5.png")
print(HERE / "compare-x5.png")
