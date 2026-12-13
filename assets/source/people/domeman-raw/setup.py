"""Deck 10's man photographing the dome (row "the man photographing the dome", 10AE and 10AJ; the user, 2026-12-13, every
picture and clip approved: README.md): his approved clips into his people folder `../domeman/`, every one on one 80 x 80
canvas as PixMiniMax gave it (frame 0 its input, the last the pinned end).

    python assets/source/people/domeman-raw/setup.py      then tools/build_people.py, tools/build_heads.py
"""
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
T = HERE / "tries"
DST = HERE.parent / "domeman"
CLIPS = {
    # (Backwards: the generated two steps forward played the other way, which is a walk backwards to the px; 0 his lean.)
    "shuffle": ("shuffle-2", (0, 7, 6, 5, 4, 3, 2, 1)),
    # (The camera down to his belt on its strap; `offer`: and his other hand held out. Played backwards, it goes up again.)
    "lower": ("lower-2", range(0, 7)),
    "offer": ("lower-2", range(7, 13)),
    "walk": ("walk-1", range(0, 8)),
    "topple": ("topple-4", range(1, 12)),
    "bite": ("bite-1", range(0, 8)),
}


def main():
    if DST.exists():
        shutil.rmtree(DST)
    DST.mkdir()
    shutil.copy(T / "lower-2" / "6.png", DST / "stand.png")          # upright, the camera at his belt
    shutil.copy(HERE / "old" / "back.png", DST / "back.png")         # his back, as it was (a load near)
    for clip, (src, picks) in CLIPS.items():
        (DST / clip).mkdir()
        for i, k in enumerate(picks):
            shutil.copy(T / src / f"{k}.png", DST / clip / f"{i}.png")
    print("wrote", DST)


if __name__ == "__main__":
    main()
