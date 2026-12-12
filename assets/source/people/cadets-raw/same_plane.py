"""Her held paper plane made his (the user: "her plane didn't match the UD, so she needs the same plane"): his plane's
own pixels (UD, throw/tm2/00.png, rows 16 to 20) put in her hand in every frame of UG (throw/tf2) where she holds one, by
her plane's bottom-left corner, her own plane taken out first; her fingers and their outline are never drawn over (the
plane rests behind them, as his does). throw/tf2 -> throw/tf2-plane; cadet-f.png -> cadet-f-plane.png."""
from pathlib import Path
import shutil
import numpy as np
from PIL import Image

D = Path(__file__).resolve().parent
his = np.array(Image.open(D / "throw/tm2/00.png").convert("RGBA"))
SKIN = {(0xe2, 0x90, 0x65), (0xe5, 0x99, 0x6e), (0xd6, 0x81, 0x5b), (0xad, 0x54, 0x39), (0x9a, 0x45, 0x2d),
        (0x35, 0x12, 0x08), (0x22, 0x0d, 0x05), (0x49, 0x19, 0x0c), (0xe3, 0xb3, 0x95), (0x1b, 0x0b, 0x05)}
HERS = {(0x65, 0x78, 0x87), (0x6c, 0x80, 0x90), (0x54, 0x64, 0x73), (0x4d, 0x57, 0x60), (0xf8, 0xfa, 0xfa),
        (0xc1, 0xd0, 0xd8)}
# his plane: rows 16 to 19 whole, row 20 left of his fingers (x 37 to 40)
PATCH = []
for y in range(16, 21):
    for x in range(36, 50):
        c = tuple(int(v) for v in his[y, x, :3])
        if not his[y, x, 3] or c in SKIN:
            continue
        if y == 20 and x > 40:
            continue
        PATCH.append((x, y, his[y, x].copy()))
HIS_LEFT19, HIS_BOTTOM = 38, 20


def mend(src, dst):
    a = np.array(Image.open(src).convert("RGBA"))
    mine = np.array([[a[y, x, 3] > 0 and tuple(int(v) for v in a[y, x, :3]) in HERS for x in range(64)] for y in range(64)])
    mine[:12] = False
    mine[29:] = False
    mine[:, :36] = False                       # (only in front of her and over her hands: her shirt's greys are not the plane)
    ys, xs = np.nonzero(mine)
    rows = [y for y in set(ys.tolist()) if (ys == y).sum() >= 3]   # its lowest row of 3 or more (a lone grey between
    bottom = max(rows) if rows else 0                               # her fingers is not the plane's edge)
    if len(xs) < 12 or not (ys == bottom - 1).any():   # no plane held in this frame (thrown, or in her pocket)
        shutil.copy(src, dst)
        return None
    left = xs[ys == bottom - 1].min()          # her plane's left end on its second-lowest row (his row 19)
    dx, dy = left - HIS_LEFT19, bottom - HIS_BOTTOM
    a[mine] = 0
    for x, y, px in PATCH:
        X, Y = x + dx, y + dy
        if a[Y, X, 3] and tuple(int(v) for v in a[Y, X, :3]) in SKIN:
            continue
        a[Y, X] = px
    Image.fromarray(a).save(dst)
    return dx, dy


(D / "throw/tf2-plane").mkdir(exist_ok=True)
HELD = (0, 1, 2, 11, 12)                       # the frames she holds one (3 the throw, 4 to 10 her hand empty or at her pocket)
for i in range(13):
    if i in HELD:
        print(i, mend(D / f"throw/tf2/{i:02d}.png", D / f"throw/tf2-plane/{i:02d}.png"), end="; ")
    else:
        shutil.copy(D / f"throw/tf2/{i:02d}.png", D / f"throw/tf2-plane/{i:02d}.png")
print(mend(D / "cadet-f.png", D / "cadet-f-plane.png"))
