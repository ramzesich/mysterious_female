"""The engineer's clips for her coffee, his book and his point (tries/cup, book, point; PixMiniMax from sets.py's pictures) into ../engineer/: 80 x 80, his middle the middle, his feet the foot. Everything that does not move is the still's own.
`take` his hand to the cup on her saucer (the cup the game's until he lifts it), up with it to his mouth; `sip` his head back, twice; `back` the cup down on the saucer, his arm down; `give` out of his overalls with the book (the game's own, behind his fingers: `BOOK`, printed) and
`give-back` his empty hand home; `point` up the ladder. ../../things/coffee-saucer-bare.png, -empty.png: her saucer without the cup, and with it empty again (by rule from coffee-cup-by-hand.png)."""
import shutil, sys
from pathlib import Path
import numpy as np
from PIL import Image
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H.parent / "lobos-raw"))
from cut import parts
MID, FOOT = 44, 82; G = np.array((0, 200, 60)); CUP = [tuple(bytes.fromhex(c)) for c in ("f9f9fb", "fefefe", "bdc7d7", "a8b3ca", "b3bdd0", "97a2bb", "737c9d", "151542")]
raw = lambda c, i: np.array(Image.open(H / f"tries/{c}/{i:02d}.png").convert("RGB")).astype(int)
def rgba(a, keep): return np.dstack((a, np.where(keep, 255, 0))).astype(np.uint8)
def solid(a, bg=G, t=60):
    k = np.abs(a - bg).sum(-1) > t
    if (bg == G).all(): k &= (a[..., 1] - np.maximum(a[..., 0], a[..., 2])) < 60
    return k
def clear(k, n=8):
    k = k.copy()
    for q in parts(k):
        if len(q) < n:
            for p in q: k[p] = False
    return k
Y, X = np.mgrid[:84, :96]
SET = raw("cup", 0); BARE = np.median(np.stack([raw("cup", i) for i in (11, 12, 13, 14, 15, 16)]), 0).astype(int); BARE[:40] = SET[:40]; BARE[39:41, 54:66] = G; HIM = np.array(Image.open(H / "set-him.png").convert("RGB")).astype(int)
def cup(i):
    if i in (0, 24): return rgba(HIM, solid(HIM))
    a = raw("cup", i); lifted = 8 <= i <= 20; ref = BARE if lifted else SET
    k = solid(a) & ((X < 54) | (np.abs(a - ref).sum(-1) > 90) & (X < (78 if lifted else 60)) & (Y < 50)); k = clear(k, 20 if lifted else 4); a = a.copy()
    if lifted:
        m = k & (X >= 52) & (a[..., 2] >= a[..., 0] - 6) & ((a.max(-1) > 95) | (a[..., 2] > a[..., 0] + 25)) & ~((X < 55) & (Y < 33)); c = a[m]; P = np.array(CUP); a[m] = P[((c[:, None] - P[None]) ** 2).sum(-1).argmin(1)]
    red = (a[..., 0] > 150) & (a[..., 1] < 70) & (a[..., 2] > 50); a[red] = (150, 58, 44)
    if not lifted: o = rgba(HIM, solid(HIM)); arm = (X >= 47) & (Y >= 36) & (Y < 54); o[arm] = rgba(a, k)[arm]; return o
    return rgba(a, k)
BOOK = {6: (48, 36), 7: (57, 36)}                                                       # the game's book, its top left in the set's px, by raw frame
def book(i):
    s = rgba(HIM, solid(HIM))
    if i == 0: return s
    a = raw("book", i); k = solid(a, a[0, 0], 70); arm = (X >= 46) & (Y >= 38) & (Y < 56) & ~((X < 50) & (Y < 42) & (i < 5) & (i > 2))
    if i >= 5:
        skin = k & (a[..., 0] > 170) & (a[..., 0] > a[..., 2] + 60) & (X >= 50); d = skin.copy()
        for q in ((0, 1), (0, -1), (1, 0), (-1, 0)): d |= np.roll(skin, q, (0, 1))
        k &= (X <= (49 if i < 7 else 56)) | d & (skin | (a.max(-1) < 60))
    o = s.copy(); o[arm] = rgba(a, k)[arm]; o[~clear(o[..., 3] > 0)] = 0; return o
def point(i):
    s = rgba(HIM, solid(HIM))
    if i in (0, 12): return s
    a = raw("point", i); k = solid(a); arm = (X >= 46) & (Y >= 20) & (Y < 56) & ~((X < 54) & (Y < 34)); o = s.copy(); o[arm] = rgba(a, k)[arm]; o[~clear(o[..., 3] > 0)] = 0; return o
CLIPS = {"take": [cup(i) for i in (3, 4, 5, 6, 7, 8, 9, 10, 11, 12)], "sip": [cup(i) for i in (13, 14, 15, 16, 15, 14, 13, 12, 11, 11, 12, 13, 14, 15, 16, 16, 15, 14)], "back": [cup(i) for i in (17, 18, 19, 20, 21, 22, 3, 0)],
         "give": [book(i) for i in (0, 2, 3, 4, 4, 3, 6, 7)], "give-back": [book(i) for i in (7, 3, 2, 0)], "point": [point(i) for i in (0, 1, 2, 3, 4, 5, 6, 8, 9, 10, 11, 12)]}
def saucers():
    T = H.parents[1] / "things"; a = np.array(Image.open(T / "coffee-cup-by-hand.png").convert("RGBA")); m = (a[..., 0] == 255) & (a[..., 1] == 0) & (a[..., 2] == 255); a[m] = 0; ys, xs = np.where(a[..., 3] > 0); a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]; print("cup", a.shape)
    e = a.copy(); b = e[..., 0].astype(int) - e[..., 2] > 12; e[b, :3] = (151, 162, 187); Image.fromarray(e).save(T / "coffee-saucer-empty.png")
    s = a.copy(); s[:5] = 0; s[5, 1:14] = (0x15, 0x15, 0x42, 255); s[5, 0] = s[5, 14] = 0; s[6, 1:14] = (0xfe, 0xfe, 0xfe, 255); s[6, 4:11] = (0xbd, 0xc7, 0xd7, 255); Image.fromarray(s).save(T / "coffee-saucer-bare.png")
if __name__ == "__main__":
    for n, fr in CLIPS.items():
        o = H.parent / "engineer" / n; shutil.rmtree(o, ignore_errors=True); o.mkdir(); [Image.fromarray(f[FOOT - 80:FOOT, MID - 40:MID + 40]).save(o / f"{k}.png") for k, f in enumerate(fr)]
    saucers(); print("BOOK", {i: (x - MID, FOOT - y) for i, (x, y) in BOOK.items()})
