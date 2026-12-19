"""The three in the style of the dining rooms beside them (the user, 2026-12-19: "redone in the same style as the people in the adjacent dining areas. The animations and everything should be the same, just the visual style should match"):
tries/paint/all-s3.png (the tourist, the expert) and chef-s3.png (the master in his three poses), the old stills repainted after Cagney's couple, on the one green, at the old ones' size and places: set-man, -lady, -chef, -palm, -catch.png.
The plain ones they were made from: `still.py`, `ends.py` (into tries/plain/)."""
from pathlib import Path
import numpy as np
from PIL import Image
H = Path(__file__).resolve().parent; G = (0, 200, 60); P = H / "tries/paint"
def clean(im):
    a = np.array(im.convert("RGB")).astype(int); d = a[..., 1] - np.maximum(a[..., 0], a[..., 2]); g = d > 60; t = ~g & (d > 4); a[t] = np.minimum(a[t], np.maximum(a[t, 0], a[t, 2])[:, None]); a[g] = G; return a
def shrunk(a, s, cx, foot, n=8):
    """`a` at `s` about column `cx` and row `foot`: a px the commonest colour of what it covers, the darkest and the lightest favoured (teppan-raw/clips.py)."""
    h, w = a.shape[:2]; o = np.zeros_like(a); u = (np.arange(n) + 0.5) / n - 0.5
    for y in range(h):
        for x in range(w):
            Y = np.clip(np.floor(foot + (y + 0.5 + u - foot) / s).astype(int), 0, h - 1); X = np.clip(np.floor(cx + (x + 0.5 + u - cx) / s).astype(int), 0, w - 1)
            q = a[np.ix_(Y, X)].reshape(-1, 3); c, k = np.unique(q, axis=0, return_counts=True); k = k * np.where(np.abs(c - np.array(G)).sum(-1) < 12, 1.0, 1 + 0.25 * np.abs(c.mean(-1) - 128) / 128); o[y, x] = c[k.argmax()]
    return o
def low(a, x0, x1, at, n):
    b = a[:, x0:x1]; b = np.concatenate((np.full((n, x1 - x0, 3), G), b[:at], b[at + n:]), 0); b = np.concatenate((np.full((1, x1 - x0, 3), G), b[:58], b[58:71]), 0); a = a.copy(); a[:, x0:x1] = b; return a
def build():
    c = clean(Image.open(P / "chef-s3.png")); out = {}
    for k, n in enumerate(("chef", "palm", "catch")):
        f = np.full((96, 96, 3), G); f[8:60, 12:76] = c[0:52, 64 * k:64 * k + 64]; f[55:] = G; out[n] = shrunk(f, 0.9, 58, 55); out[n][55:] = np.array(Image.open(H / "tries/plain/set-chef.png").convert("RGB"))[55:]
    a = clean(Image.open(P / "all-s3.png")); out["man"], out["lady"] = a[4:76, 0:72], a[4:76, 120:192]
    # (The painter drew them 3 and 2 px taller, and a row high: rows out of his shirt over his arm and out of her under her hand, a row into their shins.)
    out["man"] = low(out["man"], 0, 38, 26, 3); out["lady"] = low(out["lady"], 33, 72, 33, 2)
    return {n: f.astype(np.uint8) for n, f in out.items()}
if __name__ == "__main__":
    L = build(); [Image.fromarray(f).save(H / f"set-{n}.png") for n, f in L.items()]
