"""Row 73's holiday granny on her mobility scooter (OS, the user, 2026-12-12): her approved pictures and clips into
assets/source/people/scooter/, every one on one 96 x 80 canvas, her wheels on row 78 (see tries/jobs.txt for the jobs).
Her west is her east mirrored (the game flips her). Her turn at each end of her lap is a flip, no clip (the user: "The
turn doesn't look good. Drop it").

    python assets/source/people/scooter-raw/export.py"""
from pathlib import Path
import shutil

R = Path(__file__).resolve().parent
O = R.parent / "scooter"
CLIPS = {"walk": ("raw/drive1", range(8)), "brake": ("raw/brake3", range(13)), "bite": ("raw/bite1", range(8))}
if O.exists():
    shutil.rmtree(O)
O.mkdir()
shutil.copy(R / "pad/east.png", O / "stand.png")
for name, (src, frames) in CLIPS.items():
    (O / name).mkdir()
    for k, i in enumerate(frames):
        shutil.copy(R / src / f"{i:02d}.png", O / name / f"{k}.png")
print(sorted(p.name for p in O.iterdir()))
