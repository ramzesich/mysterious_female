"""Photo 7's lifeboat lettering set back in clean (the user, 2026-12-02: "Yes, fix the NORWEGIAN SUN lettering").

The chosen take (`p7-big-r42.png`, as generated) wrote "NARV GIAK SUN" on the boat. Here, in its rows 25 to 31:
  - the old letters (near black, lightness under 60) are painted out with the hull's colour beside them in the same row;
  - "NORW" left of the davit's arm and "EGIAN SUN" right of it, in pixel capitals 4 px wide (W 5) and 7 tall, in the take's
    own black, read whole as in her photo, the W right against the arm (the take's arm is two letters wide: in her photo
    it hides only the join of W and E);
  - the arm across those rows rebuilt from its own row just above the text (row 24, x 42 to 54), moved right a px every
    three rows as it leans, drawn over the letters.
Writes assets/ship/photos/bumbusik-7.png.  python assets/source/photos/bumbusik/letters.py
"""
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
OUT = HERE.parent.parent.parent / "ship" / "photos" / "bumbusik-7.png"
INK = (12, 13, 17)
ROWS = range(25, 32)
ARM = (42, 55)                 # the arm's columns in row 24, its outline to its outline
G = {
    "N": ["#..#", "##.#", "##.#", "#.##", "#.##", "#..#", "#..#"],
    "O": [".##.", "#..#", "#..#", "#..#", "#..#", "#..#", ".##."],
    "R": ["###.", "#..#", "#..#", "###.", "#.#.", "#..#", "#..#"],
    "W": ["#...#", "#...#", "#...#", "#.#.#", "#.#.#", "#.#.#", ".#.#."],
    "E": ["####", "#...", "#...", "###.", "#...", "#...", "####"],
    "G": [".###", "#...", "#...", "#.##", "#..#", "#..#", ".###"],
    "I": ["###", ".#.", ".#.", ".#.", ".#.", ".#.", "###"],
    "A": [".##.", "#..#", "#..#", "####", "#..#", "#..#", "#..#"],
    "S": [".###", "#...", "#...", ".##.", "...#", "...#", "###."],
    "U": ["#..#", "#..#", "#..#", "#..#", "#..#", "#..#", ".##."],
    " ": ["...", "...", "...", "...", "...", "...", "..."],
}


def stamp(px, x, top, word):
    for ch in word:
        g = G[ch]
        for dy, row in enumerate(g):
            for dx, c in enumerate(row):
                if c == "#":
                    px[top + dy, x + dx] = INK
        x += len(g[0]) + 1
    return x


def main():
    src = np.array(Image.open(HERE / "p7-big-r42.png").convert("RGB"))
    px = src.copy()
    light = src.mean(2)
    arm = src[24, ARM[0]:ARM[1]].copy()
    for y in ROWS:
        for x in range(21, 104):
            if light[y, x] < 60:                       # an old letter: the hull beside it, nearest in its row
                for d in range(1, 12):
                    for xx in (x - d, x + d):
                        if 21 <= xx < 104 and light[y, xx] >= 60 and not ARM[0] <= xx < ARM[1] + 3:
                            px[y, x] = src[y, xx]
                            break
                    else:
                        continue
                    break
    stamp(px, 22, 25, "NORW")
    stamp(px, 58, 25, "EGIAN SUN")
    for y in ROWS:
        s = (y - 24) // 3
        px[y, ARM[0] + s:ARM[1] + s] = arm
    Image.fromarray(px).save(OUT)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
