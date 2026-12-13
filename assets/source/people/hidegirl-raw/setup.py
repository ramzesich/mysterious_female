"""Deck 10's girl at hide-and-seek (10AL, 10AO; the user, 2026-12-13, every picture and clip approved: README.md): her approved
pictures and clips into her people folder `../hidegirl/`, every one on one 64 x 64 canvas at her size in the game (40 px).

    python assets/source/people/hidegirl-raw/setup.py      then tools/build_people.py, tools/build_heads.py
"""
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
R = HERE / "raw"
DST = HERE.parent / "hidegirl"
CLIPS = {
    "sneak": [R / "sneak-1" / f"{i}.png" for i in range(8)],          # (0 her crouch on her toes, where she stops)
    "hush": [R / "hush-4-cut11.png"],                                 # (facing us, on her toes, a finger at her lips)
    "peek": [R / "peek-2" / f"{i}.png" for i in range(1, 7)],         # (her face to us, big eyes)
    "start": [R / "start-1" / f"{i}.png" for i in range(1, 8)],
    "look": [R / "look-2" / f"{i}.png" for i in range(1, 4)],         # (her head bowed, looking down)
}


def main():
    if DST.exists():
        shutil.rmtree(DST)
    DST.mkdir()
    shutil.copy(HERE / "pad" / "east.png", DST / "stand.png")
    shutil.copy(HERE / "pad" / "north.png", DST / "back.png")
    for clip, files in CLIPS.items():
        (DST / clip).mkdir()
        for i, f in enumerate(files):
            shutil.copy(f, DST / clip / f"{i}.png")
    print("wrote", DST)


if __name__ == "__main__":
    main()
