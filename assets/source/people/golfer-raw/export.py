"""Item 6's golfer on deck 9 (PO, the user, 2026-12-12): his approved pictures and clips into assets/source/people/golfer/,
every one on one 96 x 80 canvas, his feet on row 77 (see tries/jobs.txt for the jobs). His west is his east mirrored
(the game flips him).

    stand    his address (pad/east.png)        front, back   his south and north views (back: a load, her cry)
    putt     putt4-clean 0, 1, 1, 6-12 (2-5 turn him toward us: left out; 1 twice, the back of the stroke held)
    up       trans1, address to carrying the putter in one hand (played backwards: back to address)
    walk     walk3-mend 0-7 (frame 2's putter drawn back: mend_walk.py)
    pick     pick1, a bend to the floor at his toes and up (the ball out of the cup; a tangerine)
    juggle   juggle1, her dash (PD): startled, the putter up, fumbled, caught

    python assets/source/people/golfer-raw/export.py"""
from pathlib import Path
import shutil

R = Path(__file__).resolve().parent
O = R.parent / "golfer"
CLIPS = {"putt": ("raw/putt4-clean", [0, 1, 1, 6, 7, 8, 9, 10, 11, 12]), "up": ("raw/trans1", range(5)),
         "walk": ("raw/walk3-mend", range(8)), "pick": ("raw/pick1", range(13)), "juggle": ("raw/juggle1", range(13))}
if O.exists():
    shutil.rmtree(O)
O.mkdir()
shutil.copy(R / "pad/east.png", O / "stand.png")
shutil.copy(R / "pad/south.png", O / "front.png")
shutil.copy(R / "pad/north.png", O / "back.png")
for name, (src, frames) in CLIPS.items():
    (O / name).mkdir()
    for k, i in enumerate(frames):
        shutil.copy(R / src / f"{i:02d}.png", O / name / f"{k}.png")
print(sorted(p.name for p in O.iterdir()))
