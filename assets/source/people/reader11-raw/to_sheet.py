"""Her cut clips into her people folder, assets/source/people/go_reader/ (80 x 80: the set's columns 26 to 105, its rows 12 to 91, so that the sheet's cell
is the window as it is), and the numbers the game reads, `READER11` in src/config.js: the chair's place and the tangerine's in each frame, printed.
    python cut.py tab-3 && python others.py && python to_sheet.py, then python tools/build_people.py, tools/build_heads.py"""
import json
import shutil
from pathlib import Path
from PIL import Image
HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "go_reader"
BOX = (26, 12, 106, 92)
CLIPS = {"tab": "tab-3", "look": "look", "lookback": "back", "drop": "drop", "catch": "catch", "bite": "bite", "lower": "lower"}

shutil.rmtree(OUT)
OUT.mkdir()
for name, src in CLIPS.items():
    (OUT / name).mkdir()
    for i, f in enumerate(sorted((HERE / "clips" / src).glob("*.png"))):
        im = Image.open(f).convert("RGBA")
        box = im.getbbox()
        assert box[3] == 92, (src, f.name, box)          # (her shoes on the floor's row in every frame)
        assert box[0] >= BOX[0] and box[2] <= BOX[2] and box[1] >= BOX[1], (src, f.name, box)
        im.crop(BOX).save(OUT / name / f"{i}.png")
Image.open(OUT / "tab/0.png").save(OUT / "stand.png")
print("chair:", json.load(open(HERE / "clips/tab-3/chair.json")))
for c in ("catch", "bite"):
    print(c + ":", [[x + 5 - 66, 92 - y - 5] for x, y in json.load(open(HERE / f"clips/{c}/fruit.json"))])
