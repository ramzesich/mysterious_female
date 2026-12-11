"""Row 63's towel-cape kid: his approved pictures and clips (2026-12-11) into assets/source/people/capekid/, every one on
one 96 x 80 canvas, his feet on row 78 (see jobs.txt for the PixelLab jobs).

    python assets/source/people/capekid-raw/export.py"""
from pathlib import Path
import shutil

R = Path(__file__).resolve().parent
O = R.parent / "capekid"
CLIPS = {"walk": ("raw/walk1", range(8)), "listen": ("raw/listen1", range(8)), "bite": ("raw/bite1", range(8)),
         "spin": ("raw/spin2-clean", range(13))}
if O.exists():
    shutil.rmtree(O)
O.mkdir()
shutil.copy(R / "pad/east.png", O / "stand.png")
shutil.copy(R / "pad/south.png", O / "front.png")
# (His back to us: at his door, listening; the same picture when he turns to his door for a load.)
shutil.copy(R / "raw/listen1/0.png", O / "back.png")
for name, (src, frames) in CLIPS.items():
    (O / name).mkdir()
    for k, i in enumerate(frames):
        shutil.copy(R / src / f"{i}.png", O / name / f"{k}.png")
print(sorted(p.name for p in O.iterdir()))
