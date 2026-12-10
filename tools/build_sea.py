"""The sea's surface (the user, 2026-12-10: "a good-looking sea surface ..., with mild small waves", in the old sea's
own tones; try 5 of eight, `assets/source/sea/README.md`) into `assets/ship/sea/near.png`, and `sea.json`: the water's
blue by depth and the tile's width, from which the game draws its sea, close up and (shrunk) in the wide views
(src/sea.js).

    python tools/build_sea.py

1. The generated picture's top (its first 46 rows) had blotches of two or three blues in irregular patches: a clean
   base blue is laid row by row there (the same three blues, in order, their borders gently wavy, each wave a whole
   number of periods over the tile), and every stroke (a pixel unlike the one above and below it) is kept.
2. It tiles across: 48 px are taken off its right end and laid over its start, each row cut where the two agree
   (a least-mismatch cut, carried down the rows by dynamic programming), so it repeats with no seam (296 px).
3. The water's blue by depth (`sea.json`'s `depth`, the user's 6d of the sea lab, tools/sea_lab.html, 2026-12-10):
   the picture's wave lines taken out (a px two or more blues off the commonest blue of the box 9 rows by 41 px round
   it), each row's mean blue, smoothed over 21 rows and never lighter going down. The game lays the water by it with
   short streaks of the next blue and draws its small crests by rule over it; the picture itself is not shown close
   up (moved as a still, by any rule, it read as a strip or a jelly: "the motion looks awful").

The game makes the sunset's copy itself (`src/sea.js`): each of the blues goes to its sunset twin.
"""
import json
import math
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "assets/source/sea/try5.png"
OUT = ROOT / "assets/ship/sea"

TOP = 46            # rows whose base is laid again
OVERLAP = 48        # px off the right end, laid over the start
A, B, C = (0x8f, 0xd3, 0xff), (0x6f, 0xb6, 0xe6), (0x5a, 0xa8, 0xe6)
# The blues from light to dark (the old rows' own: every colour of the picture is one of them).
RAMP = ["ffffff", "c7f0ff", "a9dcf7", "8fd3ff", "7cc3ee", "6fb6e6", "5aa8e6", "4d9be6", "4d93d6", "4489d6", "428bd4",
        "3a7cc8", "3a79c2", "336fb8", "336db4", "2c63a8", "2c61a6", "265597", "1f4a87", "1b4178"]
RAMP = [tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) for h in RAMP]


def base(x, y, wt):
    b1 = 8 + round(1.2 * math.sin(2 * math.pi * 3 * x / wt) + 0.8 * math.sin(2 * math.pi * 7 * x / wt + 1))
    b2 = 34 + round(1.5 * math.sin(2 * math.pi * 2 * x / wt + 2) + 0.8 * math.sin(2 * math.pi * 5 * x / wt))
    return A if y < b1 else B if y < b2 else C


def clean_top(px, w, h, wt):
    out = [row[:] for row in px]
    for y in range(TOP):
        for x in range(w):
            c = px[y][x]
            up = px[y - 1][x] if y else None
            dn = px[y + 1][x] if y + 1 < h else None
            lone = c != up and c != dn
            beside = sum(1 for dx in (-1, 1) if 0 <= x + dx < w and px[y][x + dx] == c)
            stroke = lone and (c not in (A, B, C) or (c != base(x, y, wt) and beside >= 1))
            if not stroke:
                out[y][x] = base(x, y, wt)
    return out


def seamless(px, w, h):
    wt = w - OVERLAP

    def cost(y, c):
        return sum(sum(abs(a - b) for a, b in zip(px[y][wt + x], px[y][x])) for x in range(max(0, c - 2), min(OVERLAP, c + 2)))

    D = [[0] * OVERLAP for _ in range(h)]
    P = [[0] * OVERLAP for _ in range(h)]
    for c in range(OVERLAP):
        D[0][c] = cost(0, c)
    for y in range(1, h):
        for c in range(OVERLAP):
            best = min((D[y - 1][c + d], c + d) for d in (-1, 0, 1) if 0 <= c + d < OVERLAP)
            D[y][c] = best[0] + cost(y, c)
            P[y][c] = best[1]
    c = min(range(OVERLAP), key=lambda k: D[h - 1][k])
    cuts = [0] * h
    for y in range(h - 1, -1, -1):
        cuts[y], c = c, P[y][c]
    return [[px[y][wt + x] if x < cuts[y] else px[y][x] for x in range(wt)] for y in range(h)], wt


def depth_curve(near):
    """See 3. above: a float index into RAMP for each row."""
    import numpy as np
    k = {c: i for i, c in enumerate(RAMP)}
    idx = np.array([[k[near.getpixel((x, y))] for x in range(near.width)] for y in range(near.height)])
    h, w = idx.shape
    def box(a, ry, rx):           # sum over the box (2ry+1) x (2rx+1), rows clamped, columns wrapping
        a = np.pad(a, ((ry, ry), (0, 0)), mode="edge")
        a = np.concatenate([a[:, -rx:], a, a[:, :rx]], axis=1)
        c = np.cumsum(np.cumsum(np.pad(a, ((1, 0), (1, 0))), 0), 1)
        return c[2 * ry + 1:, 2 * rx + 1:] - c[:-2 * ry - 1, 2 * rx + 1:] - c[2 * ry + 1:, :-2 * rx - 1] + c[:-2 * ry - 1, :-2 * rx - 1]
    counts = np.stack([box((idx == i).astype(float), 4, 20) for i in range(len(RAMP))])
    base = counts.argmax(0)
    calm = np.where(np.abs(base - idx) >= 2, base, idx).astype(float)
    m = calm.mean(axis=1)
    s = np.convolve(np.pad(m, 10, mode="edge"), np.ones(21) / 21, mode="valid")
    return [round(float(v), 3) for v in np.maximum.accumulate(s)]


def main():
    im = Image.open(SRC).convert("RGB")
    w, h = im.size
    px = [[im.getpixel((x, y)) for x in range(w)] for y in range(h)]
    px = clean_top(px, w, h, w - OVERLAP)
    px, wt = seamless(px, w, h)
    out = Image.new("RGB", (wt, h))
    for y in range(h):
        for x in range(wt):
            out.putpixel((x, y), px[y][x])
    OUT.mkdir(parents=True, exist_ok=True)
    out.save(OUT / "near.png")
    (OUT / "sea.json").write_text(json.dumps({"width": wt, "depth": depth_curve(out)}) + "\n")
    print(f"near.png {wt} x {h}, sea.json")


if __name__ == "__main__":
    main()
