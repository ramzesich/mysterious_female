"""The Sports Bar on deck 11, 202 to 210 m, made again after the user's photos of the real one (2026-12-15): the whole room as one picture in its two
states, closed (the screens and lights off, the shutter down, the stools and chairs up) and open, 384 x 128, its foot on the floor, into
assets/ship/sports-bar/. Put together by assets/source/ship/sports-bar/compose.py (its README has the jobs); its colours calmed here by the user's
choice, 11CD: "it's oversaturated with color". Played by src/world/sportsbar.js.

    python tools/build_sportsbar.py"""
import runpy
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets/ship/sports-bar"
SAT, WASH = 0.65, 0.12      # colours 35% weaker, then washed 12% toward the room's own wall


def tone(im):
    a = np.asarray(im.convert("RGB")).astype(float)
    grey = (a @ np.array([0.299, 0.587, 0.114]))[..., None]
    a = grey + (a - grey) * SAT
    wall = np.median(a[40:80, 9:37].reshape(-1, 3), axis=0)
    return Image.fromarray(np.clip(a * (1 - WASH) + wall * WASH + 0.5, 0, 255).astype(np.uint8)), [int(v) for v in wall]


made = runpy.run_path(str(ROOT / "assets/source/ship/sports-bar/compose.py"))
OUT.mkdir(parents=True, exist_ok=True)
for state in ("closed", "open"):
    im, wall = tone(made[f"bare_{state}"].crop((0, 0, 384, 128)))
    im.save(OUT / f"{state}.png")
    print("wrote", f"assets/ship/sports-bar/{state}.png", im.size, "its wall", wall)
