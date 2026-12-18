"""The chosen pair (tries/pair-s27.png) on one flat green, the green seen through the glasses made pale glass: pair.png"""
from pathlib import Path
import numpy as np
from PIL import Image
H = Path(__file__).resolve().parent; GREEN = (0, 200, 60)


def key(a):
    r, g, b = (a[..., i].astype(int) for i in range(3))
    return g - np.maximum(r, b) > 95


def clean(im):
    a = np.array(im.convert("RGB")); ground = key(a)
    r, g, b = (a[..., i].astype(int) for i in range(3))
    tint = ~ground & (g - np.maximum(r, b) > 14)
    for y, x in zip(*np.where(tint)):
        if 48 <= y <= 60 and 24 < x < 60: a[y, x] = (206, 214, 214)                     # glass
        else: m = min(a[y, x, 0], a[y, x, 2]); a[y, x, 1] = max(a[y, x, 0], a[y, x, 2])
    a[ground] = GREEN
    return Image.fromarray(a), int(tint.sum())


if __name__ == "__main__":
    im, n = clean(Image.open(H / "tries/pair-s27.png")); im.save(H / "pair.png"); print(n, "tinted px mended")
    im.resize((880, 880), 0).save(__import__("os").environ["LOCALAPPDATA"] + "/Temp/bumbusik-fill/rest/pair.png")
