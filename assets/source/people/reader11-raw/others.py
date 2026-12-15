"""Her other clips, off the flat set into clips/<name>/ (with `chair.json`, and `fruit.json`: where the game's own tangerine is in each frame, its
10 x 10 picture's top left corner, drawn behind her): look (up from the tablet, after a dash ahead), back (over her shoulder), drop (startled, into the
chair), catch, bite, lower. python others.py"""
import json
from pathlib import Path
import numpy as np
from PIL import Image
from byhand import fringe
from cut import cut, shirt, slab, specks
from fruit import ROWS, orange
from sets import H, W
HERE = Path(__file__).resolve().parent
CLIPS = {  # name: (source, frames kept, the chair's place, the tablet on the table)
    "look": ("look-1", range(0, 13), 0, False), "back": ("back-1", range(0, 13), 0, False), "drop": ("drop-3", range(0, 13), -17, True),
    "catch": ("catch-1", range(0, 13), -17, True), "bite": ("bite-3", range(0, 13), -17, True), "lower": ("lower-1", range(0, 5), -17, True)}
MASK = np.array([[c != "." for c in r] for r in ROWS])
PEEL = np.array([[c in "oOh" for c in r] for r in ROWS])
STAND = {"drop": 6, "catch": 5}              # (from which frame she sits)


def ball(a):
    """The drawn fruit's place: the game's own laid over its peel."""
    o = orange(a)
    if o.sum() < 12:
        return None
    best = None
    ys, xs = np.where(o)
    for y in range(ys.min() - 6, ys.max()):
        for x in range(xs.min() - 5, xs.max()):
            if 0 <= y <= H - 10 and 0 <= x <= W - 10:
                w = o[y:y + 10, x:x + 10]
                s = (w & PEEL).sum() - (w & ~PEEL).sum()
                if best is None or s > best[0]:
                    best = (s, x, y)
    return best[1:]


def head_at(a, still):
    """Where a still's head is in this frame: the best match of its hair (the top 11 rows of her head), as a shift."""
    best = None
    hair = still[38:49, 42:58]
    for dy in range(-3, 6):
        for dx in range(-4, 8):
            w = a[38 + dy:49 + dy, 42 + dx:58 + dx]
            e = np.abs(w[..., :3].astype(int) - hair[..., :3].astype(int)).sum(-1)[hair[..., 3] > 0].sum()
            if best is None or e < best[0]:
                best = (e, dx, dy)
    return best[1:]


def hair(a, top):
    """Blue patches in her hair (the shirt's colour the generator spilled there) the hair's grey."""
    grey = lambda p: p[3] and abs(int(p[0]) - int(p[2])) < 22 and 250 < int(p[:3].sum()) < 720
    for _ in range(3):
        b = a.copy()
        for y in range(max(top - 2, 1), top + 14):
            for x in range(1, W - 1):
                r, g, c, al = [int(v) for v in b[y, x]]
                if al and c > r + 18 and r + g + c > 250:
                    if sum(bool(grey(b[y + j, x + i])) for j in (-1, 0, 1) for i in (-1, 0, 1)) >= 3:
                        a[y, x, :3] = (0xC4, 0xC0, 0xBE)


def calm(a, top):
    """The cream and white lights that come and go in her hair one grey, and her crown grey, not skin; stray orange on her face skin again."""
    o = orange(a)
    a[o, :3] = (0xE9, 0xB3, 0x8D)
    if top is None:
        return
    xs = np.where(a[top:top + 6, :, 3].any(0))[0]
    for y in range(top, top + 7):
        for x in range(xs.min(), xs.max() + 1):
            r, g, b = [int(v) for v in a[y, x, :3]]
            if a[y, x, 3] and r + g + b > 560 and (y < top + 6 or r + g + b > 660) and (r > b + 10 or r + g + b > 640):
                if y < top + 4 or r + g + b > 620:
                    a[y, x, :3] = (0xC4, 0xC0, 0xBE)


def shoes(a):
    for y in range(86, 92):
        for x in range(50, 80):
            if a[y, x, 3]:
                r, g, b = [int(v) for v in a[y, x, :3]]
                s = r + g + b
                if y >= 88 and s > 130 and not (r > 200 and y == 88):
                    a[y, x, :3] = (0x82, 0x50, 0x36) if s > 260 or (x * 7 + y) % 3 == 0 else (0x5C, 0x37, 0x23)


