"""The reader's gust clip in his deck chair (2026-12-02; `clips/reader-chair-gust`, PixMiniMax job
07af96a7-5429-4e30-b124-2c75f2f4499c, 8 frames pinned to the still): what moves is his newspaper, his hands and his head,
one region in every frame; the generator also redrew the chair's stripes and frame a px here and there, which must stay
still. So each frame is the approved still (`reader-chair.png`) with only the frame's largest piece of difference from it
(grown by 1 px) laid over: into clips-clean/reader-chair-gust/.    python gust_fix.py"""
from pathlib import Path

import numpy as np
from PIL import Image

base = Image.open("reader-chair.png").convert("RGBA")
A = np.array(base).astype(int)
src = sorted(Path("clips/reader-chair-gust").glob("*.png"), key=lambda p: int(p.stem))
out = Path("clips-clean/reader-chair-gust")
out.mkdir(parents=True, exist_ok=True)


def biggest(mask):
    h, w = mask.shape
    seen = np.zeros_like(mask, bool)
    best = []
    for y in range(h):
        for x in range(w):
            if not mask[y, x] or seen[y, x]:
                continue
            st, comp = [(y, x)], []
            seen[y, x] = True
            while st:
                cy, cx = st.pop()
                comp.append((cy, cx))
                for dy in (-1, 0, 1):
                    for dx in (-1, 0, 1):
                        ny, nx = cy + dy, cx + dx
                        if 0 <= ny < h and 0 <= nx < w and mask[ny, nx] and not seen[ny, nx]:
                            seen[ny, nx] = True
                            st.append((ny, nx))
            if len(comp) > len(best):
                best = comp
    m = np.zeros_like(mask, bool)
    for y, x in best:
        m[max(0, y - 1):y + 2, max(0, x - 1):x + 2] = True
    return m


for f in src:
    B = np.array(Image.open(f).convert("RGBA")).astype(int)
    keep = biggest(np.abs(A - B).sum(2) > 30)
    # (His face and hat always the still's: the generator redrew his nose's line each frame; the user, 2026-12-02: "Fix
    # his nose line". Only the paper and his hands move.)
    keep[:42, :29] = False
    C = A.copy()
    C[keep] = B[keep]
    Image.fromarray(C.astype(np.uint8), "RGBA").save(out / f.name)
    print(f.name, int(keep.sum()), "px from the frame")
