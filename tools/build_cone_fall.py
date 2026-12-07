"""The ice cream cone's fall at the Great Outdoors' soft serve machine (the user, 2026-12-07), from its generated frames
(`assets/source/things/cone-fall/raw/`, its README) into `assets/ship/cone-fall.png`, one strip: the clip's 17 frames, then
the splat alone (`splat`); `cone-fall.json`: the frame's size, the frames' place in the 64 px box (`x0`, `y0`), `tip` (the
column of the cone's middle under the spout), `floor` (the floor's first row), `wafer` (the column the cone stands at once
it has landed), `play` ([frame, ms], the last held), `land` (the frame it touches the floor). And `cone-wafer.png`, the cone
as the gull carries it off: upside down, a little ice cream on its rim. Played by src/world/lido.js (`toppled`)."""
import json
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "assets/source/things/cone-fall/raw"
OUT = ROOT / "assets/ship"
DARK, WHITE, PEACH, WAFER, CHECK = PAL = [(46, 34, 47), (255, 255, 255), (249, 217, 200), (230, 144, 78), (171, 111, 58)]
N, TIP, FLOOR, LAND = 17, 38, 56, 12
PLAY = [[0, 70], [2, 70], [3, 70], [4, 70], [5, 60], [6, 50], [7, 50], [8, 50], [9, 40], [10, 40], [11, 40], [12, 40],
        [13, 50], [14, 70], [15, 110], [16, 0]]
# The wafer's top row in the last frame, its rows, and its middle column.
WAFER_TOP, WAFER_ROWS, WAFER_COL = 45, 7, 26
LETTERS = {"D": DARK, "W": WHITE, "P": PEACH, "O": WAFER, "B": CHECK}
SIDES = ((0, 1), (1, 0), (0, -1), (-1, 0))
# Rows put right by hand: (frame, row, column): pixels ("." empty).
BY_HAND = {(11, 36, 32): "DDD.", (11, 37, 32): "OOD."}


def mend(k):
    a = np.array(Image.open(SRC / f"b{k:02d}.png").convert("RGB")).astype(int)
    h, w, _ = a.shape
    green, floor = a[0, 0], a[60, 0]
    idx = np.full((h, w), -1)
    for y in range(h):
        for x in range(w):
            p = a[y, x]
            if np.abs(p - green).sum() < 60 or (y >= FLOOR and np.abs(p - floor).sum() < 60): continue
            if p[1] > p[0] + 25 and p[1] > p[2] + 25: continue                   # a mix with the green
            idx[y, x] = int(np.argmin([np.abs(p - np.array(c)).sum() for c in PAL]))
    idx[FLOOR + 1:] = -1
    if k < LAND: idx[FLOOR:] = -1            # (the bar the generator drew on the floor before the landing)
    # Its largest piece only.
    seen = np.zeros((h, w), bool)
    best = []
    for y0, x0 in zip(*np.nonzero(idx >= 0)):
        if seen[y0, x0]: continue
        piece, todo = [], [(y0, x0)]
        seen[y0, x0] = True
        while todo:
            y, x = todo.pop()
            piece.append((y, x))
            for q in ((y + dy, x + dx) for dy in (-1, 0, 1) for dx in (-1, 0, 1)):
                if 0 <= q[0] < h and 0 <= q[1] < w and idx[q] >= 0 and not seen[q]:
                    seen[q] = True
                    todo.append(q)
        best = max(best, piece, key=len)
    keep = np.zeros((h, w), bool)
    for q in best: keep[q] = True
    idx[~keep] = -1
    # (While it falls: no lone bit of ice cream sticking out.)
    if 0 < k < LAND + 1:
        for _ in range(2):
            body = idx > 0
            for y in range(1, h - 1):
                for x in range(1, w - 1):
                    if idx[y, x] in (1, 2) and sum(body[y + dy, x + dx] for dy, dx in SIDES) <= 1: idx[y, x] = -1
    # The outline: what touches the ice cream or the wafer by a side, all of it and nothing else.
    body, out = idx > 0, idx.copy()
    for y in range(1, h - 1):
        for x in range(1, w - 1):
            near = any(body[y + dy, x + dx] for dy, dx in SIDES)
            if idx[y, x] == 0 and not near: out[y, x] = -1
            if idx[y, x] == -1 and near: out[y, x] = 0
    out[FLOOR + 1:] = -1
    im = Image.new("RGBA", (w, h))
    for y, x in zip(*np.nonzero(out >= 0)): im.putpixel((int(x), int(y)), PAL[out[y, x]] + (255,))
    for (f, y, x0), row in BY_HAND.items():
        if f == k:
            for i, c in enumerate(row): im.putpixel((x0 + i, y), (0, 0, 0, 0) if c == "." else LETTERS[c] + (255,))
    return im


def main():
    frames = [mend(k) for k in range(N)]
    last = frames[-1]
    # The splat alone: the wafer gone, the ice cream's top closed where it stood.
    splat = last.copy()
    splat.paste((0, 0, 0, 0), (0, 0, 64, WAFER_TOP + WAFER_ROWS))
    top = WAFER_TOP + WAFER_ROWS
    for x in range(64):
        if splat.getpixel((x, top))[:3] in (WHITE, PEACH) and splat.getpixel((x, top))[3]: splat.putpixel((x, top - 1), DARK + (255,))
    # The wafer alone, as it stood, a little ice cream on its rim.
    half = 3
    wafer = Image.new("RGBA", (2 * half + 1, WAFER_ROWS + 2))
    wafer.paste(last.crop((WAFER_COL - half, WAFER_TOP, WAFER_COL + half + 1, WAFER_TOP + WAFER_ROWS)), (0, 0))
    for y, row in ((WAFER_ROWS, "DWWPWWD"), (WAFER_ROWS + 1, ".DDDDD.")):
        for x, c in enumerate(row):
            if c != ".": wafer.putpixel((x, y), LETTERS[c] + (255,))
    frames.append(splat)
    boxes = [f.getbbox() for f in frames]
    x0, y0 = min(b[0] for b in boxes), min(b[1] for b in boxes)
    x1, y1 = max(b[2] for b in boxes), max(b[3] for b in boxes)
    w, h = x1 - x0, y1 - y0
    strip = Image.new("RGBA", (w * len(frames), h))
    for i, f in enumerate(frames): strip.paste(f.crop((x0, y0, x1, y1)), (i * w, 0))
    strip.save(OUT / "cone-fall.png")
    wafer.save(OUT / "cone-wafer.png")
    json.dump(dict(w=w, h=h, x0=x0, y0=y0, tip=TIP, floor=FLOOR, wafer=WAFER_COL, waferUp=FLOOR - WAFER_TOP - wafer.height,
                   play=PLAY, land=LAND, splat=N), open(OUT / "cone-fall.json", "w"))
    print(f"cone-fall: {len(frames)} frames of {w} x {h}, from ({x0}, {y0}); the wafer {wafer.size}")


if __name__ == "__main__":
    main()
