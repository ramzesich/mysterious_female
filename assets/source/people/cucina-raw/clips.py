"""The two diners' clips from the raw frames (tries/): each frame the still's own pixels but for what truly moves, the figure cut off the green and the furniture (cut.py), into
../cucina_lady/ and ../cucina_man/, 80 x 80, the table's middle 10 px from the picture's side they face, the floor's line its foot. `python clips.py`, then tools/build_people.py, tools/build_heads.py.
Left out: her frames 8 and 12 to 14 (a blot for an eye, an open mouth)."""
import shutil
from pathlib import Path
import numpy as np
from PIL import Image
from cut import frame
H = Path(__file__).resolve().parent; STILL = np.array(Image.open(H / "pair.png").convert("RGB")).astype(int)
# who: clip: (raw clip, its frames, frames a second in the game)
CLIPS = {"lady": {"hold": ("chin-s5", [0], 0.25), "up": ("chin-s5", [1, 2, 3], 8), "rest": ("chin-s5", [5], 0.4), "lift": ("chin-s5", [7, 9], 7), "gaze": ("chin-s5", [10], 0.28),
                  "sigh": ("chin-s5", [11, 15, 16, 17], 4), "down": ("chin-s5", [3, 19, 20], 8)},
         "man": {"hold": ("drum-s5", [0], 0.4), "drum": ("drum-s5", [1, 2, 3, 4, 5, 6, 7], 10), "lean": ("lean-s5", [1, 2, 3], 8), "look": ("lean-s5", [5], 0.5), "back": ("lean-s5", [12, 13, 14], 7)}}
CYCLE = {"lady": [("hold", 1), ("up", 1), ("rest", 1), ("lift", 1), ("gaze", 1), ("sigh", 1), ("rest", 1), ("down", 1)], "man": [("hold", 1), ("drum", 3), ("hold", 1), ("lean", 1), ("look", 1), ("back", 1)]}
X0 = {"lady": 4, "man": 44}
def mixed(clip, i, who):
    a = np.array(Image.open(H / f"tries/{clip}/{i:02d}.png").convert("RGB")).astype(int); g = a[..., 1] - np.maximum(a[..., 0], a[..., 2]) > 60; a[g] = (0, 200, 60)
    d = np.abs(a - STILL).sum(-1) > 54; d[78:] = False
    if who == "lady":
        d[:, 64:] = False
        if i in (7, 9, 10, 11, 15, 16, 17):                                 # (the dark dot at her mouth: her lips' tone)
            Y, X = np.mgrid[:96, :128]; dot = (a.sum(-1) < 130) & (Y > 46) & (Y < 54) & (X > 48); a[dot] = (186, 92, 72)
    else: d[:, :62] = False
    o = STILL.copy(); o[d] = a[d]; return Image.fromarray(o.astype(np.uint8))
def cell(clip, i, who): return frame(mixed(clip, i, who), who).crop((X0[who], 8, X0[who] + 80, 88))
if __name__ == "__main__":
    for who, L in CLIPS.items():
        out = H.parent / f"cucina_{who}"; shutil.rmtree(out, ignore_errors=True); out.mkdir()
        for n, (src, fr, _) in L.items():
            (out / n).mkdir()
            for k, i in enumerate(fr): cell(src, i, who).save(out / n / f"{k}.png")
        shutil.copy(out / "hold/0.png", out / "stand.png"); print(who, {n: len(f[1]) for n, f in L.items()})