def main():
    still = np.array(Image.open(HERE / "still/hold-empty.png").convert("RGBA"))
    for name, (src, frames, dx, lies) in CLIPS.items():
        o = HERE / "clips" / name
        o.mkdir(parents=True, exist_ok=True)
        for f in o.glob("*.png"):
            f.unlink()
        places = []
        for i in frames:
            a = np.array(cut(HERE / f"gen/{src}/{i:02d}.png")[0])
            if lies:                                        # (the tablet by rule, the same everywhere)
                a[62:71, 73:94] = 0
            # (the flat set's rims: anything outside her)
            a[:, 94:] = 0
            spot = ball(a)
            if spot:
                x0, y0 = spot
                hole = np.zeros((H, W), bool)
                hole[y0:y0 + 10, x0:x0 + 10] = MASK
                skin = (a[..., 0] > 170) & (a[..., 1] > 110) & (a[..., 2] > 80) & (a[..., 0].astype(int) - a[..., 2] < 110) & (a[..., 0].astype(int) - a[..., 1] < 70)
                near = np.zeros((H, W), bool)
                near[max(y0 - 1, 0):y0 + 11, max(x0 - 1, 0):x0 + 11] = True
                gone = (hole & ~skin) | (near & orange(a)) | (near & (a[..., 1] > a[..., 0].astype(int) + 8) & (a[..., 1] > 60))
                a[gone] = 0
                if name == "bite":                          # (her face behind it, from the still)
                    hx, hy = head_at(a, still)
                    for y, x in zip(*np.where(hole)):
                        sy, sx = y - hy, x - hx
                        if not a[y, x, 3] and sy < 53 and sx < 60 and still[sy, sx, 3]:
                            a[y, x] = still[sy, sx]
            places.append(spot)
            top = int(np.where(a[..., 3].any(1) & True)[0][0]) if i >= STAND.get(name, 0) else None
            if top is not None:
                hair(a, top)
                for k in range(3):
                    shirt_low(a, top + 14)
            else:
                shirt(a)
                if name == "catch" and i in (1, 2):         # (the shirt's blue in her hair behind her arm)
                    for y in range(30, 49):
                        for x in range(40, {1: 54, 2: 52}[i]):
                            r, g, b = [int(v) for v in a[y, x, :3]]
                            if a[y, x, 3] and b > r + 18 and (i == 2 or x + y < 90):
                                a[y, x, :3] = (0xC4, 0xC0, 0xBE) if r + g + b > 420 else (0x76, 0x76, 0x75)
                a[84:, :57] = 0                              # (the chair's own front foot)
            calm(a, top if (name, i) != ("drop", 5) else 32)
            if (name, i) in (("drop", 5), ("catch", 5)):     # (skin showing through her crown)
                t = int(np.where(a[30:, 40:60, 3].any(1))[0][0]) + 30
                for y in range(t, t + 7):
                    for x in range(44, 58 if y < t + 4 else 55):
                        r, g, b = [int(v) for v in a[y, x, :3]]
                        if a[y, x, 3] and r > b + 12 and r + g + b > 300:
                            a[y, x, :3] = (0xC4, 0xC0, 0xBE) if y > t else (0x45, 0x46, 0x47)
            for y in range(73, H):                          # (the chair's bluish fringe by her legs)
                for x in range(W):
                    if a[y, x, 3]:
                        r, g, b = [int(v) for v in a[y, x, :3]]
                        if b > r + 12 and r + g + b > 120:
                            a[y, x] = 0
            shoes(a)
            specks(a)
            im = np.array(fringe(Image.fromarray(a), dx))
            if lies:
                slab(im)
            Image.fromarray(im).save(o / f"{i:02d}.png")
        json.dump([dx] * len(places), open(o / "chair.json", "w"))
        if any(places):
            json.dump([[int(v) for v in p] if p else None for p in places], open(o / "fruit.json", "w"))
        print(name, places if any(places) else "")


def shirt_low(a, top):
    blue = lambda p: p[3] and int(p[2]) > int(p[0]) + 25
    b = a.copy()
    for y in range(top, 72):
        for x in range(1, W - 1):
            r, g, c, al = [int(v) for v in b[y, x]]
            if al and abs(r - c) < 40 and 330 < r + g + c < 640 and sum(bool(blue(b[y + j, x + i])) for j in (-1, 0, 1) for i in (-1, 0, 1)) >= 4:
                a[y, x, :3] = (0xA7, 0xC1, 0xE6)


if __name__ == "__main__":
    main()
