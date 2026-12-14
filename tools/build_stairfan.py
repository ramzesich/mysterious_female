"""The fan sitting on the aft stairs, deck 10 up to the Sports Bar's deck, behind the "BIG GAME" rope (the user, 2026-12-14, 10BH;
assets/source/people/fan_c-raw/, its README has the jobs) to assets/ship/stairfan.png: a row of his drink (12 frames) and one of his
cheer (12), 96 px cells, turned to face forward, on the palette as he is in the Sports Bar (`fan_c`). Played by src/world/stairfan.js.

    python assets/source/people/fan_c-raw/clean.py, then python tools/build_stairfan.py"""
from pathlib import Path
from PIL import Image
from palettize import palettize
ROOT = Path(__file__).resolve().parent.parent
CLIPS = ROOT / "assets/source/people/fan_c-raw/clips"
sheet = Image.new("RGBA", (96 * 12, 96 * 2))
for row, clip in enumerate(("drink", "cheer")):
    for i in range(12):
        im = palettize(Image.open(CLIPS / clip / f"{i}.png").convert("RGBA")).transpose(Image.FLIP_LEFT_RIGHT)
        sheet.paste(im, (96 * i, 96 * row))
sheet.save(ROOT / "assets/ship/stairfan.png")
print("wrote assets/ship/stairfan.png")
