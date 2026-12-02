"""The words scratched into the catwalk rail's close-up, one line, centred: "ФСБ ПАСУТ СУКИ!" (the user's photo).

Each letter is drawn by hand on a 6 x 9 grid and scaled by its strokes (every two neighbouring cells joined by a 1 px
line at the scaled places), so the letters are bigger and still single scratches. A scratch is a dark groove with a
lit pixel under it where the steel is cut; each letter a px up or down, as a hand's line goes.
    python assets/source/closeups/engraving/scratch.py  (r2.png, take 2, to assets/ship/engraving-fsb.png)
"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw

G = {
    "Ф": ["..#...", ".####.", "#.#..#", "#.#..#", "#.#..#", ".####.", "..#...", "..#...", "..#..."],
    "С": [".####.", "#....#", "#.....", "#.....", "#.....", "#.....", "#.....", "#....#", ".####."],
    "Б": ["#####.", "#.....", "#.....", "####..", "#...#.", "#....#", "#....#", "#...#.", "####.."],
    "П": ["######", "#....#", "#....#", "#....#", "#....#", "#....#", "#....#", "#....#", "#....#"],
    "А": ["..##..", ".#..#.", ".#..#.", "#....#", "#....#", "######", "#....#", "#....#", "#....#"],
    "У": ["#....#", "#....#", ".#...#", ".#..#.", "..#.#.", "...#..", "..#...", ".#....", "#....."],
    "Т": ["######", "..#...", "..#...", "..#...", "..#...", "..#...", "..#...", "..#...", "..#..."],
    "К": ["#...#.", "#..#..", "#.#...", "##....", "##....", "#.#...", "#..#..", "#...#.", "#....#"],
    "И": ["#....#", "#....#", "#...##", "#..#.#", "#.#..#", "##...#", "#....#", "#....#", "#....#"],
    "!": ["#", "#", "#", "#", "#", "#", ".", "#", "#"],
    " ": ["..", "..", "..", "..", "..", "..", "..", "..", ".."],
}
SX, SY = 1.4, 1.375          # 6 x 9 to 8 x 12
GAP = 3
GROOVE = (52, 50, 64)
LIT = (196, 206, 202)
WAVER = [0, 1, 0, -1, 0, 1, 1, 0, -1, 0, 0, 1, 0, -1, 0]
TEXT = "ФСБ ПАСУТ СУКИ!"
RAIL = (0, 197)               # the handrail's columns, short of the end post
MID = 46                      # the handrail's middle row, less 3 (the user: "Move the phrase up a few pixels")


def width(ch):
    return round((len(G[ch][0]) - 1) * SX) + 1


def strokes(ch, x, y):
    g = G[ch]
    cells = {(c, r) for r, row in enumerate(g) for c, v in enumerate(row) if v == "#"}
    pt = lambda c, r: (x + round(c * SX), y + round(r * SY))
    lines = []
    for (c, r) in cells:
        for dc, dr in ((1, 0), (0, 1), (1, 1), (-1, 1)):
            if (c + dc, r + dr) in cells:
                # (a diagonal only where no straight pair already joins them)
                if dc and dr and ((c + dc, r) in cells or (c, r + dr) in cells):
                    continue
                lines.append((pt(c, r), pt(c + dc, r + dr)))
        lines.append((pt(c, r), pt(c, r)))
    return lines


def main(src, out):
    im = Image.open(src).convert("RGB")
    total = sum(width(ch) for ch in TEXT) + GAP * (len(TEXT) - 1)
    x = (RAIL[0] + RAIL[1]) // 2 - total // 2
    top = MID - 6
    mask = Image.new("1", im.size, 0)
    d = ImageDraw.Draw(mask)
    for i, ch in enumerate(TEXT):
        for a, b in strokes(ch, x, top + WAVER[i % len(WAVER)]):
            d.line([a, b], fill=1)
        x += width(ch) + GAP
    px, m = im.load(), mask.load()
    groove = {(x, y) for x in range(im.width) for y in range(im.height) if m[x, y]}
    for (x, y) in groove:
        if (x, y + 1) not in groove:
            px[x, y + 1] = LIT
    for (x, y) in groove:
        px[x, y] = GROOVE
    im.save(out)


if __name__ == "__main__":
    here = Path(__file__).resolve().parent
    main(*(sys.argv[1:3] or (here / "r2.png", here.parents[3] / "assets" / "ship" / "engraving-fsb.png")))
