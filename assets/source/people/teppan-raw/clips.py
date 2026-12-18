"""Teppanyaki's six, their clips from the raw frames (tries/): each frame the still's own pixels but for what truly moves, cut off the green and off the generator's counter (the room has its own), 80 x 80: ../teppan_girl/, _dad/, _lanky/, _strong/ with their chairs and
plates (the floor the cell's foot), ../teppan_him/, _her/ the chefs (16 px up in the game, what the counter hides a plain block). What the generator tossed (a red ball) is a shrimp: on her spatula here, in the air the game's (src/world/topdeck.js `ShrimpToss`).
python clips.py prints where it leaves the spatula; tries/clips.png every frame."""
import shutil, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H.parent / "lobos-raw"))
from cut import parts
from still import clean, G
Gr = np.array(G); SET = {n: np.array(Image.open(H / f"set-{n}.png").convert("RGB")).astype(int) for n in ("girl", "dad", "lanky", "strong", "chefm", "chefw")}
ground = lambda a: np.abs(a - Gr).sum(-1) < 12
SHRIMP = {(0, 1): 1, (0, 2): 1, (1, 0): 1, (1, 1): 2, (1, 2): 1, (1, 3): 1, (2, 0): 1, (2, 1): 3, (2, 3): 2, (3, 1): 3, (3, 4): 3, (2, 4): 1}
PINK = {1: (246, 150, 118), 2: (255, 206, 180), 3: (206, 92, 78)}
def shrimp(a, x, y):
    for (v, u), c in SHRIMP.items(): a[y - 2 + v, x - 2 + u] = PINK[c]
def keep(a, who):
    Y, X = np.mgrid[:a.shape[0], :a.shape[1]]
    k = {"girl": (X < 40) | (X < 60) & (Y < 46), "lanky": (X < 40) | (X < 60) & (Y < 47), "dad": (X > 30) | (X > 12) & (Y < 46), "strong": (X > 30) | (X > 12) & (Y < 47), "chefm": (Y < 66) & ~((X > 70) & (Y > 50)) & ~((X < 18) & (Y > 48)), "chefw": (Y < 66)}[who]
    a = a.copy(); a[~k] = G
    if not who.startswith("chef"): a[79][ground(a)[78]] = G
    return a
BALL = {}
def frame(who, clip, i, last):
    s = SET[who]
    if i in (0, last): a = s.copy()
    else:
        a = clean(Image.open(H / f"tries/{clip}/{i:02d}.png")); Y, X = np.mgrid[:a.shape[0], :a.shape[1]]
        red = (a[..., 0] > 110) & (a[..., 1] < 95) & (a[..., 2] < 95) & (a[..., 0] > a[..., 1] * 1.7)
        if clip == "flip" and i >= 4:
            b = red & (X > 54) & (Y < 67); b = (b | np.roll(b, 1, 0) | np.roll(b, -1, 0) | np.roll(b, 1, 1) | np.roll(b, -1, 1)) & (X > 54) if b.any() else b
            if b.any(): ys, xs = np.where(red & (X > 54) & (Y < 67)); BALL[i] = (round(xs.mean()), round(ys.mean())); a[b] = G
        if clip == "catch" and i <= 4:
            for q in parts(~ground(a)):
                if len(q) < 60 and np.mean([p[1] for p in q]) < 46 and max(p[0] for p in q) < 44: a[tuple(np.array(q).T)] = G
        if clip == "snap": a[(X > 45) & (Y < 45)] = G
        o = s.copy()
        for q in parts(np.abs(a - s).sum(-1) > 54):
            if len(q) >= 3:
                for p in q: o[p] = a[p]
        a = o
    a = keep(a, who)
    for q in parts(~ground(a)):
        if len(q) < 12:
            for p in q: a[p] = G
    return a
# Their size in the game (the user, 2026-12-18: "the background people are too big": seated they stood 62 to 67 px, Cagney's couple 52, she 59 on her feet): each frame whole about the cell's middle column and its foot, a px the commonest colour of
# what it covers, the darkest and the lightest favoured (an outline, an eye), so that nothing blurs. The room's counter is 7 px lower with them (tools/build_teppanyaki.py); the girl, smaller, has her chair's legs `LEGS` px longer.
SCALE = {"girl": 0.74, "dad": 0.8, "lanky": 0.8, "strong": 0.8, "chefm": 0.86, "chefw": 0.86}; LEGS = {"girl": 2}
def shrunk(im, s, legs=0, n=8):
    a = np.array(im).astype(float); o = np.zeros((80, 80, 4), np.uint8); k = np.array([0.3, 0.59, 0.11]); u = (np.arange(n) + 0.5) / n - 0.5
    for y in range(80):
        yi = np.floor(80 + (y + 0.5 + u - 80) / s).astype(int)
        for x in range(80):
            xi = np.floor(40 + (x + 0.5 + u - 40) / s).astype(int); v, w = (yi >= 0) & (yi < 80), (xi >= 0) & (xi < 80); p = a[yi[v]][:, xi[w]].reshape(-1, 4); p = p[p[:, 3] > 127][:, :3]
            if len(p) * 2 < n * n: continue
            c, m = np.unique(p, axis=0, return_counts=True); o[y, x] = (*c[(m * (1 + np.abs(c @ k - p.mean(0) @ k) / 120)).argmax()], 255)
    if legs: o = np.concatenate((o[legs:74], np.repeat(o[73:74], legs, 0), o[74:]), 0)
    return Image.fromarray(o)
