"""10F: the bedmaker's sheet loop cut out of its green set (`rough.py`'s set: green above row 100, the floor band from
it). Her feet are on row 99 in every frame; the canvas's column 160 is her cell's middle (the doorway's middle in the
game). Writes `clips/shake/<i>.png` (frames 0 to 23: the 24th is the 0th again, the loop pinned to its start).

    python assets/source/people/bedmaker-raw/sheet/cut.py [try]      (try: the folder under tries/, `loop-s5` by default)
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
FLOOR = 100


def cut(img):
    a = np.array(img.convert("RGBA"))
    r, g, b = (a[..., i].astype(int) for i in range(3))
    green = (g > r + 40) & (g > b + 40)
    a[green, 3] = 0
    a[FLOOR:, :, 3] = 0
    # (The set's green mixed into the sheet's outline: 807 px over the 24 frames, a dark green fringe on its top edge.
    # Her uniform's teal has its blue as high as its green, so only a green above both is taken back to grey.)
    r, g, b = (a[..., i].astype(int) for i in range(3))
    fringe = (a[..., 3] > 0) & (g > np.maximum(r, b) + 10)
    a[..., 1] = np.where(fringe, np.maximum(r, b), g)
    return Image.fromarray(a)


if __name__ == "__main__":
    src = HERE / "tries" / (sys.argv[1] if len(sys.argv) > 1 else "loop-s5")
    out = HERE / "clips" / "shake"
    out.mkdir(parents=True, exist_ok=True)
    for i in range(24):
        cut(Image.open(src / f"{i}.png")).save(out / f"{i}.png")
    print("wrote", out, "24 frames")
