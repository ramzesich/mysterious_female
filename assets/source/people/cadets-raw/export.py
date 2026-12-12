"""The approved frames into the people's source folders `../cadet_m/` (UA, his throw UD) and `../cadet_f/` (UC, her throw
UG): `throw`, 13 frames (the plane out of the pocket at 8 to 12 and 0, the release at 3, the pocket at 7 (him) or 8
(her)); `stand` the pocket frame, where each waits.

    python assets/source/people/cadets-raw/export.py"""
from pathlib import Path
import shutil

D = Path(__file__).resolve().parent
for who, src, pocket in (("cadet_m", "throw/tm2-ui", 7), ("cadet_f", "throw/tf2-ui", 8)):
    out = D.parent / who
    if out.exists():
        shutil.rmtree(out)
    (out / "throw").mkdir(parents=True)
    for i in range(13):
        shutil.copy(D / src / f"{i:02d}.png", out / "throw" / f"{i}.png")
    shutil.copy(D / src / f"{pocket:02d}.png", out / "stand.png")
print("ok")
