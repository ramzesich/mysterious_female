"""The four key pictures on one clean green, each with the ball's flat disc by rule: key-stand, key-plane, key-topple (the disc under her), key-back (her on the floor's line, the disc rolled off ahead)."""
import sys
import numpy as np
from PIL import Image, ImageDraw
from sets import H, G, BALL, FLOOR, X
def clean(f, down=0):
    a = np.array(Image.open(f).convert("RGB")).astype(int); g = (a[..., 1] - np.maximum(a[..., 0], a[..., 2])) > 70; m = (np.abs(a - BALL).sum(-1) < 120); a[g | m] = G
    return np.concatenate((np.full((down, *a.shape[1:]), G), a[:a.shape[0] - down]), 0) if down else a
def ball(a, x):
    im = Image.new("RGB", (a.shape[1], a.shape[0]), G); ImageDraw.Draw(im).ellipse((x - 12, FLOOR - 24, x + 11, FLOOR - 1), fill=BALL); b = np.array(im).astype(int); m = np.abs(a - np.array(G)).sum(-1) < 12; a = a.copy(); a[m] = b[m]; return a
K = {"stand": ("send-stand.png", 0, X), "plane": ("tries/plane-s3.png", 0, X), "topple": ("tries/topple-s3.png", 0, X), "back": ("tries/back-s3.png", 2, 112)}
if __name__ == "__main__":
    for n, (f, d, x) in K.items():
        a = clean(H / f, d); ys, xs = np.where(np.abs(a - np.array(G)).sum(-1) > 12); print(n, xs.min(), xs.max(), ys.min(), ys.max()); Image.fromarray(ball(a, x).astype(np.uint8)).save(H / f"key-{n}.png")
