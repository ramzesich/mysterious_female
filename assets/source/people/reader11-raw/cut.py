"""Takes her off the flat set: gen/<name>/NN.png -> clips/<name>/NN.png (132 x 104, transparent: only her and her book) and the chair's place in each
frame (clips/<name>/chair.json: px from its place at the table). python cut.py rise-f1"""
import json
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from rough import piece
from sets import CHAIR, FLOOR, TABLE, W, H
HERE = Path(__file__).resolve().parent
DARK = (30, 26, 32)
# `stands`: from which frame she is off the chair; `lies`, `book_from`: from which the book lies shut, and whose picture of it; `shorter`: rows of her shins out
CLIPS = {"rise-f1": dict(stands=18, lies=11, book_from=20, shorter=lambda i: 4 if i > 18 else 2 if i == 18 else 0, chair=lambda i, d: max(d, -19)),
         "tab-3": dict(stands=22, lies=15, shorter=lambda i: 0 if i < 22 else 3 if i == 22 else 6 if i == 23 else 8, chair=lambda i, d: d, box=(73, 62, 94, 71))}


def shape(n, x):
    p = np.array(piece(n))[..., 3] > 127
    out = np.zeros((H, W), bool)
    x0, y0 = x - p.shape[1] // 2, FLOOR - p.shape[0]
    for y in range(p.shape[0]):
        for i in range(p.shape[1]):
            if p[y, i] and 0 <= x0 + i < W:
                out[y0 + y, x0 + i] = True
    return out


def cut(path):
    a = np.array(Image.open(path).convert("RGB")).astype(int)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    green = (g > r + 55) & (g > b + 35)
    magenta = (r > g + 70) & (b > g + 70)
    table = (r > b + 120) & (g > b + 120) & (g > 170)
    her = ~(green | magenta | table)
    # the chair's place: the shape laid over the magenta
    best = max(range(-40, 5), key=lambda d: (magenta & shape("patio-chair", CHAIR + d)).sum() - 0.5 * (magenta & ~shape("patio-chair", CHAIR + d)).sum())
    out = np.zeros((H, W, 4), np.uint8)
    for y in range(H):
        for x in range(W):
            if not her[y, x]:
                continue
            c = a[y, x]
            # edge px mixed with the ground or with the flat furniture
            if c[1] > c[0] + 14 and c[1] > c[2] + 6:
                c = DARK
            elif (c[0] > c[1] + 35 and c[2] > c[1] + 30) or (c[0] > c[2] + 90 and c[1] > c[2] + 80):
                continue
            out[y, x] = (*c, 255)
    specks(out)
    left = (magenta & ~shape("patio-chair", CHAIR + best)).sum()
    return Image.fromarray(out), best, int(left)


def specks(out):
    """Loose px taken off, in place."""
    from collections import deque
    seen = np.zeros((H, W), bool)
    for y in range(H):
        for x in range(W):
            if out[y, x, 3] and not seen[y, x]:
                q, pts = deque([(y, x)]), []
                seen[y, x] = True
                while q:
                    p = q.popleft()
                    pts.append(p)
                    for dy in (-1, 0, 1):
                        for dx in (-1, 0, 1):
                            u, v = p[0] + dy, p[1] + dx
                            if 0 <= u < H and 0 <= v < W and out[u, v, 3] and not seen[u, v]:
                                seen[u, v] = True
                                q.append((u, v))
                if len(pts) < 12:
                    for p in pts:
                        out[p] = 0


BOOK = (76, 63, 92, 73)           # (the shut book's box on the table)


def shirt(a):
    """Her shirt's grey patches (the generator's, at the chest as she leans back) its own blue."""
    blue = lambda p: p[3] and p[2] > int(p[0]) + 25
    for _ in range(4):
        b = a.copy()
        for y in range(46, 66):
            for x in range(1, W - 1):
                r, g, c, al = [int(v) for v in b[y, x]]
                if al and abs(r - c) < 40 and 330 < r + g + c < 640:
                    if sum(bool(blue(b[y + dy, x + dx])) for dy in (-1, 0, 1) for dx in (-1, 0, 1)) >= 4:
                        a[y, x, :3] = (0xA7, 0xC1, 0xE6)


def slab(a):
    """The shut tablet on the table, by rule: 16 px long, four rows, no notches."""
    o, t, l = (30, 26, 38), (52, 57, 72), (84, 92, 112)
    for y, row in ((65, (o, t, o)), (66, (o, t, o)), (67, (o, l, o)), (68, (o, o, o))):
        for x in range(75, 91):
            if y == 68 and x in (75, 90) or y == 65 and x in (75, 90):
                continue
            a[y, x] = (*(row[0] if x == 75 else row[2] if x == 90 else row[1]), 255)


