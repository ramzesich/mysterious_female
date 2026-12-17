"""The security officer looking up the stairs (deck 5's forward flight up; the user, 2026-12-17: "He just stands there, looking up
(animation)"): `animate_image_pixminimax` from his `idle2`'s frame 1 back to itself, 16 frames, seed 1, 2 generations, job
9fc981ad-82e4-45bf-a4bc-d622809d9853. Frames 0 to 7 to `../../rival/gaze/` (from 8 on he turns to us: not used), the net's pole cut where
it rests: 13 px ahead of his feet, on the next step, 9 px over his soles.

    python assets/source/people/rival-raw/look-up/cut.py, then python tools/build_people.py"""
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
OUT = HERE.parent.parent / "rival" / "gaze"
OUT.mkdir(exist_ok=True)
SOLES, STEP, POLE = 78, 9, (57, 64)         # his soles' last row, a step's rise, the pole's columns
for i in range(8):
    m = Image.open(HERE / f"{i}.png").convert("RGBA")
    m.paste((0, 0, 0, 0), (POLE[0], SOLES - STEP + 1, POLE[1], m.height))
    m.save(OUT / f"{i}.png")
