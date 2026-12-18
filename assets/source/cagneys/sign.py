"""Cagney's sign: bold serif capitals drawn pixel by pixel after the real one's (white, lit, on dark wood), a small spaced STEAKHOUSE under them. The user: "don't use our book/letter font for the sign"."""
import numpy as np
G = {
"C": "..#####.# .##...### ##.....## ##......# ##....... ##....... ##....... ###.....# .###...## ..#####..",
"A": "....##.... ....##.... ...####... ...#.##... ..##.##... ..#..###.. ..######.. .##...##.. .#....###. ###..#####",
"G": "..#####.#. .##...###. ##.....##. ##......#. ##........ ##...##### ##.....##. ###....##. .###..###. ..####..#.",
"N": "###....### .###....#. .####...#. .#.###..#. .#..###.#. .#...####. .#....###. .#.....##. .#......#. ###.....#.",
"E": "######## .##...## .##....# .##..#.. .#####.. .##..#.. .##....# .##....# .##...## ########",
"Y": "####...### .##.....#. .###...#.. ..##..##.. ...####... ....##.... ....##.... ....##.... ....##.... ...####...",
"'": "## ## .# #. .. .. .. .. .. ..", "S": ".####.# ##..### ##...## ###...# .####.. ..####. #...### ##...## ###..## #.####."}
T = {"S": ".## #.. .#. ..# ##.", "T": "### .#. .#. .#. .#.", "E": "### #.. ##. #.. ###", "A": ".#. #.# ### #.# #.#", "K": "#.# ##. #.. ##. #.#", "H": "#.# #.# ### #.# #.#", "O": ".#. #.# #.# #.# .#.", "U": "#.# #.# #.# #.# ###"}
def word(t, font, gap):
    L = [np.array([[c == "#" for c in r] for r in font[ch].split()]) for ch in t]; h = L[0].shape[0]; o = []
    for k, g in enumerate(L): o += ([np.zeros((h, gap), bool)] if k else []) + [g]
    return np.concatenate(o, 1)
def letter(a, x0, y0, x1, y1):
    """On the board's face (x0, y0 to x1, y1, the first pixels past it left out) of the picture `a`: lit letters, their glow on the wood round them."""
    big, small = word("CAGNEY'S", G, 1), word("STEAKHOUSE", T, 3); w, h = x1 - x0, y1 - y0; m = np.zeros(a.shape[:2], bool); s = np.zeros_like(m)
    top = y0 + (h - 10 - 2 - 5) // 2; bx = x0 + (w - big.shape[1]) // 2; sx = x0 + (w - small.shape[1]) // 2
    m[top:top + 10, bx:bx + big.shape[1]] = big; s[top + 12:top + 17, sx:sx + small.shape[1]] = small; l = m | s; a = a.astype(float)
    for r, k in ((2, 0.10), (1, 0.20)):
        g = np.zeros_like(l)
        for dy in range(-r, r + 1):
            for dx in range(-r, r + 1): g |= np.roll(l, (dy, dx), (0, 1))
        g[:y0] = g[y1:] = False; g[:, :x0] = g[:, x1:] = False; a[g] = a[g] * (1 - k) + np.array((255, 214, 140)) * k
    a[m] = (255, 250, 236); lower = m.copy(); lower[:top + 7] = False; a[lower] = (244, 228, 198); a[s] = (236, 214, 176); return a.round().astype(np.uint8)
