"""The Viking's approved clips (2026-12-02; the user: "Approved", after r81-both.gif) into his people folder,
assets/source/people/viking/, as tools/build_people.py reads them: `stand.png` (his side view, the swap's), `front.png`
(facing us), and a folder of frames per clip, from clips-clean/ (clean.py, then dangle.py). Frames left out are the
generator's repeats at a clip's start (the cry's 0-1, the east lift's 0-2) and the walk's last (its first again).
Run from this folder after clean.py and dangle.py: python export.py
"""
import shutil
from pathlib import Path

OUT = Path("../viking")
CLIPS = {
    "walk": ("walk", range(0, 8)), "walk-w": ("walk-w", range(0, 8)),
    "start": ("start", None), "start-w": ("start-w", None), "stop": ("stop", None), "stop-w": ("stop-w", None),
    "turn-e": ("turn-e", None), "turn-w": ("turn-w", None),
    # (The cry's 4, the axe at its highest, is 82 px tall: the people's cells are 80, and its tip was cut. Left out.)
    "cry": ("cry", [2, 3, 5, 6, 7, 8]),
    "guard-a": ("guard-a", None), "guard-b": ("guard-b", None), "guard-wa": ("guard-wa", None), "guard-wb": ("guard-wb", None),
    "catch-a": ("catch-a", None), "catch-b": ("catch-b", None), "catch-wa": ("catch-wa", None), "catch-wb": ("catch-wb", None),
    "chop": ("chop", None), "chop-w": ("chop-w", None),
    "lift": ("lift", range(3, 9)), "lift-w": ("lift-w", None),
    "lower": ("lower", None), "lower-w": ("lower-w", None),
}

if OUT.exists():
    shutil.rmtree(OUT)
OUT.mkdir(parents=True)
shutil.copy("stand96.png", OUT / "stand.png")
shutil.copy("front96.png", OUT / "front.png")
for name, (src, picks) in CLIPS.items():
    fs = sorted(Path("clips-clean", src).glob("*.png"), key=lambda p: int(p.stem))
    if picks is not None:
        fs = [fs[i] for i in picks]
    (OUT / name).mkdir()
    for i, f in enumerate(fs):
        shutil.copy(f, OUT / name / f"{i}.png")
    print(name, len(fs))
