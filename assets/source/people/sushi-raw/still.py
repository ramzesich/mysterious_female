"""The three's still (tries/crisp-s3.png) cleaned: the ground one green, its blends off the outlines, the master's hands and his piece of sushi drawn again (a burger in the generated one); the tourist from
tries/crisp-s11.png (his face reads there), his eye, his moustache; both pairs of chopsticks drawn again, a piece of sushi in their tips (she seemed to play a flute): still.png, 192 x 128, room px = x + 96."""
from pathlib import Path
import numpy as np
from PIL import Image
H = Path(__file__).resolve().parent; G = (0, 200, 60)
INK = {"K": (6, 6, 10), "S": (248, 184, 152), "D": (228, 128, 106), "O": (240, 124, 36), "o": (250, 168, 104), "W": (248, 250, 246), "w": (204, 210, 212), ".": G}
HANDS = """
...KKKKK...
..KOoOoOK..
..KOOOOOK..
.KSWWWWWSK.
.KSKwwwKSK.
.KSSKKKSSK.
.KSSSKSSSSK
.KDSSKSSSSS
..KSSKDSSSS""".split()
def clean(im):
    a = np.array(im.convert("RGB")).astype(int); d = a[..., 1] - np.maximum(a[..., 0], a[..., 2]); g = d > 90; t = ~g & (d > 8); a[t] = np.minimum(a[t], np.maximum(a[t, 0], a[t, 2])[:, None]); dark = t & ((np.roll(g, 1, 1) | np.roll(g, -1, 1) | np.roll(g, 1, 0) | np.roll(g, -1, 0)))
    a[dark] = (10, 10, 14); a[g] = G; return a
def still():
    a = clean(Image.open(H / "tries/crisp-s3.png")); a[67:76, 75:88] = G
    for j, r in enumerate(HANDS):
        for i, c in enumerate(r): a[67 + j, 76 + i] = INK[c]
    b = clean(Image.open(H / "tries/crisp-s11.png")); a[60:128, :37] = b[60:128, :37]; a[98:128, 32:37] = G
    def line(x0, y0, x1, y1, c):
        n = max(abs(x1 - x0), abs(y1 - y0))
        for i in range(n + 1): a[round(y0 + (y1 - y0) * i / n), round(x0 + (x1 - x0) * i / n)] = c
    def nigiri(x, y, w=4):                                                              # x, y its top left: the fish, the rice under it
        a[y, x:x + w] = INK["O"]; a[y, x + 1] = INK["o"]; a[y + 1, x:x + w] = INK["W"]; a[y + 2, x:x + w] = INK["w"]
    K, GIN, GIND, STK, STKD = INK["K"], (206, 120, 44), (150, 80, 34), (226, 176, 112), (168, 112, 68)
    a[87:91, 31:37] = G; a[90, 31:35] = K; a[91, 31:34] = INK["S"]; a[91, 34] = K                                           # his fist, its blob of chopsticks gone
    a[74, 22:26] = GIN; a[76, 24] = K; a[77, 24] = (40, 26, 30); a[79, 24:28] = GIN; a[80, 23:28] = GIN; a[80, 23] = a[81, 23] = a[81, 24] = GIND
    line(30, 89, 42, 92, STK); line(31, 92, 42, 94, STKD); a[90:96, 38:58] = G; line(35, 90, 42, 92, STK); line(35, 92, 42, 94, STKD); nigiri(42, 90); nigiri(47, 93); nigiri(52, 93); a[93, 52:56] = (200, 60, 56); a[93, 53] = (226, 110, 96)   # (two on the plate: a salmon, a tuna)
    a[83:90, 152:158] = G; a[83:86, 158:166] = G; a[85:88, 157:162] = [[G, K, K, K, G], [K, INK["S"], INK["S"], INK["S"], K], [K, INK["S"], INK["S"], INK["S"], K]]
    line(155, 88, 163, 83, STK); line(156, 89, 163, 85, STKD); nigiri(162, 83)
    t = a[78:98, 136:153].copy(); a[78:98, 134:157] = G; a[78:98, 130:147] = t; a[96, 147:157] = (236, 238, 240); a[97, 147:157] = (150, 158, 170); a[97, 147] = a[97, 156] = G; nigiri(150, 93)     # her tower 6 px from her, a plate of her own with the next piece
    return a.astype(np.uint8)
BOX = dict(chef=(48, 32, 144, 128), man=(0, 56, 72, 128), lady=(120, 56, 192, 128))         # each one's set for the clips, x0, y0, x1, y1
if __name__ == "__main__":
    im = Image.fromarray(still()); im.save(H / "still.png")
    for n, b in BOX.items(): im.crop(b).save(H / f"tries/plain/set-{n}.png")      # (painted over since: paint.py)
