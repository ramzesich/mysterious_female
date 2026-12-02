"""The couple's dance at Bliss (the user, 2026-12-02: her husband joins her dance once he has given her his book;
"Partner moves"): the three together-parts cut from green (`assets/source/people/husband-raw/dance/cut.py`), twirl,
disco and hands, each from the picture of the two side by side back to it, strung into one strip of 97 frames (each
part's first frame is the one before's last) into `assets/ship/couple/dance.png` (132 x 100 cells, 16 a row), in their
own colours (her part drawn from her built front frame). The floor is the cells' row 93; her middle column 52, his 80.
**The user's own sheet, `assets/source/people/husband-raw/dance/couple-by-hand.png`** (the same strip, magenta #FF00FF
empty; the user mends the frames in Paint, 2026-12-02), is used in place of the clips while it is there: never write it.

    python tools/build_couple.py
"""
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
CLIPS = ROOT / "assets/source/people/husband-raw/dance/clips"
OUT = ROOT / "assets/ship/couple"
W, H, ROW = 132, 100, 16


BY_HAND = ROOT / "assets/source/people/husband-raw/dance/couple-by-hand.png"


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    if BY_HAND.exists():
        a = np.array(Image.open(BY_HAND).convert("RGBA"))
        a[(a[..., :3] == (255, 0, 255)).all(-1), 3] = 0
        Image.fromarray(a).save(OUT / "dance.png")
        print("wrote", OUT / "dance.png", "from", BY_HAND.name)
        return
    frames = []
    for k, part in enumerate(("twirl", "disco", "hands")):
        frames += [Image.open(CLIPS / part / f"{i}.png").convert("RGBA") for i in range(0 if k == 0 else 1, 33)]
    rows = (len(frames) + ROW - 1) // ROW
    sheet = Image.new("RGBA", (W * ROW, H * rows), (0, 0, 0, 0))
    for i, f in enumerate(frames):
        sheet.paste(f, ((i % ROW) * W, (i // ROW) * H))
    sheet.save(OUT / "dance.png")
    print("wrote", OUT / "dance.png", len(frames), "frames", sheet.size)


if __name__ == "__main__":
    main()
