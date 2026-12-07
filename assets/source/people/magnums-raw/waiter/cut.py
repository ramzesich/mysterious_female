"""Magnum's cocktail waiter (row 32) into his people folder, assets/source/people/cocktailwaiter/: his side view
(side.png) and back view (back-b.png); `walk`, try A's frames 1 to 8; `serve`, his stop at a table, 21 frames at 8 a
second (serve/0 to 4, the glass taken and brought down in front of him; 4 held 0.6 s; 5, his hand back at his side, held);
`scratch`, try B's 0 (the user's own picture of him with his hand empty, side-empty-by-hand.png) to 16.

    python assets/source/people/magnums-raw/waiter/serve.py    (first)
    python assets/source/people/magnums-raw/waiter/cut.py      (then tools/build_people.py, tools/build_heads.py)"""
import shutil
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[1] / "cocktailwaiter"
SERVE = [0, 1, 2, 3, 4] + [4] * 5 + [5] * 11


def put(paths, clip):
    d = OUT / clip
    d.mkdir(parents=True, exist_ok=True)
    for i, p in enumerate(paths):
        shutil.copy(p, d / f"{i}.png")


def main():
    OUT.mkdir(exist_ok=True)
    shutil.copy(HERE / "side.png", OUT / "stand.png")
    shutil.copy(HERE / "back-b.png", OUT / "back.png")
    put([HERE / f"clips/walk-a/{i}.png" for i in range(1, 9)], "walk")
    put([HERE / f"serve/{i}.png" for i in SERVE], "serve")
    put([HERE / f"clips/scratch-b/{i}.png" for i in range(17)], "scratch")
    # (The user's own picture is the scratch's first frame: magenta empty.)
    e = Image.open(HERE / "side-empty-by-hand.png").convert("RGBA")
    px = e.load()
    for y in range(e.height):
        for x in range(e.width):
            if px[x, y][:3] == (255, 0, 255):
                px[x, y] = (0, 0, 0, 0)
    e.save(OUT / "scratch/0.png")


if __name__ == "__main__":
    main()
