"""The swinging cabin door's own frames mended (the user, 2026-12-10, of deck 8's door opener at 135.6 m: "Carefully inspect
the frames of the opening and closing door. I saw a few layering issues there, and the door changing pixel colors between
frames"): `door-burst/` to `door-burst-mended/`, which tools/build_gags.py reads.

The generator left frames 1 to 11 with 13 to 21 colours of its own over the shut door's 9 (specks, edges and shades that
change from frame to frame) and holes in the leaf (most where it is edge-on over the doorway), through which whoever stands
in the doorway showed. Frames 0 and 12 are the world's shut door itself, kept exactly (its inset lines are holes by design:
the wall shows through them). In the others, by rule:
1. every pixel onto the nearest of the shut door's own colours, or the wall's (which the clip keeps where it shows);
2. holes inside the leaf (right of the jamb, under the top casing: `LEAF`) filled from their own neighbours, the commonest
   colour round them, while a hole has opaque pixels on both sides of it along its row and its column within `GAP` px, or
   six of its eight neighbours (five made a blob of the handle edge-on, frame 10); the jamb and the casing are left alone;
3. a lone speck (all eight neighbours one other colour) takes that colour.

    python mend_door.py        (from this folder; then tools/build_gags.py)
"""
from collections import Counter
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
SRC, OUT = HERE / "door-burst", HERE / "door-burst-mended"
WALL = (233, 223, 204)
LEAF = (28, 52)          # the leaf's area: from this column (the jamb is 23 to 27) and this row (the top casing 47 to 51) on
GAP = 2


def nearest(c, cols):
    return min(cols, key=lambda k: (k[0] - c[0]) ** 2 + (k[1] - c[1]) ** 2 + (k[2] - c[2]) ** 2)


def mend(im, cols):
    w, h = im.size
    px = im.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a:
                px[x, y] = nearest((r, g, b), cols) + (255,)
    # (Only the leaf's own pixels count as its neighbours: the jamb and the casing round the open doorway would draw the fill
    # into the doorway's corners.)
    opaque = lambda x, y: LEAF[0] <= x < w and LEAF[1] <= y < h and px[x, y][3] > 0
    for _ in range(4):
        fills = []
        for y in range(LEAF[1], h - 1):
            for x in range(LEAF[0], w - 1):
                if opaque(x, y):
                    continue
                row = any(opaque(x - k, y) for k in range(1, GAP + 1)) and any(opaque(x + k, y) for k in range(1, GAP + 1))
                col = any(opaque(x, y - k) for k in range(1, GAP + 1)) and any(opaque(x, y + k) for k in range(1, GAP + 1))
                around = [px[x + dx, y + dy][:3] for dx in (-1, 0, 1) for dy in (-1, 0, 1) if (dx or dy) and opaque(x + dx, y + dy)]
                if (row and col) or len(around) >= 6:
                    fills.append((x, y, Counter(around).most_common(1)[0][0]))
        if not fills:
            break
        for x, y, c in fills:
            px[x, y] = c + (255,)
    for y in range(LEAF[1] + 1, h - 1):
        for x in range(LEAF[0] + 1, w - 1):
            if not opaque(x, y):
                continue
            around = [px[x + dx, y + dy] for dx in (-1, 0, 1) for dy in (-1, 0, 1) if dx or dy]
            if all(p[3] for p in around) and len(set(p[:3] for p in around)) == 1 and around[0][:3] != px[x, y][:3]:
                px[x, y] = around[0]
    return im


def main():
    OUT.mkdir(exist_ok=True)
    shut = Image.open(SRC / "0.png").convert("RGBA")
    cols = sorted(set(p[:3] for p in shut.getdata() if p[3])) + [WALL]
    for i in range(13):
        im = Image.open(SRC / f"{i}.png").convert("RGBA")
        if i not in (0, 12):
            im = mend(im, cols)
        im.save(OUT / f"{i}.png")
    print("wrote", OUT)


if __name__ == "__main__":
    main()
