"""The view through deck 6's binoculars on the promenade's sill (part 11's third round, deck 6's 13; the user's D5,
2026-12-02): the Gdański Klub Morsów, the Gdańsk winter swimmers, taking a plunge off a Baltic beach, seen 2x close.

From `assets/source/binoculars/` (its README has the jobs) into `assets/ship/binoculars/`:
- `view.png`, 600 x 320 (the screen's 480 x 270 and 60 / 25 px to look round): the sky in the game's own colours, the
  shore (three redraws of a flat rough, `shore/gen-a2.png`, `gen-b.png`, `gen-c2.png`, brought to the middle one's
  colours row by row over their overlaps and joined on least-difference seams feathered 8 px; kept from the pines' tops
  to one waterline, the left piece's paler wet edge and its towels at the water laid over by the middle one's sand), the
  sea under it in the game's far sea colours and a broken line of surf along the waterline;
- `clouds.png` (the game's generated soft clouds, `assets/source/sky/tries/`) and `ripples.png` (the sea's dashes by
  rule): layers the game drifts slowly, each a whole period wide;
- `swimmers.png`, the five swimmers' loops (PixMiniMax on a flat sea-blue set, `swimmers/clips/`), cut out of the set by
  colour, specks away from a figure dropped (not the splash's drops), a row of 48 px cells each;
- `binoculars.json`: the sizes, the waterline, each swimmer's frames, pace, pause between rounds, place and clock offset.
"""
import json
import math
import random
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

from build_sky import by_hand

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "assets" / "source" / "binoculars"
SKY = ROOT / "assets" / "source" / "sky" / "tries"
OUT = ROOT / "assets" / "ship" / "binoculars"

W, H = 600, 320
TOP, STRIP_H, WATER = 100, 80, 66          # the shore's strip from y 100, its last sand row WATER - 1 (y 165)
SKY_TOP, HAZE = (95, 184, 240), (205, 238, 255)
SEA_FAR, SEA_NEAR = (150, 205, 238), (88, 164, 226)
# (A number: the user's own cloud, off their sheet, `by_hand` in tools/build_sky.py: 2026-12-15.)
CLOUDS = [("mid-soft/2.png", 70, 30), (12, 330, 56), (37, 470, 14)]
PIECES = [("gen-a2.png", 0), ("gen-b.png", 172), ("gen-c2.png", 344)]
SEAMS = {1: (30, 80), 2: (8, 38)}           # where in each overlap the seam may run (past the middle piece's flat towels)
SET = np.array([150, 205, 238])             # the swimmers' set
# name: (folder, its frames in play order, frames a second, s between rounds, the splash's drops kept, x, waterline,
# s into its round at 0)
SWIMMERS = {
    "bearded": ("wave-bearded2", list(range(8)), 5, 0.0, False, 212, 184, 0.0),
    "woman": ("wave-woman", list(range(8)), 5, 0.0, False, 268, 190, 0.7),
    "man": ("dunk-man", list(range(16)), 8, 2.5, False, 318, 180, 1.1),
    # (her head-shake, frames 13 to 15, left out: her cap lost its shape there; up again by her own frames 3, 2, 1)
    "blonde": ("dunk-blonde", list(range(13)) + [3, 2, 1], 8, 3.2, False, 362, 194, 0.3),
    "grey": ("splash-grey2", list(range(8)), 8, 1.4, True, 410, 186, 2.0),
}


def lerp(a, b, t):
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


def seam(L, R, lo, hi):
    cost = np.abs(L - R).sum(2)
    cost[:, :lo] = 1e9
    cost[:, hi:] = 1e9
    acc, back = cost.copy(), np.zeros(cost.shape, int)
    for y in range(1, cost.shape[0]):
        for x in range(cost.shape[1]):
            a, b = max(0, x - 1), min(cost.shape[1], x + 2)
            k = a + int(np.argmin(acc[y - 1, a:b]))
            acc[y, x] += acc[y - 1, k]
            back[y, x] = k
    p = [int(np.argmin(acc[-1]))]
    for y in range(cost.shape[0] - 1, 0, -1):
        p.append(back[y, p[-1]])
    return p[::-1]


