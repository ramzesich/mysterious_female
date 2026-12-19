"""The two's clips, 80 x 80, the table's middle column 40, the floor's line the foot, into ../seas_hat/ and ../seas_white2/ (as drawn: he faces left, she right; the game turns both, they were swapped). He:
tries/watch-s5 and tries/tie-s5 (PixMiniMax from man.png back to it), each frame the still's own pixels but for what moves. She: the sip of ../extravagant-raw/tries/hat-s5. After a change: clips.py,
tools/build_people.py, tools/build_heads.py, tools/build_ship_map.py; the rates are in tools/cast.py too."""
import shutil
import numpy as np
from PIL import Image
from cut import H, lady, man
STILL = np.array(Image.open(H / "man.png").convert("RGB")).astype(int); W, B = "watch-s5", "tie-s5"
# who: clip: (the raw clip, its frames, frames a second in the game)
CLIPS = {"man": {"hold": (W, [0], 0.4), "lift": (W, [2, 3], 8), "read": (W, [5], 0.7), "lower": (W, [13, 14], 8), "reach": (B, [1, 2], 8), "tie": (B, [4, 8, 9, 10], 5), "rest": (B, [12, 13, 14], 8),
                 "up": (B, [15, 16], 7), "hope": (B, [18], 0.45), "back": (B, [23], 6)},
         "lady": {"hold": ("", [0], 0.2), "sip": ("", list(range(16)), 8)}}
CYCLE = {"man": [("hold", 1), ("lift", 1), ("read", 1), ("lower", 1), ("hold", 1), ("reach", 1), ("tie", 2), ("rest", 1), ("up", 1), ("hope", 1), ("back", 1)], "lady": [("hold", 1), ("sip", 1)]}
OUT = {"man": "seas_white2", "lady": "seas_hat"}
def cell(who, src, i):
    if who == "lady": return lady(i)
    a = np.array(Image.open(H / f"tries/{src}/{i:02d}.png").convert("RGB")).astype(int); a[a[..., 1] - np.maximum(a[..., 0], a[..., 2]) > 60] = (0, 200, 60)
    d = np.abs(a - STILL).sum(-1) > 54; d[73:] = False; d[:, :66] = False; o = STILL.copy(); o[d] = a[d]; return man(Image.fromarray(o.astype(np.uint8)))
if __name__ == "__main__":
    for who, L in CLIPS.items():
        out = H.parent / OUT[who]; shutil.rmtree(out, ignore_errors=True); out.mkdir()
        for n, (src, fr, _) in L.items():
            (out / n).mkdir()
            for k, i in enumerate(fr): cell(who, src, i).save(out / n / f"{k}.png")
        shutil.copy(out / "hold/0.png", out / "stand.png")
