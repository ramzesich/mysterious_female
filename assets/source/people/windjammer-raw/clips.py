"""The four's clips (deck 6, the Windjammer; plan 7n's place 4), 80 x 80, into ../wj_<who>2/, as drawn (facing right; the game turns all but the man in burgundy). Each starts and ends on their still. After a change: clips.py,
tools/build_people.py, tools/build_heads.py, tools/build_ship_map.py; the rates are in tools/cast.py too."""
import shutil
from cut import H, cell, toe
T, S, P, B, D, W = "tap-s5", "sway-s21", "sip-s21", "swig-s21", "dream-s21", "wine-s21"
# who: clip: (the raw clip, its frames, frames a second in the game)
CLIPS = {"burgundy": {"hold": ("", [0], 0.8), "pat": (T, [8, 5, 0], 4.5)},
         "guest": {"hold": ("", [0], 1), "sway": (S, [1, 0, 15, 14, 15, 0], 2.5), "sip": (P, [2, 3, 4, 5, 6, 8, 9, 8, 10, 11, 12, 13, 14], 7)},
         "beer": {"hold": ("", [0], 0.8), "tap": ("toe", [1, 2, 1, 0], 9), "swig": (B, [3, 4, 5, 6, 8, 9, 8, 9, 10, 11, 12, 13], 7)},
         "wine": {"hold": ("", [0], 0.6), "sway": (D, [1, 3, 4, 5, 6, 8, 8, 7, 6, 5, 4, 3, 1], 4), "sip": (W, [3, 4, 5, 6, 8, 9, 10, 9, 11, 12, 13, 14, 15], 7)}}
CYCLE = {"burgundy": [("pat", 4), ("hold", 1), ("pat", 2), ("hold", 2)], "guest": [("sway", 3), ("hold", 1), ("sip", 1), ("hold", 1)],
         "beer": [("tap", 6), ("hold", 1), ("swig", 1), ("hold", 1)], "wine": [("sway", 2), ("hold", 1), ("sip", 1), ("hold", 1)]}
OUT = {w: f"wj_{w}2" for w in CLIPS}
def frame(who, src, i): return toe(i) if src == "toe" else cell(who, src, i)
if __name__ == "__main__":
    for who, L in CLIPS.items():
        out = H.parent / OUT[who]; shutil.rmtree(out, ignore_errors=True); out.mkdir()
        for n, (src, fr, _) in L.items():
            (out / n).mkdir()
            for k, i in enumerate(fr): frame(who, src, i).save(out / n / f"{k}.png")
        shutil.copy(out / "hold/0.png", out / "stand.png")