def shore():
    ims = [np.asarray(Image.open(SRC / "shore" / f).convert("RGB")).astype(float) for f, _ in PIECES]
    xs = [x for _, x in PIECES]
    for i, (lo, hi) in ((0, (172, 256)), (2, (344, 428))):
        a, b = ims[i][:, lo - xs[i]:hi - xs[i]], ims[1][:, lo - 172:hi - 172]
        ims[i] = np.clip(ims[i] + (b - a).mean(1, keepdims=True), 0, 255)
    canvas = np.zeros((STRIP_H, W, 3))
    canvas[:, :256] = ims[0]
    for i, (lo, hi) in SEAMS.items():
        ov0, ov1 = xs[i], xs[i - 1] + 256
        L0 = canvas[:, ov0:ov1].copy()
        p = seam(L0, ims[i][:, :ov1 - ov0], lo, hi)
        for y in range(STRIP_H):
            canvas[y, ov0 + p[y]:xs[i] + 256] = ims[i][y, p[y]:]
            for k in range(-8, 9):
                c = p[y] + k
                if 0 <= c < ov1 - ov0:
                    t = (k + 8.5) / 17
                    canvas[y, ov0 + c] = L0[y, c] * (1 - t) + ims[i][y, c] * t
    rgb = canvas.astype(np.uint8)
    r, g, b = (canvas[..., k] for k in range(3))
    alpha = np.ones((STRIP_H, W), bool)
    water = (b > r + 25) & (b > g - 5)
    for x in range(W):
        y0 = STRIP_H
        while y0 > 40 and (water[y0 - 1, x] or (r[y0 - 1, x] > 225 and g[y0 - 1, x] > 235 and b[y0 - 1, x] > 240)):
            y0 -= 1
        for j in range(max(0, WATER - y0)):          # (the sand carried down to the waterline, its own rows mirrored)
            rgb[y0 + j, x] = rgb[y0 - 1 - j, x]
        alpha[WATER:, x] = False
    for x in range(0, 236):                           # (the left piece's paler wet edge and its towels at the water)
        for y in range(WATER - 9, WATER):
            rgb[y, x] = rgb[y, 262 + (x % 110)]
    sky = ((b > r + 20) & (r + g + b > 470)) | ((r > 215) & (g > 225) & (b > 235))
    lab, _ = ndimage.label(sky)
    top = set(lab[0][lab[0] > 0]) | set(lab[:, 0][lab[:, 0] > 0][:30]) | set(lab[:, -1][lab[:, -1] > 0][:30])
    alpha &= ~np.isin(lab, list(top))
    return Image.fromarray(np.dstack([rgb, alpha.astype(np.uint8) * 255]), "RGBA")


def view():
    pic = Image.new("RGBA", (W, H))
    d = pic.load()
    y0 = TOP + WATER
    for y in range(H):
        c = lerp(SKY_TOP, HAZE, min(1, y / 150)) if y < y0 else lerp(SEA_FAR, SEA_NEAR, min(1, (y - y0) / 120))
        for x in range(W):
            d[x, y] = c + (255,)
    pic.alpha_composite(shore(), (0, TOP))
    for x in range(W):                                # the surf: a broken white line, a fainter one under it
        if (x * 7 + 3) % 11 < 8:
            d[x, y0] = (250, 252, 255, 255)
        if (x * 5 + 1) % 13 < 5:
            d[x, y0 + 1] = (215, 238, 252, 255)
    return pic


def ripples():
    y0 = TOP + WATER
    pic = Image.new("RGBA", (W, H - y0))
    d = pic.load()
    rnd = random.Random(7)
    for _ in range(1600):
        y = rnd.randint(2, H - y0 - 1)
        t = y / (H - y0)
        x, ln = rnd.randint(0, W - 1), 1 + int(rnd.random() * (1 + 7 * t))
        for k in range(ln):
            d[(x + k) % W, y] = (225, 245, 255, 255) if rnd.random() < 0.8 else (255, 255, 255, 255)
    return pic


def clouds():
    pic = Image.new("RGBA", (W, 120))
    for name, x, y in CLOUDS:
        pic.alpha_composite(Image.fromarray(by_hand(name).astype(np.uint8)) if isinstance(name, int) else Image.open(SKY / name).convert("RGBA"), (x, y))
    return pic


def cut(path, keep_drops):
    a = np.asarray(Image.open(path).convert("RGBA")).copy()
    a[np.abs(a[..., :3].astype(int) - SET).sum(2) <= 12, 3] = 0
    if not keep_drops:
        m = a[..., 3] > 0
        lab, n = ndimage.label(m, structure=np.ones((3, 3)))
        if n > 1:
            sizes = ndimage.sum(m, lab, range(1, n + 1))
            big = 1 + int(np.argmax(sizes))
            near = ndimage.binary_dilation(lab == big, iterations=2)
            for k in range(1, n + 1):
                if k != big and sizes[k - 1] < 6 and not (near & (lab == k)).any():
                    a[lab == k, 3] = 0
    return Image.fromarray(a)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    view().save(OUT / "view.png")
    ripples().save(OUT / "ripples.png")
    clouds().save(OUT / "clouds.png")
    rows = {n: [cut(SRC / "swimmers" / "clips" / f / f"{i}.png", drops) for i in order]
            for n, (f, order, _, _, drops, *_) in SWIMMERS.items()}
    cols = max(len(r) for r in rows.values())
    sheet = Image.new("RGBA", (cols * 48, len(rows) * 48))
    meta = {"w": W, "h": H, "view": [480, 270], "look": [60, 25], "water": TOP + WATER, "ripplesY": TOP + WATER,
            "cloudsY": 0, "cell": 48, "swimmers": {}}
    for r, (n, frames) in enumerate(rows.items()):
        for i, f in enumerate(frames):
            sheet.alpha_composite(f, (i * 48, r * 48))
        _, _, fps, hold, _, x, water, off = SWIMMERS[n]
        foot = frames[0].getbbox()[3]
        # (frame 0's ripple ring's lowest row 4 px under the swimmer's waterline: the cell's top left)
        meta["swimmers"][n] = {"frames": [r * cols + i for i in range(len(frames))], "fps": fps, "hold": hold,
                               "x": x - 24, "y": water - foot + 4, "offset": off}
    sheet.save(OUT / "swimmers.png")
    (OUT / "binoculars.json").write_text(json.dumps(meta, indent=1), encoding="utf8")
    print("wrote", OUT, "swimmers", {n: len(f) for n, f in rows.items()}, "sheet", sheet.size)


if __name__ == "__main__":
    main()
