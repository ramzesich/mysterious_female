"""The couple's clips from the raw frames (tries/), each on the still's own picture but for what truly moves, cut off the green and in two: she with her seat into ../cagneys_lady/ (x 8 to 45), he with his and the table into ../cagneys_gent/ (x 46 to 119),
80 x 80, the floor its foot. `sip` up and down; `swirl` its first frames to and fro (the generated swirl turned her to us); `cut` the first strokes of the generated one (it went on across the whole plate); `bite` the second take, the steak on
its plate the still's, his eyes shut as he chews."""
import shutil, sys
from pathlib import Path
import numpy as np
from PIL import Image
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H.parent / "lobos-raw"))
from cut import parts
G = np.array((0, 200, 60)); STILL = np.array(Image.open(H / "pair.png").convert("RGB"))
CLIPS = {"lady": {"hold": ("sip", [0]), "swirl": ("sip", [0, 1, 2, 2, 1, 0, 0, 1, 2, 2, 1, 0]), "sip": ("sip", [0, 1, 2, 3, 4, 5, 6, 7, 8, 8, 9, 10, 11, 12, 13, 14, 15])},
         "gent": {"hold": ("cut", [0]), "cut": ("cut", [0, 1, 2, 3, 3, 2, 1, 0, 1, 2, 3, 3, 2, 1, 0, 1, 2, 3, 3, 2, 1]), "bite": ("bite-s21", [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 16, 15, 16, 17, 18, 19])}}
def frame(clip, i, who):
    a = np.array(Image.open(H / f"tries/{clip}/{i:02d}.png").convert("RGB")).astype(int); s = STILL.astype(int)
    d = a[..., 1] - np.maximum(a[..., 0], a[..., 2]); g = d > 60; t = ~g & (d > 8); a[t, 1] = np.maximum(a[t, 0], a[t, 2]); a[g] = G
    diff = (np.abs(a - s).sum(-1) > 66); o = s.copy()
    if who == "lady": diff[:, 46:] = False; diff[68:] = False
    else:
        diff[:, :66] = False; diff[68:] = False; diff[:, 106:] = False; diff[60:65, 66:79] = False      # (the plate and what is on it; the table, the seat's far part)
    for p in parts(diff):
        if len(p) > 4:
            for q in p: o[q] = a[q]
    Y, X = np.mgrid[:96, :128]; r, g_, b = o[..., 0], o[..., 1], o[..., 2]; ground = (np.abs(o - G).sum(-1) < 12)
    if who == "lady":                                                                   # (her glass: the ground's teal in it to glass)
        teal = ~ground & (g_ > r + 18) & (b - g_ < 34) & (g_ > 110) & (X < 46) & (Y < 66); o[teal] = (188, 196, 206)
    elif clip.startswith("bite"):
        if 2 <= i <= 12: o[59:62, 78:81] = G; o[60, 77] = (92, 44, 32)       # (the fork off the steak while it is away)
        away = ~ground & (X >= 66) & (X < 88) & (Y < 60); pale = away & (o.min(2) > 226); o[pale] = (206, 212, 220)
        meat = away & (r < 150) & (r > 1.7 * g_) & (r > 1.5 * b) & (Y < 59); o[meat] = np.where((r[meat] > 92)[:, None], (138, 78, 46), (92, 46, 32))
    if who == "gent" and clip.startswith("bite") and 14 <= i <= 18:                      # (his eyes shut as he chews: the dark of the eye to skin, the lid's line under it)
        q = o[39:46, 88:95].sum(-1); ys, xs = np.where(q < 200)
        if len(ys):
            y, x = 39 + int(ys.max()), 88 + int(np.median(xs))
            for v, u in zip(ys, xs): o[39 + v, 88 + u] = (222, 156, 122)
            o[y, x:x + 3] = (96, 52, 40)
    if who == "gent":                                                                  # (the ground's olive left on his nose and his crown)
        r, g_, b = o[..., 0], o[..., 1], o[..., 2]; olive = (Y < 50) & (X > 85) & (X < 104) & (g_ >= r - 14) & (g_ > b + 22) & ~(np.abs(o - G).sum(-1) < 12); o[olive] = np.where((r[olive] > 80)[:, None], (206, 138, 106), (150, 84, 60))
    return o.astype(np.uint8)
def cell(o, who):
    x0, x1 = (8, 46) if who == "lady" else (46, 120); g = (np.abs(o.astype(int) - G).sum(-1) < 12); r = np.dstack((o, np.where(g, 0, 255).astype(np.uint8)))[8:88, x0:x1]
    c = np.zeros((80, 80, 4), np.uint8); p = (80 - (x1 - x0)) // 2; c[:, p:p + x1 - x0] = r; return Image.fromarray(c)
if __name__ == "__main__":
    for who, L in CLIPS.items():
        out = H.parent / f"cagneys_{who}"; shutil.rmtree(out, ignore_errors=True); out.mkdir()
        for n, (src, fr) in L.items():
            (out / n).mkdir()
            for k, i in enumerate(fr): cell(frame(src, i, who), who).save(out / n / f"{k}.png")
        shutil.copy(out / "hold/0.png", out / "stand.png"); print(who, {n: len(f) for n, (_, f) in L.items()})
