"""The roulette's round (deck 7; plan 7n's place 5): the croupier, the old lady, the wheel's handle and the bet, all one picture on one clock, so that they are always in step; into ../roulette_pair/, 80 x 80, its
middle column the table picture's 46, the floor's line the foot. She lays a bet of two blue chips, spins the wheel and draws her hand back; the old lady leans in; the wheel slows; she stops it; the old lady slumps as
the croupier sweeps the chips back, sighs and sits up. Each frame the stills' own pixels but for what moves. The wheel's handle, its pockets and its ball are drawn by rule, turning (`turret`); the chips are the
blue stack's own. After a change: clips.py, tools/build_people.py, tools/build_heads.py, tools/build_ship_map.py; the rates are in tools/cast.py too."""
import math
import shutil
from functools import lru_cache
from pathlib import Path
import numpy as np
from PIL import Image
from two import H, croupier, lady
Y, X = np.mgrid[:96, :128]; GREEN = np.array((0, 200, 60)); FLAT = np.array((0, 140, 42))
rgb = lambda p: np.array(Image.open(H / p).convert("RGB")).astype(int)
TABLE = np.array(Image.open(H / "set7t.png").convert("RGB"))
def pieces(m):
    m = m.copy(); out = []
    for y, x in zip(*np.where(m)):
        if not m[y, x]: continue
        q, p = [(y, x)], []; m[y, x] = False
        while q:
            a, b = q.pop(); p.append((a, b))
            for c, d in ((a + i, b + j) for i in (-1, 0, 1) for j in (-1, 0, 1)):
                if 0 <= c < 96 and 0 <= d < 128 and m[c, d]: m[c, d] = False; q.append((c, d))
        out.append(p)
    return sorted(out, key=len, reverse=True)
@lru_cache(None)
def frame(who, clip, i):
    base = np.array(croupier() if who == "croupier" else lady()).astype(int)
    if i:
        a, first, flat = rgb(f"tries/{clip}/{i:02d}.png"), rgb(f"{who}.png"), rgb("flat.png"); r, g, b = a[..., 0], a[..., 1], a[..., 2]
        out = (g - np.maximum(r, b) > 22) | (np.abs(a - flat).sum(-1) < 60)
        gold = (X > 35) & (X < 49) & (Y > 40) & (Y < 50) & (b < 92)                                              # (the handle, by rule)
        moved = (np.abs(a - first).sum(-1) > 54) | gold; moved[(58 if who == "croupier" else 68):] = False
        base[moved & (out | gold)] = 0; m = moved & ~out & ~gold; base[m] = np.dstack((a, np.full((96, 128), 255)))[m]
        t = m & (base[..., 1] > np.maximum(base[..., 0], base[..., 2])); base[t, :3] = base[t, :3].min(-1, keepdims=True)
        on = base[..., 3] > 0
        for p in pieces(on)[1:]:
            if len(p) < 9:
                for q in p: base[q] = 0
        on = base[..., 3] > 0
        for p in pieces(~on):
            if len(p) < 4:
                for y, x in p: base[y, x] = next((base[y + j, x + k] for k, j in ((-1, 0), (1, 0), (0, -1), (0, 1)) if base[y + j, x + k, 3]), base[y, x])
    else: base[(X > 35) & (X < 49) & (Y > 40) & (Y < 50) & (base[..., 2] < 92)] = 0
    return base
BRASS = ((243, 214, 122), (231, 178, 58), (180, 118, 26), (119, 74, 25), (80, 29, 5))
def turret(o, ph, ball):
    """The wheel's top at a sixteenth of a turn `ph`: its post, the four arms of its handle, the red and black pockets, the ball (the pocket row's column from the middle, None: none)."""
    def put(x, y, c): o[y, x] = (*c, 255)
    for x in range(35, 54): put(x, 49, ((190, 32, 44), (150, 24, 34), (24, 20, 26), (10, 8, 12))[(x + ph * 2) % 4])
    arms = [(42 + 5 * math.cos((k * 4 + ph) * math.pi / 8), math.sin((k * 4 + ph) * math.pi / 8)) for k in range(4)]
    def arm(x, s):
        x = round(x); d = 1 if x > 42 else -1
        for q in range(42, x, d): put(q, 46, BRASS[3] if s <= 0 else BRASS[2])
        put(x, 46, BRASS[2] if s > 0 else BRASS[3]); put(x, 45, BRASS[0] if s > 0 else BRASS[2])
    for a in arms:
        if a[1] <= 0.01: arm(*a)
    for y in range(43, 49): put(41, y, BRASS[3]); put(42, y, BRASS[0] if y % 4 else (249, 235, 177)); put(43, y, BRASS[2])
    put(42, 42, BRASS[0]); put(42, 49, (251, 249, 233)); put(41, 49, BRASS[1]); put(43, 49, BRASS[2])
    for a in arms:
        if a[1] > 0.01: arm(*a)
    if ball is not None: put(42 + ball, 48, (255, 255, 255)); put(42 + ball, 49, (206, 200, 214))
