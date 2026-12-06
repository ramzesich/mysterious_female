"""Row 93's stage tech's clips cut out (2026-12-06): `work-a` (his hands at the lamp, pinned still to still) and
`flinch-a` (he jerks his hands to his chest and looks round, then reaches up again), PixMiniMax on the approved still's
green set (../ladder/still.png). Him in each frame: what differs from the set (the still without him: the ceiling strip,
the ladder, the lamp, the green), not green or its fringe, above his soles (row 77), without the generator's own lamp
(its light greys and whites redrawn under the plate, rows 8..22) and without specks of under 6 px apart from him.
Into ../../stagetech/work/0..8 and flinch/0..8 (88 x 136, in the still's px; the game draws the ladder and the lamp)."""
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
LAD = HERE.parent / "ladder"
OUT = HERE.parents[1] / "stagetech"
W, H, SOLE = 88, 136, 77


def green(c):
    return c[1] > 120 and c[0] < 90 and c[2] < 90 or c[1] > 60 and c[1] > c[0] + 35 and c[1] > c[2] + 35


def lampish(c, y):
    lo, hi = min(c[:3]), max(c[:3])
    return 8 <= y <= 22 and hi - lo < 40 and lo > 120


set_ = Image.new("RGBA", (W, H), (0, 200, 0, 255))
for y in range(8):
    for x in range(W):
        set_.putpixel((x, y), (41, 40, 48, 255))
for n in ("ladder", "lamp"):
    set_.alpha_composite(Image.open(LAD / f"{n}.png").convert("RGBA"))
sp = set_.load()


def cut(frame):
    f = frame.convert("RGBA").load()
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    o = out.load()
    for y in range(8, SOLE + 1):
        for x in range(W):
            c, s = f[x, y], sp[x, y]
            if green(c) or lampish(c, y):
                continue
            if max(abs(c[i] - s[i]) for i in range(3)) <= 24 and not green(s):
                continue                    # (the set's own px: the ladder, the lamp)
            o[x, y] = (c[0], c[1], c[2], 255)
    # specks: pieces of under 6 px
    seen = set()
    for y in range(H):
        for x in range(W):
            if o[x, y][3] and (x, y) not in seen:
                part, todo = [], [(x, y)]
                seen.add((x, y))
                while todo:
                    p = todo.pop()
                    part.append(p)
                    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)):
                        q = (p[0] + dx, p[1] + dy)
                        if 0 <= q[0] < W and 0 <= q[1] < H and q not in seen and o[q][3]:
                            seen.add(q)
                            todo.append(q)
                if len(part) < 6:
                    for p in part:
                        o[p] = (0, 0, 0, 0)
    return out


if __name__ == "__main__":
    for clip, src in (("work", "work-a"), ("flinch", "flinch-a")):
        (OUT / clip).mkdir(parents=True, exist_ok=True)
        for i in range(9):
            im = Image.open(HERE / src / f"{i}.png")
            # (frame 0 is the input itself: him as approved)
            fr = Image.open(LAD / "man.png").convert("RGBA") if i == 0 else cut(im)
            fr.save(OUT / clip / f"{i}.png")
            print(clip, i, fr.getbbox())
