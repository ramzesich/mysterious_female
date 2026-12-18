"""The Sushi Bar's sign: thin lit tubes, pixel by pixel, as the ship's own TEPPANYAKI next door (white, a faint violet glow on the black fascia). Not the books' or the letters' font (the user, of Cagney's)."""
import numpy as np
G = {"S": ".####. #....# #..... #..... .####. .....# .....# #....# .####.", "U": "#....# #....# #....# #....# #....# #....# #....# #....# .####.", "H": "#....# #....# #....# #....# ###### #....# #....# #....# #....#", "I": "# # # # # # # # #",
     "T": "####### ...#... ...#... ...#... ...#... ...#... ...#... ...#... ...#...", "E": "##### #.... #.... #.... ####. #.... #.... #.... #####", "P": "#####. #....# #....# #....# #####. #..... #..... #..... #.....",
     "A": "...#... ...#... ..#.#.. ..#.#.. .#...#. .#...#. .#####. #.....# #.....#", "N": "#....# ##...# #.#..# #.#..# #..#.# #..#.# #...## #....# #....#", "Y": "#.....# .#...#. ..#.#.. ...#... ...#... ...#... ...#... ...#... ...#...", "K": "#....# #...#. #..#.. #.#... ##.... #.#... #..#.. #...#. #....#"}
def word(t, gap):
    L = [np.array([[c == "#" for c in r] for r in G[ch].split()]) for ch in t]; o = []
    for k, g in enumerate(L): o += ([np.zeros((9, gap), bool)] if k else []) + [g]
    return np.concatenate(o, 1)
def light(a, text, cx, top, gap=5, box=None):
    """`text` on the picture `a`, its middle at cx, its first row at top; the glow kept inside `box` (x0, y0, x1, y1)."""
    w = word(text, gap); x = round(cx - w.shape[1] / 2); m = np.zeros(a.shape[:2], bool); m[top:top + 9, x:x + w.shape[1]] = w; a = a.astype(float)
    for r, k in ((2, 0.10), (1, 0.26)):
        g = np.zeros_like(m)
        for dy in range(-r, r + 1):
            for dx in range(-r, r + 1):
                if abs(dy) + abs(dx) <= r + (r > 1): g |= np.roll(m, (dy, dx), (0, 1))
        if box: keep = np.zeros_like(g); keep[box[1]:box[3] + 1, box[0]:box[2] + 1] = True; g &= keep
        a[g] = a[g] * (1 - k) + np.array((176, 164, 255)) * k
    a[m] = (250, 248, 255); return a.round().astype(np.uint8)