def cell(a, who, ball=None):
    c = shrunk(whole(a, who), SCALE[who], LEGS.get(who, 0))
    if ball: o = np.array(c); x, y = spot(ball); b = np.zeros((80, 80, 3), int); shrimp(b, x, y); m = b.any(-1); o[m, :3] = b[m]; o[m, 3] = 255; c = Image.fromarray(o)
    return c
spot = lambda p: (round(40 + (p[0] - 4 - 40) * SCALE["chefw"]), round(80 + (p[1] - 4 - 80) * SCALE["chefw"]))
def whole(a, who):
    if who.startswith("chef"): a = a.copy(); a[66:84, 34:54] = (236, 238, 238) if who == "chefm" else (40, 36, 42); a = a[4:84, 4:84]; return Image.fromarray(np.dstack((a, np.where(ground(a), 0, 255))).astype(np.uint8))
    r = np.dstack((a, np.where(ground(a), 0, 255))).astype(np.uint8); c = np.zeros((80, 80, 4), np.uint8); c[:, 4:76] = r; return Image.fromarray(c)
L = {"teppan_girl": ("girl", dict(eat=("girl", [0, 0, 0, 1, 2, 3, 3, 4, 5, 6, 7, 8, 9, 10, 10, 11, 12, 12, 11, 12, 13, 14, 15, 0, 0, 0]), cheer=("cheer", [0, 1, 2, 3, 3, 4, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 0]))),
     "teppan_dad": ("dad", dict(eat=("dad", [0, 0, 1, 2, 3, 4, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 14, 13, 12, 11, 10, 9, 0, 0, 0, 0]), lean=("lean", [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 0]))),
     "teppan_lanky": ("lanky", dict(hold=("snap", [0, 0, 0, 0, 8, 9, 9, 10, 10, 11, 10, 10, 9, 8, 0, 0, 0, 0, 0, 14, 14, 15]), snap=("snap", [0, 1, 2, 2, 3, 4, 4, 5, 6, 7, 7, 12, 12, 13, 12, 13, 14, 15, 0]))),
     "teppan_strong": ("strong", dict(hold=("catch", [0, 0, 0, 0, 0, 14, 15, 15, 0, 0, 0, 0, 10, 10, 11, 0]), catch=("catch", [0, 1, 2, 3, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 12, 13, 12, 13, 14, 15, 0]))),
     "teppan_him": ("chefm", dict(chop=("chop", [0, 1, 2, 3, 4, 5, 6, 7, 8, 7, 6, 5, 4, 3, 2, 1]), flourish=("flourm", [1, 4, 5, 6, 7, 8, 9, 2, 12]))),
     "teppan_her": ("chefw", dict(hold=("flip", [0, 0, 0, 1, 1, 2, 2, 3, 3, 2, 2, 3, 3, 2, 1, 0]), flip=("flip", [0, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12]), flourish=("flourw", [1, 3, 4, 5, 6, 7, 8, 10, 12])))}
if __name__ == "__main__":
    F = ImageFont.truetype("arialbd.ttf", 15); rows = []
    for who, (n, C) in L.items():
        o = H.parent / who; shutil.rmtree(o, ignore_errors=True); o.mkdir()
        for c, (src, fr) in C.items():
            last = max(int(f.stem) for f in (H / f"tries/{src}").glob("*.png")); (o / c).mkdir(); P = [cell(frame(n, src, i, last), n, BALL.get(i) if src == "flip" and i <= 7 else None) for i in fr]; [p.save(o / c / f"{k}.png") for k, p in enumerate(P)]; rows.append((f"{who} {c}", P))
        cell(SET_ := keep(SET[n], n), n).save(o / "stand.png")
    N = 14; tot = sum(-(-len(p) // N) for _, p in rows); s = Image.new("RGB", (N * 160, tot * 146), (84, 88, 102)); d = ImageDraw.Draw(s); y = 0
    for t, P in rows:
        for k, p in enumerate(P):
            if k and k % N == 0: y += 146
            if k % N == 0: d.text((3, y), f"{t} {k}", "white", F)
            q = p.crop((0, 0 if "teppan_h" in t else 10, 80, 64 if "teppan_h" in t else 74)).resize((160, 128), 0); s.paste(q, (k % N * 160, y + 17), q)
        y += 146
    s.save(H / "tries/clips.png"); print("the shrimp leaves her spatula: px from the grill's middle, px up from her cell's foot (her `dy` more in the game):", {i: (spot(p)[0] - 40, 80 - spot(p)[1]) for i, p in BALL.items()}); print({w: {c: len(f) for c, (_, f) in C.items()} for w, (_, C) in L.items()})