def chips(o, x, y):
    """Two of the blue stack's chips, their left bottom here."""
    p = TABLE[51:55, 77:83]
    for j in range(4):
        for i in range(6): o[y - 3 + j, x + i] = (*p[j, i], 255)
TIPS = {1: 67, 2: 72, 3: 77, 10: 76, 11: 72, 12: 68, 0: 66}      # (where the chips are by her fingertips, in each frame of the slide)
def cell(c, i, li, lk, bet, ph, ball):
    """One picture: the croupier's clip and frame, the lady's, the bet ("stack": on the blue stack, "out": by her hand, "gone": in her hand out of sight), the wheel's turn, the ball."""
    o = np.zeros((96, 128, 4), int); turret(o, ph, ball)
    if bet == "stack": chips(o, 77, 48)
    for f in (frame("croupier", c, i), frame("lady", li, lk)): m = f[..., 3] > 0; o[m] = f[m]
    if bet == "out": chips(o, TIPS[i if c == "slide-s21" else 0], 55)
    return Image.fromarray(o[8:88, 6:86].astype(np.uint8), "RGBA")
SP, SL, LE, SU = "spin-s21", "slide-s21", "lean-s21", "slump-s21"
REST = (SP, 0, LE, 0)
def run():
    """The round: [clip, its pictures, pictures a second]."""
    R = []; ph = 0; B = 8                                         # (the ball lies in a pocket on the right)
    R.append(("hold", [(*REST, "stack", 0, B)], 0.7))
    R.append(("bet", [(SL, i, LE, 0, "stack" if i in (1, 2, 3) and k < 3 else "out", 0, B) for k, i in enumerate((1, 2, 3, 3, 10, 11, 12, 0))], 8))
    f = []
    for k, (c, l) in enumerate(((1, 0), (2, 2), (3, 3), (4, 4), (5, 5), (6, 6), (7, 7), (8, 8))): ph += 1 if k >= 2 else 0; f.append((SP, c, LE, l, "out", ph % 4, None if k < 2 else round(10 * math.cos(k * 1.1))))
    R.append(("spin", f, 8)); f = []
    for k in range(8): ph += 1; f.append((SP, (8, 9)[k // 4], LE, (8, 9, 10, 9)[k // 2], "out", ph % 4, round(10 * math.cos((k + 8) * math.pi / 4))))
    R.append(("turn", f, 10)); f = []
    for k in range(10):
        if k in (1, 3, 6): ph += 1
        f.append((SP, 9, LE, (10, 11)[k // 5], "out", ph % 4, (10, 8, 3, -2, -6, -9, -9, -8, -8, -8)[k]))
    R.append(("slow", f, 6)); f = []
    for c, l in ((11, 11), (12, 11), (13, 11), (14, 11), (15, 11), (0, 11)): f.append((SP, c, LE, l, "out", ph % 4, -8))
    R.append(("stop", f, 8)); f = []
    for c, w, l in ((0, LE, 12), (0, LE, 14), (0, SU, 4), (0, SU, 5), (1, SU, 6), (2, SU, 7), (3, SU, 8), (3, SU, 8), (10, SU, 8), (11, SU, 9), (12, SU, 9), (0, SU, 9)):
        k = len(f); f.append((SL if c else SP, c, w, l, "out" if k < 7 else "stack", ph % 4, -8))
    R.append(("lose", f, 7)); R.append(("sad", [(SP, 0, SU, 10, "stack", ph % 4, -8)], 0.7))
    R.append(("up", [(SP, 0, SU, l, "stack", ph % 4, -8) for l in (12, 13, 14, 15)] + [(*REST, "stack", ph % 4, -8)], 6))
    # (the next round begins as this one ends: the wheel and the ball where they came to rest)
    return [(n, [(*p[:5], (p[5] if n not in ("hold", "bet") else ph % 4), (p[6] if n not in ("hold", "bet") and p[6] is not None else -8 if n in ("hold", "bet") or p[6] is None else p[6])) for p in q], r) for n, q, r in R]
CLIPS = {n: (q, r) for n, q, r in run()}; TURNS = {"turn": 3}
CYCLE = [(n, TURNS.get(n, 1)) for n in CLIPS]
OUT = H.parent / "roulette_pair"
if __name__ == "__main__":
    shutil.rmtree(OUT, ignore_errors=True); OUT.mkdir()
    for n, (q, _) in CLIPS.items():
        (OUT / n).mkdir()
        for k, p in enumerate(q): cell(*p).save(OUT / n / f"{k}.png")
    shutil.copy(OUT / "hold/0.png", OUT / "stand.png"); print({n: (len(q), r) for n, (q, r) in CLIPS.items()}, round(sum(TURNS.get(n, 1) * len(q) / r for n, (q, r) in CLIPS.items()), 1), "s")
