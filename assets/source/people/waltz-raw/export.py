"""The approved frames into the people's source folder `../waltz/` (tools/build_people.py builds it): `stand` (their
standing picture with her feet), `waltz` (TL, 16, his skin and her feet mended), `dip` (into the dip, k1 frames 5 to 12,
his knee on the floor and the user's own edit of the held one), `miss` (TR, frames 0 to 11), `bite` (TY, 16).

    python assets/source/people/waltz-raw/export.py"""
from pathlib import Path
import shutil

D = Path(__file__).resolve().parent
OUT = D.parent / "waltz"
if OUT.exists():
    shutil.rmtree(OUT)
OUT.mkdir()
shutil.copy(D / "couple-feet.png", OUT / "stand.png")
for clip, src, frames in (("waltz", "waltz/w1-feet", range(16)), ("dip", "dip/k1-fixed", range(5, 13)),
                          ("miss", "miss/s1", range(12)), ("bite", "bite/e2", range(16))):
    (OUT / clip).mkdir()
    for k, i in enumerate(frames):
        shutil.copy(D / src / f"{i:02d}.png", OUT / clip / f"{k}.png")
print("ok")
