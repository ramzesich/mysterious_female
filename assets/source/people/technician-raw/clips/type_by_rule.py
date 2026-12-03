"""His typing by rule (row 83, 2026-12-03): the generator's typing put his hands 2 to 4 px into the desk in six frames
of eight (the user: "His hands are inside his table, they should be higher"), so the loop is made from his still
(`start-aft-v2.png`, the hands raised 2 px onto the keyboard): his fingers (x 40 on) 1 px down and back (once 1 px up too, taken out on the user's word);
nothing else moves (the user: "his chair's legs have moving pixels. That shouldn't happen").

    python type_by_rule.py        (from this folder)
Into type/0..3.png.
"""
from pathlib import Path
from PIL import Image

import cut
import hand_tone

HERE = Path(__file__).resolve().parent
FINGERS = (40, 25, 46, 33)      # (x0, y0, x1, y1) in the canvas: his fingers over the keyboard


def moved(still, dy):
    out = still.copy()
    src, op = still.load(), out.load()
    x0, y0, x1, y1 = FINGERS
    for y in range(y0, y1):
        for x in range(x0, x1):
            op[x, y] = (0, 0, 0, 0)
    for y in range(y0, y1):
        for x in range(x0, x1):
            if src[x, y][3]:
                op[x, y + dy] = src[x, y]
    return out


if __name__ == "__main__":
    still = hand_tone.toned(cut.cut(Image.open(HERE / "start-aft-v2.png")))      # (the hand in the forearm's tone)
    (HERE / "type").mkdir(exist_ok=True)
    for i, dy in enumerate((0, 1, 0, 0)):      # (the user: "lowering his fingers by 1px at their max typing height": no lift over the still)
        moved(still, dy).save(HERE / "type" / f"{i}.png")
    print("type: 4 frames")
