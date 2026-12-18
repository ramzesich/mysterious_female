"""The security officer searching the sun deck's floor (deck 12, `riv_sundeck`; the user's 7A, 2026-12-18: "He needs a new animation"; until then
`peek`, down on his knees and up again every two seconds): he stays on his hands and knees, looks along the floor, turns to us, lifts his head and listens.

Two `animate_image_pixminimax` clips, 16 frames each, seed 5, from `assets/source/horn/starts/rival-kneel.png` (his `peek`'s frame 4, which the horn's
scene starts him from) back to itself, 128 x 128 on green; billed to credits, 0.19 dollars for the two:
- `look-s5/`   job aeded9bf-f09c-47a6-92f7-fda3588385c7 (his head down, along the floor, to us, back)
- `listen-s5/` job d16da57c-ba6e-4bbf-8b23-859f91f44528 (his head up, held, back)
Cut out of the green, in his sheet's colours, into `../../rival/floor/`: 0 to 15 the first's frames, 16 to 23 the second's 1 to 4, 8, 13 to 15. Their order
and holds: `search` in tools/cast.py.

    python assets/source/people/rival-raw/search/cut.py, then tools/build_people.py and tools/build_heads.py"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[4] / "tools"))
import build_horn as H

OUT = HERE.parent.parent / "rival" / "floor"
OUT.mkdir(exist_ok=True)
COLOURS = H.sheet_colours("rival")


def cut(p):
    a = np.array(Image.open(p).convert("RGBA")).astype(int)
    green = (a[..., 1] - np.maximum(a[..., 0], a[..., 2])) > 40
    a[green] = 0
    a[~green, 3] = 255
    return H.recolour(H.clean(Image.fromarray(a.astype("uint8"), "RGBA"), least=4), COLOURS)


kneel = cut(HERE / "look-s5/00.png").getbbox()
peek = Image.open(OUT.parent / "peek/4.png").convert("RGBA")
at = peek.getchannel("A").point(lambda v: 255 if v > 127 else 0).getbbox()
dx, dy = kneel[0] - at[0], kneel[1] - at[1]         # (each frame where `peek`'s frame 4 stands in its canvas)
frames = [("look-s5", i) for i in range(16)] + [("listen-s5", i) for i in (1, 2, 3, 4, 8, 13, 14, 15)]
for n, (clip, i) in enumerate(frames):
    cut(HERE / clip / f"{i:02d}.png").crop((dx, dy, dx + peek.width, dy + peek.height)).save(OUT / f"{n}.png")
print(len(frames), "frames, moved by", dx, dy, kneel, at)
