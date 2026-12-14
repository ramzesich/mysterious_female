"""The guest locked out on his balcony (10BD; the user, 2026-12-14, every picture and clip approved: README.md): his clips into his
people folder `../balcony_guest/`, and what the game sets by hand into `assets/ship/guest/`: his face through his cabin's door
(`inside.png`, 23 x 42 a frame, what shows in the door's window) and `guest.json` (px from his place to his head's middle, frame by
frame, for his cloud).

    python assets/source/people/balcony_guest-raw/clean.py, then setup.py; then tools/build_people.py, tools/build_heads.py

The clips at the door (grip, tug, turn, rap) are one canvas 112 px wide whose column 46.5 is the door's handle; the 80 columns from 22
on are a people's cell, turned round, since everyone's frames face aft and he faces forward: his place there is 62 px from its left."""
import json
import shutil
from pathlib import Path
from PIL import Image
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
DST, OUT = HERE.parent / "balcony_guest", ROOT / "assets/ship/guest"
CUT, CELL = 22, 80
OUT.mkdir(exist_ok=True)
heads = {}

def head(im):
    """Its head's middle from the cell's middle, as the frame is drawn facing aft."""
    top = im.crop((0, 0, im.width, 78 - 44)).getbbox()[1]
    row = im.crop((0, top, im.width, top + 12)).getbbox()
    return (row[0] + row[2]) / 2 - im.width / 2

def write(clip, frames):
    shutil.rmtree(DST / clip, ignore_errors=True)
    (DST / clip).mkdir()
    for i, im in enumerate(frames):
        im.save(DST / clip / f"{i}.png")

for clip in ("grip", "tug", "turn", "rap"):
    frames = [Image.open(f).convert("RGBA").crop((CUT, 0, CUT + CELL, 80)).transpose(Image.FLIP_LEFT_RIGHT)
              for f in sorted((HERE / "clips" / clip).glob("*.png"))]
    write(clip, frames)
    heads[clip] = [head(f) for f in frames]
# (His old walk and idle were another drawing of him: made again from his own stand, without the book, which she has by then.)
load = lambda d, ks: [Image.open(HERE / "tries" / d / f"{k}.png").convert("RGBA") for k in ks]
write("walk", load("walk-1", range(1, 13)))
write("idle", load("idle-1", range(4)))
strip = Image.new("RGBA", (23 * 8, 42))
for i, f in enumerate(sorted((HERE / "clips" / "inside").glob("*.png"))):
    strip.paste(Image.open(f).convert("RGBA").crop((24, -3, 47, 39)), (23 * i, 0))
strip.save(OUT / "inside.png")
(OUT / "guest.json").write_text(json.dumps({"heads": heads}), encoding="utf8")
