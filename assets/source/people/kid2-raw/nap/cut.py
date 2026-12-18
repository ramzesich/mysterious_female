"""The kid asleep in the pool deck's low chair (deck 11; 11KC, the user, 2026-12-18): his two clips cut out of the green and off the chair, which is the
game's own, into `assets/source/people/kid_nap/`: `sit` (from his stand at the chair's foot into it, awake, his head sinking) and `sleep` (a breath). At
the game's size (not shrunk as his other clips are), on his own sheet's colours. The jobs: `README.md`.

    python assets/source/people/kid2-raw/nap/cut.py, then tools/build_people.py and tools/build_heads.py"""
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[4] / "tools"))
import build_horn as H

OUT = HERE.parent.parent / "kid_nap"
COLOURS = H.sheet_colours("kid")
CHAIR = np.array(Image.open(HERE / "chair.png").convert("RGB")).astype(int)
BARE = np.abs(CHAIR - CHAIR[0, 0]).sum(2) < 10
HOLES = ((19, 46, 28, 50), (31, 52, 38, 57))         # the chair's two openings, by its armrest and its foot: nothing of him shows in them once he sits


def cut(path, sat):
    a = np.array(Image.open(path).convert("RGB")).astype(int)
    ground = np.abs(a - np.median(a[:6].reshape(-1, 3), axis=0)).sum(2) < 24
    him = ~ground & (BARE | (np.abs(a - CHAIR).sum(2) > 70))
    if sat:
        for x0, y0, x1, y1 in HOLES:
            him[y0:y1, x0:x1] &= ~BARE[y0:y1, x0:x1]
    o = np.dstack([a, np.where(him, 255, 0)]).astype("uint8")
    o[~him] = 0
    return H.recolour(H.clean(Image.fromarray(o, "RGBA"), largest=True), COLOURS)


SIT = [("sit-s11", i) for i in range(12)] + [("sit-s5", 14)] + [("sit-s11", i) for i in (12, 13)]
SLEEP = [("breathe-s5", i) for i in (0, 6, 3, 4)]       # (out, between, in)
if __name__ == "__main__":
    shutil.rmtree(OUT, ignore_errors=True)
    for clip, frames in (("sit", SIT), ("sleep", SLEEP)):
        (OUT / clip).mkdir(parents=True)
        for n, (try_, i) in enumerate(frames):
            cut(HERE / try_ / f"{i:02d}.png", clip == "sleep" or n >= 6).save(OUT / clip / f"{n}.png")
    shutil.copy(OUT / "sit/0.png", OUT / "stand.png")