def mend(im, stands, book, shorter, box):
    """The bluish fringe of the flat chair beside her legs taken off, her shoes brown as they were (the generator had them black once she slid back),
    the one shut book while it lies there, and `shorter` rows of her shins out: standing she came 64 px tall, next to Bumbusik's 59."""
    a = np.array(im)
    if book is not None:
        x0, y0, x1, y1 = box
        a[y0:y1, x0:x1] = 0
    for y in range(64 if stands else 73, H):
        for x in range(W):
            if a[y, x, 3]:
                r, g, b = [int(v) for v in a[y, x, :3]]
                if b > r + 12 and r + g + b > 120:
                    # (in her trousers a shade or their outline; beside them the chair's fringe)
                    white = [i for i in range(W) if a[y, i, 3] and a[y, i, :3].min() > 185]
                    if stands and white and x > min(white):
                        a[y, x, :3] = (0xC4, 0xC0, 0xBE) if r + g + b > 420 else DARK
                    else:
                        a[y, x] = 0
    xs = np.where(a[80:86, :, 3].any(0))[0]
    for y in range(87, 92):
        for x in range(W):
            if a[y, x, 3]:
                r, g, b = [int(v) for v in a[y, x, :3]]
                if x < xs.min() - 2 or (abs(r - b) < 16 and 200 < r + g + b < 520 and y < 88):
                    a[y, x] = 0
                elif y >= 88 and ((abs(r - b) < 16 and 130 < r + g + b) or (r > 215 and b > 180)):
                    a[y, x, :3] = (0x5C, 0x37, 0x23) if y == 89 or x % 3 == 0 else (0x82, 0x50, 0x36)
    # (half of the rows out above her knees, half under: no step in a leaning leg)
    for cut_at, n in ((80, shorter // 2), (68, shorter - shorter // 2)):
        if n:
            a[n:cut_at] = a[:cut_at - n].copy()
            a[:n] = 0
    if stands:
        shirt(a)
        for y in range(66, 83):                     # (the front of her trousers outlined in every row)
            xs = [x for x in range(40, 73) if a[y, x, 3]]
            if xs and int(a[y, xs[-1], :3].sum()) > 420:
                a[y, xs[-1] + 1] = (*DARK, 255)
    specks(a)
    if book is not None:
        x0, y0, x1, y1 = box
        if isinstance(book, str):
            slab(a)
        else:
            a[y0:y1, x0:x1] = book
    return Image.fromarray(a)


def compose(her, dx, ground=(150, 205, 238, 255)):
    im = Image.new("RGBA", (W, H), ground)
    for n, x in (("patio-chair", CHAIR + dx), ("patio-table", TABLE)):
        p = piece(n)
        im.alpha_composite(p, (x - p.width // 2, FLOOR - p.height))
    im.alpha_composite(her)
    return im


if __name__ == "__main__":
    from fetch import strip
    for name in sys.argv[1:]:
        o = HERE / "clips" / name
        o.mkdir(parents=True, exist_ok=True)
        c = HERE / "gen" / name / "over"
        c.mkdir(exist_ok=True)
        places, done = [], []
        for f in sorted((HERE / "gen" / name).glob("[0-9]*.png")):
            im, dx, left = cut(f)
            done.append([f, im])
            places.append(dx)
            print(f.stem, dx, left, end=" | ")
        print()
        k = CLIPS[name]
        box = k.get("box", BOOK)
        x0, y0, x1, y1 = box
        book = np.array(done[k["book_from"]][1])[y0:y1, x0:x1] if "book_from" in k else "slab"
        for i, (f, im) in enumerate(done):
            places[i] = k["chair"](i, places[i])
            im = mend(im, i > k["stands"], book if "lies" in k and i >= k["lies"] else None, k["shorter"](i), box)
            if name.startswith("tab") and i in (11, 12, 13, 14):      # (the notches in its top as she lays it down)
                for x in range(80, 94):
                    im.putpixel((x, 64), (0, 0, 0, 0))
            if name == "tab-3":                                      # (the user's frames, and the same specks off the rest by rule)
                from byhand import FRAMES, fringe, user
                im.save(o / f.name)
                im = user(i, im) if i in FRAMES else fringe(im, places[i])
            im.save(o / f.name)
            compose(im, places[i]).save(c / f.name)
        json.dump(places, open(o / "chair.json", "w"))
        strip("over-" + name, folder=c, k=4, cols=7)
