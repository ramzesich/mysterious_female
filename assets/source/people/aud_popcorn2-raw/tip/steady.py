"""Her tip made steady (2026-12-02, the user: "Examine her frames carefully. There are 'running' pixels all over her"):
PixMiniMax redrew her hair, cardigan and legs a little in every frame (pixels that shimmer while she sits still) and the
green ground left greenish specks at her edges. So each frame of `cut/` is her approved game picture (`../stand.png`, at
(4, 8)) but where she moves: her arms, hands and tub (her cell's columns from 37, rows 44 to 66, and forward of
column 52 from her chin, row 44, down to row 70, over her feet; the generator leant her head forward), taken from the frame with every colour put on her own picture's colours (and the kernels' whites); popcorn in
the air elsewhere kept as it is. The lying popcorn (`cut/floor-<i>.png`) is untouched. Into `steady/<i>.png`.
    python steady.py          (after `python cut.py 7`)"""
from pathlib import Path

import numpy as np
from PIL import Image

H = Path(__file__).resolve().parent
OX, OY = 4, 8
cut = H / "cut"
out = H / "steady"
out.mkdir(exist_ok=True)
for old in out.glob("*.png"):
    old.unlink()

stand = Image.open(H.parent / "stand.png").convert("RGBA")
still = Image.new("RGBA", (128, 96))
still.alpha_composite(stand, (OX, OY))
S = np.array(still).astype(int)
KERNELS = [(243, 247, 245), (253, 195, 169), (255, 255, 255), (238, 214, 180)]
pal = {tuple(c[:3]) for c in S.reshape(-1, 4) if c[3] > 0} | set(KERNELS)
PAL = np.array(sorted(pal))


def snap(c):
    d = ((PAL - np.array(c[:3])) ** 2).sum(1)
    return tuple(PAL[d.argmin()])


def moving(x, y):
    cx, cy = x - OX, y - OY
    return cx >= 37 and 44 <= cy <= 66 or cx >= 52 and 44 <= cy <= 70   # (her head above, her feet below: the still's)


def kernel(c):
    return c[3] > 0 and c[0] > 220 and c[1] > 170 and c[2] > 140


for f in sorted(cut.glob("[0-9]*.png"), key=lambda p: int(p.stem)):
    F = np.array(Image.open(f).convert("RGBA")).astype(int)
    O = S.copy()
    for y in range(96):
        for x in range(128):
            c = F[y, x]
            if moving(x, y):
                O[y, x] = (*snap(c), 255) if c[3] > 0 else (0, 0, 0, 0)
            elif kernel(c) and not S[y, x][3] and y - OY >= 44:     # (above her chin a light pixel is her leaning face's skin)
                O[y, x] = (*snap(c), 255)
    Image.fromarray(O.astype(np.uint8), "RGBA").save(out / f.name)
print("steady", len(list(out.glob("*.png"))))
