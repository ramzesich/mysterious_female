"""The casino's tables and chair cut out for the game (7T), into assets/source/ship/cs-<name>/: the roulette without the top of its wheel (its handle turns: the people's picture has it, assets/source/people/
roulette-raw/clips.py), the card table, the chair (its back on the left; the aft ones turned). Prints each one's middle from its picture's first column. Then tools/build_ship_art.py."""
from pathlib import Path
import numpy as np
from PIL import Image
from place import chair, piece
OUT = Path(__file__).resolve().parents[1] / "ship"
if __name__ == "__main__":
    t = np.array(piece("roulette-ivory", False, 23, 111)); t[:49, 30:56] = 0
    c = Image.new("RGBA", (128, 88)); ch = chair("ivory"); c.paste(ch, (6, 40), ch)
    for n, im in (("roulette", Image.fromarray(t)), ("blackjack", piece("blackjack-ivory", False, 32, 97)), ("chair", c)):
        b = im.getbbox(); assert b[3] == 88, (n, b); d = OUT / f"cs-{n}"; d.mkdir(exist_ok=True); im.crop(b).save(d / "frame_0.png"); print(n, im.crop(b).size, "from", b[0], "middle", (b[0] + b[2]) / 2)
