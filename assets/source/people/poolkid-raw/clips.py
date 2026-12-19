"""His clips (tries/dip, joy, wait; PixMiniMax from set.png, pinned to it) into ../poolkid_a/: off the green, what the generator drew in and over the water left out, 80 x 80, his middle the middle, his feet the foot, in his own colours.
`rest` he stands and blinks; `wait` up on his toes, down, a look at the water, a scratch; `dip` his toes in, a start, his arms round himself and a shiver (his body a px to and fro by rule), and back; `joy` a hop and two claps."""
import shutil, sys
from pathlib import Path
import numpy as np
from PIL import Image
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H.parent / "lobos-raw")); sys.path.insert(0, str(H))
from cut import parts
from still import still
MID, FOOT = 26, 52; STILL = still()[0].astype(int)
def frame(clip, i):
    last = {"dip": 24, "joy": 16, "wait": 12}[clip]
    a = STILL.copy() if i in (0, last) else np.array(Image.open(H / f"tries/{clip}/{i:02d}.png").convert("RGB")).astype(int)
    d = a[..., 1] - np.maximum(a[..., 0], a[..., 2]); k = d < 60; k[FOOT:] = False
    pale = (a[..., 2] > 200) & (a[..., 1] > 170) & (a[..., 0] < 200); Y, X = np.mgrid[:64, :64]; k &= ~(pale & (Y > 30))                          # (its splashes, its shiver lines)
    P = sorted(parts(k), key=len); m = np.zeros_like(k)
    for p in P[-1]: m[p] = True
    t = m & (d > 0); a[t, 1] = np.minimum(a[t, 1], (a[t, 0] * 0.74).astype(int)); o = np.zeros((80, 80, 4), np.uint8); o[80 - FOOT:80, 40 - MID:40 - MID + 64, :3] = a[:FOOT]; o[80 - FOOT:80, 40 - MID:40 - MID + 64, 3] = m[:FOOT] * 255; return o
def blink(o): o = o.copy(); e = o[..., 3] > 0; e &= o[..., :3].astype(int).sum(-1) < 40; o[e, :3] = (190, 120, 90); return o
def shiver(o, s): o = o.copy(); o[:66] = np.roll(o[:66], s, 1); return o
def drops(o, L):
    o = o.copy()
    for x, y in L: o[y, x] = (226, 246, 255, 255)
    return o
f = frame; R = f("dip", 0)
CLIPS = {"rest": [R] * 9 + [blink(R)] + [R] * 10,
         "wait": [f("wait", i) for i in (0, 1, 2, 3, 3, 4, 5, 6, 7, 8, 9, 8, 9, 8, 9, 10, 11, 0)],
         "dip": [f("dip", i) for i in (0, 1, 2, 3, 4, 5, 6, 7, 6, 7, 8)] + [drops(f("dip", 9), [(61, 78), (66, 77)]), drops(f("dip", 10), [(60, 75), (67, 76)]), drops(f("dip", 11), [(59, 77), (64, 78)]), f("dip", 12), f("dip", 13), f("dip", 13), f("dip", 14), f("dip", 15)]
                + [shiver(f("dip", 17 + k % 3), k % 2) for k in range(14)] + [f("dip", i) for i in (21, 22, 23, 0)],
         "joy": [f("joy", i) for i in (0, 1, 2, 3, 4, 5, 2, 6, 7, 8, 7, 9, 10, 11, 13, 15, 0)]}
if __name__ == "__main__":
    o = H.parent / "poolkid_a"; shutil.rmtree(o, ignore_errors=True); o.mkdir()
    for n, L in CLIPS.items(): (o / n).mkdir(); [Image.fromarray(q).save(o / n / f"{k}.png") for k, q in enumerate(L)]
    Image.fromarray(R).save(o / "stand.png"); print({n: len(L) for n, L in CLIPS.items()})
