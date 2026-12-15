"""The fan sitting on the aft stairs, waiting for the Sports Bar (the user, 2026-12-15, 11BY; assets/source/people/fans-raw/, its README has the jobs), to
assets/ship/stairfan.png: his sigh with the empty mug swinging, 12 frames of 96 px, facing aft, on the palette as he is in the bar (`fan_c`). Played by
src/world/stairfan.js. (His drink and his cheer of 2026-12-14, `fan_c-raw/clips/`, are no longer built: "they cannot cheer a game, which is not there".)

    python assets/source/people/fans-raw/clean.py, then python tools/build_stairfan.py"""
from pathlib import Path

from PIL import Image

from palettize import palettize

ROOT = Path(__file__).resolve().parent.parent
CLIP = ROOT / "assets/source/people/fans-raw/clips/c"
sheet = Image.new("RGBA", (96 * 12, 96))
for i in range(12):
    sheet.paste(palettize(Image.open(CLIP / f"{i}.png").convert("RGBA")), (96 * i, 0))
sheet.save(ROOT / "assets/ship/stairfan.png")
print("wrote assets/ship/stairfan.png")
