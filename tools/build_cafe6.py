"""Deck 6's Internet Cafe (64 to 74 m) made again after the Norwegian Sun's own (the user, 2026-12-18: 6C): burl wood, three curtained windows on
the live sea, the ceiling's lit strip, the indigo banner, the island in its gold frame. Its back as one picture, 480 x 128, into assets/ship/cafe6/
with cafe6.json (src/world/roompicture.js), as Cagney's (tools/build_cagneys.py). The desks, the chairs, the printer and the people stand before it, the map's.
From two generated halves in assets/source/cafe6/tries/ (assets/source/cafe6/README.md has the jobs).

    python tools/build_cafe6.py, then tools/build_ship_map.py"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from build_atrium import washed

ROOT = Path(__file__).resolve().parent.parent
SRC, OUT = ROOT / "assets/source/cafe6", ROOT / "assets/ship/cafe6"
sys.path.insert(0, str(SRC))
import roughs                                                                       # noqa: E402

W, H, WASH = 480, 128, 0.20
GLASS = np.array((143, 204, 242))
AFT = 319                           # from this column aft the picture is the aft half's (the panel with the island, the door's)


def room():
    f, t = (np.array(Image.open(SRC / f"tries/{n}-s3.png").convert("RGB")).astype(float) for n in ("fwd", "aft"))
    a = np.zeros((H, W, 3))
    a[:, :235] = f[:, :235]
    a[:, 235:319] = f[:, 67:151]                                    # the third window the first one's twin
    a[:, 235:239] = f[:, 151:155]                                   # (not the banner's edge by it)
    a[:, AFT:] = t[:, AFT - 224:]
    # The aft panels' wood brought to the forward ones': each row by the two's means there, their own grain kept.
    wood = lambda p: (p[..., 0] > p[..., 2] * 1.9) & (p[..., 0] < 215) & (p[..., 1] < 120)
    rows = np.ones((H, 3))
    for y in range(13, 122):
        u, v = f[y, 151:157], t[y, 182:254]
        p, q = u[wood(u)], v[wood(v)]
        if len(p) and len(q):
            rows[y] = p.mean(0) / q.mean(0)
    rows = np.stack([np.convolve(np.pad(rows[:, c], 6, "edge"), np.ones(13) / 13, "valid") for c in range(3)], 1)
    z = a[:, AFT:]
    z[wood(z)] = (z * rows[:, None])[wood(z)]
    # One ceiling, its lit strip and its foot the whole way: the forward half's (its lights every 42 px), the aft half's skirting.
    for x in range(W):
        a[:14, x] = f[:14, 45 + (x - 45) % 42]
        a[121:, x] = t[121:, 200]
    a = a.clip(0, 255).round().astype(np.uint8)
    im = Image.fromarray(a)
    roughs.banner(ImageDraw.Draw(im), 11, 28)                       # (its words by rule: a generator smears them)
    return np.array(im)


def panes(a):
    g = np.abs(a.astype(int) - GLASS).sum(-1) < 60
    g[:, :79] = g[:, 305:] = False                                  # (never the island's sky)
    return g


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    a = room()
    g = panes(a)
    im = np.array(washed(Image.fromarray(a).convert("RGBA"), WASH))
    im[g] = 0
    boxes = []
    for x0, x1 in ((67, 151), (151, 235), (235, 319)):
        ys, xs = np.where(g[:, x0:x1])
        boxes.append([int(x0 + xs.min()), int(ys.min()), int(xs.max() - xs.min() + 1), int(ys.max() - ys.min() + 1)])
    Image.fromarray(im).save(OUT / "room.png")
    json.dump(dict(width=W, height=H, wash=WASH, panes=boxes), open(OUT / "cafe6.json", "w"))
    print("wrote assets/ship/cafe6/room.png, cafe6.json:", boxes, int(g.sum()), "px of glass")
