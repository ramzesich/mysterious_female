"""The kid at the kids' pool made again (deck 12; the user, 2026-12-19: "Give this kid a proper animation. He's just jumping there endlessly, without a break"): his old still (64 px) brought to his size in the game, 37 px, on green at the pool's rim as the game draws it:
rough.png, 64 x 64, the floor row 52, his middle column 26, the water from column 34. ref.png: the girl at Teppanyaki, the style."""
from pathlib import Path
import numpy as np
from PIL import Image
H = Path(__file__).resolve().parent; G = (0, 200, 60)
def small(im, s, n=8):
    im = im.crop(im.getbbox()); a = np.array(im); w, h = round(im.width * s), round(im.height * s); o = np.zeros((h, w, 4), np.uint8); u = (np.arange(n) + 0.5) / n
    for y in range(h):
        for x in range(w):
            q = a[np.ix_(np.clip(((y + u) / s).astype(int), 0, im.height - 1), np.clip(((x + u) / s).astype(int), 0, im.width - 1))].reshape(-1, 4); p = q[q[:, 3] > 127]
            if len(p) * 2 < n * n: continue
            c, m = np.unique(p[:, :3], axis=0, return_counts=True); o[y, x] = (*c[(m * (1 + 0.6 * (c.sum(-1) > 90))).argmax()], 255)
    return Image.fromarray(o)
def ground():
    a = np.zeros((64, 64, 3), np.uint8); a[:] = G; a[52:] = (171, 148, 122); a[52, :34] = (196, 174, 146); a[52:, 34:] = (101, 174, 232); a[52, 34:] = (139, 207, 254); return a
if __name__ == "__main__":
    k = small(Image.open(H.parent / "poolkid_a/stand.png").convert("RGBA"), 0.62); print(k.size); o = Image.fromarray(ground()).convert("RGBA"); o.alpha_composite(k, (26 - k.width // 2, 52 - k.height)); o.convert("RGB").save(H / "rough.png")
    g = Image.open(H.parent / "teppan-raw/set-girl.png").convert("RGB"); print(g.size); g.crop((0, 12, 64, 76)).save(H / "ref.png")
