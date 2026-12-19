"""The gangway lobby's drawn pieces (tries/, the README has the jobs) made ready, in their own colours: `room()` the back, 672 x 128, the wall by rule from the drawn one (its panels came blotched) with the
side door in it, its two portholes empty for the live sea; `pieces()` what stands before it, each with its left column (px from 60 m).
By rule: the screen's top edge level, the door's warning stripes even, the banner's words."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import roughs                                                                       # noqa: E402
W, H = 672, 128
CUTS = dict(door=("a", 20, 102, 71), desk=("a", 118, 168, 89), banner=("a", 182, 236, 325), scanner=("b", 30, 170, 324), trays=("b", 192, 226, 291))       # sheet, its columns, how far it is moved
PORTHOLES = ((46.5, 28), (76, 28))                                                  # their middles in sheet a
def load(n): return np.array(Image.open(HERE / f"tries/{n}-s3.png").convert("RGB")).astype(int)
def near(m): n = np.zeros_like(m); n[1:] |= m[:-1]; n[:-1] |= m[1:]; n[:, 1:] |= m[:, :-1]; n[:, :-1] |= m[:, 1:]; return n
def cut(name):
    s, x0, x1, by = CUTS[name]; a = load(s); g = np.median(a[:, :3].reshape(-1, 3), axis=0)
    if name == "desk":                                                              # the screen: its top one level row, the corner over it gone
        a[30:32, 126:146] = g; a[32, 127:146] = (65, 72, 81); a[33, 128:145] = np.where((np.abs(a[33, 128:145] - (86, 178, 231)).sum(-1) < 400)[:, None], a[33, 128:145], (86, 178, 231)); a[33, 128:131] = (65, 72, 81)
    if name == "door":
        for y in range(80, 87):
            for x in range(33, 89): a[y, x] = (237, 192, 54) if (x + y) // 5 % 2 else (32, 35, 41)
            a[y, 33:89] += (7 if y == 80 else -8 if y == 86 else 0)
    keep = np.abs(a - g).sum(-1) >= 60; keep[:, :x0] = keep[:, x1:] = False
    for _ in range(2):                                                              # the edges: what is mostly ground goes, the rest loses its green
        e = near(~keep) & keep & (a[..., 1] > a[..., 0] + 14) & (a[..., 1] > a[..., 2] + 14); keep &= ~(e & (np.abs(a - g).sum(-1) < 170)); e &= keep
        a[..., 1] = np.where(e, np.maximum(a[..., 0], a[..., 2]), a[..., 1])
    tint = keep & (a[..., 1] > np.maximum(a[..., 0], a[..., 2]) + 4)                    # (green left between rollers and legs: the ground's goes, a shade of it is grey; the card reader's light stays)
    if name == "desk": tint[30:42, 148:164] = False
    keep &= ~(tint & (a[..., 1] > a[..., 0] + 50)); a[..., 1] = np.where(tint, np.maximum(a[..., 0], a[..., 2]), a[..., 1])
    o = np.dstack([a.clip(0, 255), np.where(keep, 255, 0)]).astype(np.uint8); o[~keep] = 0
    if name == "door":
        yy, xx = np.mgrid[:o.shape[0], :o.shape[1]]
        for cx, cy in PORTHOLES:
            far = np.hypot(xx - cx, yy - cy); z = (far >= 7.8) & (far < 10) & (a[..., 2] > a[..., 0] + 24); o[z, :3] = a[z].mean(-1, keepdims=True).astype(np.uint8); o[far < 7.8] = 0     # (glass over its rim: the rim's grey)
            for dx, dy in ((-4, -2), (-3, -3), (-2, -4), (-3, -2), (-2, -3)): o[int(cy + dy), int(cx + dx)] = (255, 255, 255, 120)
    im = Image.fromarray(o, "RGBA")
    if name == "banner": d = ImageDraw.Draw(im); roughs.word(d, 209, 22, "WELCOME", roughs.WHITE); roughs.word(d, 209, 30, "ABOARD", roughs.WHITE)
    box = im.getbbox(); return im.crop(box), box[0] + by
def wall():
    a = load("wall"); r = np.median(a[:, 30:86], axis=1); o = np.zeros((H, W, 3))
    for y0, y1 in ((16, 91), (96, 120)):                                            # (the panels' light: the drawn one's, smooth from row to row)
        o_ = np.stack([np.polyval(np.polyfit(np.arange(y0, y1), r[y0:y1, c], 1), np.arange(y0, y1)) for c in range(3)], -1); r[y0:y1] = o_
    o[:] = r[:, None]
    for x in range(24, W, 64):
        for k in range(3): z = np.r_[16:91, 96:120]; o[z, x + k - 0] = np.median(a[z][:, [24 + k, 88 + k] if k < 2 else [26, 27]].reshape(-1, 3), axis=0)
    for x in range(56, W, 128): o[8:14, x - 8:x + 8] = a[8:14, 48:64]
    return Image.fromarray(o.clip(0, 255).round().astype(np.uint8)).convert("RGBA")
def room():
    im = wall(); door, x = cut("door"); y = H - door.height; a = np.array(im); d = np.array(door); z = a[y:, x:x + door.width]
    yy, xx = np.mgrid[:d.shape[0], :d.shape[1]]; hole = np.zeros(d.shape[:2], bool); top = 92 - door.height
    for cx, cy in PORTHOLES: hole |= (xx + x - 71 - cx) ** 2 + (yy + top - cy) ** 2 < 7.8 ** 2
    z[:] = np.where((d[..., 3:] > 0) | hole[..., None], d, z); return Image.fromarray(a)
def panes(): return [[int(cx) + 71 - 9, int(cy) + 36 - 9, 19, 19] for cx, cy in PORTHOLES]
def pieces(): return {n: cut(n) for n in ("desk", "scanner", "trays", "banner")}
