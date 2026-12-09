"""The Arcade made over (deck 7, 186 to 194 m; the user's play-test, 7, 2026-12-07): its pieces from assets/source/arcade/tries/ (its README
has the jobs), in their own colours, washed toward the room's own night blue wall (the machines 24%, the sunset on the wall 32%: the user, "a little bit of wash", HN), into
assets/source/ship/arcade-*/ for the ship's atlas. Run tools/build_ship_art.py after.

    python tools/build_arcade.py"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
SRC, OUT = ROOT / "assets/source/arcade", ROOT / "assets/source/ship"
WALL = np.array((0x1d, 0x1f, 0x3a))
PIECES = {"arcade-space": ("tries/cab-pink-7", 0.24), "arcade-race": ("tries/cab-race-11", 0.24),
          "arcade-sunset": ("mural-sun", 0.32)}
# (The claw machine went to tools/build_claw.py on 2026-12-09: its own picture, a small copy of its close-up's machine.)


def wash(im, k):
    a = np.array(im).astype(float)
    a[..., :3] = np.round(a[..., :3] + (WALL - a[..., :3]) * k)
    return Image.fromarray(a.astype("uint8"))


def main():
    for name, (src, k) in PIECES.items():
        im = Image.open(SRC / f"{src}.png").convert("RGBA")
        im = im.crop(im.getbbox())
        if name == "arcade-sunset":
            ImageDraw.Draw(im).rectangle((0, 0, im.width - 1, im.height - 1), outline=(46, 48, 84, 255))
        (OUT / name).mkdir(exist_ok=True)
        wash(im, k).save(OUT / name / "frame_0.png")
        print(name, im.size)


if __name__ == "__main__":
    main()
