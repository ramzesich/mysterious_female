"""The chosen pair (tries/pair-s3.png, 12BC) on one flat green: the ground's blends off the outlines, his cutlery, a tangle in the generated one, drawn again: a fork down into the steak, the knife's handle over his fist: pair.png"""
from pathlib import Path
import numpy as np
from PIL import Image
H = Path(__file__).resolve().parent; G = (0, 200, 60)
def clean(im):
    a = np.array(im.convert("RGB")).astype(int); d = a[..., 1] - np.maximum(a[..., 0], a[..., 2]); g = d > 60; t = ~g & (d > 8); a[t, 1] = np.maximum(a[t, 0], a[t, 2]); thin = t & (a.max(2) > 70) & (np.roll(g, 1, 1) | np.roll(g, -1, 1) | np.roll(g, 1, 0))
    a[thin] = (a[thin] * 0.5).astype(int); a[g] = G; return a.astype(np.uint8)
def cutlery(a):
    a[50:59, 78:88] = G; a[59:63, 78:81] = G; s, l, k = (176, 184, 194), (232, 236, 240), (70, 52, 46)
    for x, y, c in ((80, 60, s), (79, 60, l), (78, 60, l), (77, 60, s), (83, 58, k), (84, 57, k), (85, 56, k), (80, 61, (60, 40, 40))): a[y, x] = c
    return a
if __name__ == "__main__":
    im = Image.fromarray(cutlery(clean(Image.open(H / "tries/pair-s3.png")))); im.save(H / "pair.png")
