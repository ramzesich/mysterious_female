"""Magnum's pianist at his grand piano (deck 7; the user, 2026-12-05: "generate a nice side looking piano player with
their piano. Remove the piano prop"; "Don't reuse anything. Generate a normally looking pianist with the piano, from the
side, playing"; E of four; "the contrast is too strong. They have to be washed out a bit", Y: 20%). One generated
picture of the two (`assets/source/people/pianist-raw/piano/still.png`) and his playing loop (`clean/0..7.png`: the
still with only his arms and hands from the clip, `clean.py`), washed 20% toward the wall as the game's `-w20` pieces,
into `assets/ship/pianist.png` (eight 96 x 64 cells) and `pianist.json`. The README there has the jobs.

    python tools/build_pianist.py
"""
import json
from pathlib import Path

from PIL import Image

from build_ship_art import muted

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "assets/source/people/pianist-raw/piano/clean"
OUT = ROOT / "assets/ship"
WASH = 0.20
W, H, N, FPS = 96, 64, 8, 8


def main():
    sheet = Image.new("RGBA", (W * N, H))
    for i in range(N):
        sheet.alpha_composite(Image.open(SRC / f"{i}.png").convert("RGBA"), (i * W, 0))
    sheet = muted(sheet, WASH)
    sheet.save(OUT / "pianist.png")
    # (`left`: the bench's first column in a cell, which stands at the place's metre; `foot`: empty rows under the floor's.)
    bb = Image.open(SRC / "0.png").getbbox()
    (OUT / "pianist.json").write_text(json.dumps({"w": W, "h": H, "n": N, "fps": FPS, "left": bb[0], "foot": H - bb[3]}) + "\n",
                                      encoding="utf8")
    print("pianist", sheet.size, "left", bb[0], "foot", H - bb[3])


if __name__ == "__main__":
    main()
