"""The angry poker player's clips (row 50, 2026-12-07) cleaned: each clip's frames in their order of play into done/<clip>/:
high-a's streaks in the air taken out (only the largest piece kept) and its broken hat (9) left out, low-b's doubled hand (5)
left out. Run by hand; docs/part-11-round-3/deck7/r50_preview.py shows them."""
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
CLIPS = {"boil": ("boil-a", [1, 2, 3, 4, 5, 6]), "slam": ("slam-a", list(range(1, 13))), "turn": ("turn-a", [1, 2, 3]),
         "low": ("low-b", [1, 2, 3, 4, 6, 7, 8, 9, 10, 11]), "high": ("high-a", [1, 2, 3, 4, 6, 7, 8, 10, 11]),
         "sigh": ("sulk-b", [1, 2, 3, 4, 5, 6, 7, 8])}


def largest(im):
    a = np.array(im)
    on = a[..., 3] > 0
    lab, best, n = np.zeros(on.shape, int), (0, 0), 0
    for y, x in zip(*np.nonzero(on)):
        if lab[y, x]:
            continue
        n += 1
        todo, size = [(y, x)], 0
        lab[y, x] = n
        while todo:
            p, q = todo.pop()
            size += 1
            for c in range(max(0, p - 1), min(96, p + 2)):
                for d in range(max(0, q - 1), min(96, q + 2)):
                    if on[c, d] and not lab[c, d]:
                        lab[c, d] = n
                        todo.append((c, d))
        best = max(best, (size, n))
    a[lab != best[1]] = 0
    return Image.fromarray(a)


for clip, (src, order) in CLIPS.items():
    out = HERE / "done" / clip
    out.mkdir(parents=True, exist_ok=True)
    for k, i in enumerate(order):
        largest(Image.open(HERE / f"clips/{src}/{i}.png").convert("RGBA")).save(out / f"{k}.png")
