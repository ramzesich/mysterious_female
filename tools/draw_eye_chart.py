"""The Medical Center's eye chart (plan-the-rest §7j; the user, 2026-12-07: "Plain chart for now, maybe I'll update it"): drawn by
rule from `ROWS`, so that another chart is one list changed. 20 x 30 px: a thin steel rim, white, the rows from the top down, each
centred: letters of their size (7: the one big letter; 5: the ship's signs' capitals), or, too small for letters, so many
blocks of so many px.

    python tools/draw_eye_chart.py        (then tools/build_things.py)
"""
from pathlib import Path

from PIL import Image

OUT = Path(__file__).resolve().parent.parent / "assets" / "source" / "things" / "eye-chart.png"
# (letters, their height), or (how many, px of each): a px of white between two rows.
ROWS = [("E", 7), ("FP", 5), ("TOZ", 5), (5, 2), (6, 1), (7, 1)]
W, H = 20, 30
INK, WHITE, RIM, SHADE = "#2e222f", "#ffffff", "#8a97a3", "#dfe4e8"
BIG = {"E": ("######", "##....", "##....", "#####.", "##....", "##....", "######")}
SMALL = {"F": ("###", "#..", "##.", "#..", "#.."), "P": ("##.", "#.#", "##.", "#..", "#.."), "T": ("###", ".#.", ".#.", ".#.", ".#."),
         "O": ("###", "#.#", "#.#", "#.#", "###"), "Z": ("###", "..#", ".#.", "#..", "###"), "L": ("#..", "#..", "#..", "#..", "###"),
         "E": ("###", "#..", "##.", "#..", "###"), "D": ("##.", "#.#", "#.#", "#.#", "##."), "C": ("###", "#..", "#..", "#..", "###")}


def main():
    im = Image.new("RGBA", (W, H), RIM)
    im.paste(WHITE, (1, 1, W - 1, H - 1))
    im.paste(SHADE, (1, H - 2, W - 1, H - 1))
    y = 2
    for what, size in ROWS:
        if isinstance(what, str):
            glyphs = [(BIG if size == 7 else SMALL)[c] for c in what]
            gap = 3 if len(what) == 2 else 2
            w = sum(len(g[0]) for g in glyphs) + gap * (len(glyphs) - 1)
            x = (W - w) // 2
            for g in glyphs:
                for j, row in enumerate(g):
                    for i, c in enumerate(row):
                        if c == "#":
                            im.putpixel((x + i, y + j), tuple(int(INK[k:k + 2], 16) for k in (1, 3, 5)) + (255,))
                x += len(g[0]) + gap
        else:
            step = size + 1
            x = (W - (what * step - 1)) // 2
            for i in range(what):
                im.paste(INK, (x + i * step, y, x + i * step + size, y + size))
        y += size + 1
    im.save(OUT)


if __name__ == "__main__":
    main()
