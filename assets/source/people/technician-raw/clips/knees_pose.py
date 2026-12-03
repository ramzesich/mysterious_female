"""His hands on his knees (row 83, the user, 2026-12-03: "when he turns away, he has to lower his hands on his knees"):
facing aft, his still (`start-aft-v3.png`) with his arms from the last frame of knees-1 (PixMiniMax, "lowers both hands
... onto his knees", only the arms changed: x 24 to 46, rows 26 to 39), the hand in the forearm's tone; facing forward,
that mirrored about the chair's column (x 26), with the aft picture's chair base (as `turn_fix.py`). On green, for the
generator; `cut.py` takes the green off.

    python knees_pose.py        (from this folder)
Into knees-aft.png and knees-fwd.png.
"""
from pathlib import Path
from PIL import Image

import hand_tone

HERE = Path(__file__).resolve().parent
ARMS = (24, 26, 47, 40)
BASE = (12, 57, 46, 64)
GREEN = (0, 255, 0, 255)

if __name__ == "__main__":
    still = Image.open(HERE / "start-aft-v3.png").convert("RGBA")
    end = Image.open(HERE / "raw" / "knees-1" / "4.png").convert("RGBA")
    aft = still.copy()
    aft.paste(end.crop(ARMS), ARMS[:2])
    aft = hand_tone.toned(aft)
    aft.save(HERE / "knees-aft.png")
    fwd = Image.new("RGBA", aft.size, GREEN)
    pa, pf = aft.load(), fwd.load()
    for y in range(64):
        for x in range(64):
            if 0 <= 52 - x < 64:
                pf[52 - x, y] = pa[x, y]
    fwd.paste(aft.crop(BASE), BASE[:2])
    fwd.save(HERE / "knees-fwd.png")
    print("knees-aft.png, knees-fwd.png")
