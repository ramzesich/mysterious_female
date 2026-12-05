"""The sleepwalker's approved clips into the people's sources (row 86, 2026-12-05): each clip cut to an 80 px window of
its 96 px canvas that holds all its frames (`WIN`, the window's left column; the mover places him by it: his axis, the
canvas's column 48, is the generator's mirror line, so the game's flip and the turn's mirrored end agree), into
assets/source/people/sleepwalker/: `stand.png` (the walk's first pose), walk (8, one shuffling step), turn (7: the turn
through facing us, its last frame the walk's pose mirrored left out), wake (12: the start and the yawn, to facing us),
aside (1: drowsy, facing us), doze (7: back asleep, to his walk; its last frame, the walk's pose, left out), home (8: awake
and yawning, two steps). Built by tools/build_people.py in his own colours (`own_colours` in tools/cast.py).
    python to_people.py   ->  also win.json (the windows, read by tools/population.py's `SLEEPERS`)"""
import json
import shutil
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[1] / "sleepwalker"
RAW = HERE / "raw"
CLIPS = {"walk": [RAW / "walk-1" / f"{i}.png" for i in range(8)],
         "turn": [RAW / "turn-1" / f"{i}.png" for i in range(1, 8)],
         "wake": [RAW / "wake-1" / f"{i}.png" for i in range(1, 13)],
         "aside": [HERE / "aside" / "aside-1.png"],
         "doze": [RAW / "doze-1" / f"{i}.png" for i in range(1, 8)],
         "home": [RAW / "home-1" / f"{i}.png" for i in range(8)]}


def window(paths):
    bbs = [Image.open(p).getbbox() for p in paths]
    lo, hi = min(b[0] for b in bbs), max(b[2] for b in bbs)
    assert hi - lo <= 80, (paths[0], lo, hi)
    return max(0, min(16, lo - (80 - (hi - lo)) // 2))


if __name__ == "__main__":
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    win = {}
    for name, paths in CLIPS.items():
        a = win[name] = window(paths)
        (OUT / name).mkdir()
        for k, p in enumerate(paths):
            Image.open(p).convert("RGBA").crop((a, 0, a + 80, 96)).save(OUT / name / f"{k}.png")
    Image.open(CLIPS["walk"][0]).convert("RGBA").crop((win["walk"], 0, win["walk"] + 80, 96)).save(OUT / "stand.png")
    (HERE / "win.json").write_text(json.dumps(win), encoding="utf8")
    print(win)
