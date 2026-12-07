"""Her ride on the kids' pool's slide (deck 12; the secrets' refinement 11, the user, 2026-12-05): her climb up its
ladder (try c1) and her slide down its chute leaning with it (try d1), two PixMiniMax clips made on a green copy of the
game's own picture of the place (`assets/source/her/slide-ride/`, its README has the jobs), cut out by colour
(`cut.py` there), each off colour set to the nearest of her sheet's, her legs behind the slide as she climbs, packed into `assets/ship/slide/ride.png` (cells of
128, eight to a row) with `ride.json`: where the cell stands from the slide's left (`dx`) and the floor (`dy`), where she
stands at the ladder's foot (`stand`, from the slide's left), and per frame her middle (`mid`, the blouse's) and her
lowest row (`low`), and her seat in the last (`seat`), for the game (`slide()` in src/world/bow.js)."""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "assets" / "source" / "her" / "slide-ride"
OUT = ROOT / "assets" / "ship" / "slide"
sys.path.insert(0, str(SRC))
from cut import cut  # noqa: E402

CELL, COLS = 128, 8
# The cell's 128 x 128 is the box the clips were made in: world x 3436 to 3564 with the slide's left at 3472 (its
# column 36), the floor on its row 112 (make_start.py).
DX, DY, STAND = -36, -112, 72
# Her legs behind the slide while she climbs (the user, 2026-12-05, circling the knees on its rails and over its chute's
# edge): in the climb's frames before this one her leg pixels are left out wherever the slide is under them, so the
# game's own slide shows there; her hands and upper body stay in front. From it she steps into the chute, legs in front
# as all the way down. The slide's pixels: where the game's shot of the place differs with the slide hidden.
LEGS_BEHIND = 14
SKIN = [(253, 203, 176), (246, 129, 129), (252, 167, 144)]
BLOUSE = [(255, 255, 255), (155, 171, 178), (127, 112, 138)]
CLIPS = [("climb", [SRC / "raw" / "c1" / f"{i:02d}.png" for i in range(17)]),
         # (d1's first frame is the climb's last, 16 px apart: left out.)
         ("down", [SRC / "raw" / "d1" / f"{i:02d}.png" for i in range(1, 9)])]


def her_colours():
    a = np.asarray(Image.open(ROOT / "assets" / "sprites" / "her.png").convert("RGBA"))
    return np.array(sorted(set(map(tuple, a[a[..., 3] > 0][:, :3].tolist()))))


def hem(a):
    """Her skirt's hem: the lowest row of its block (the longest run of rows with 5 or more of its navy px). Under it
    are her legs, which go behind the slide while she climbs (the user, 2026-12-05)."""
    on = a[..., 3] > 0
    c = (on & (a[..., 2].astype(int) > a[..., 0].astype(int) + 15) & (a[..., :3].max(2) < 110)).sum(1)
    best, run = (0, 0), 0
    for y in range(len(c)):
        run = run + 1 if c[y] >= 5 else 0
        if run and run >= best[0]:
            best = (run, y)
    return best[1]


def colours(a, cols):
    return np.any([(a[..., :3] == c).all(2) for c in cols], 0) & (a[..., 3] > 0)


def legs(a):
    """Her legs: whatever is under her skirt's hem, and every piece of skin not by her blouse (a knee raised over the
    hem), with its outline. The blouse is counted only over the hem (her shoes' shine has its grey)."""
    h = hem(a)
    skin, blouse = colours(a, SKIN), colours(a, BLOUSE)
    blouse[h + 1:] = False
    lab, n = ndimage.label(skin, np.ones((3, 3)))
    near = ndimage.binary_dilation(blouse, iterations=2)
    leg = np.zeros_like(skin)
    for k in range(1, n + 1):
        if not ((lab == k) & near).any():
            leg |= lab == k
    leg = ndimage.binary_dilation(leg, np.ones((3, 3))) & (a[..., 3] > 0)
    leg[h + 1:] |= a[h + 1:, :, 3] > 0
    return leg


def slide_px():
    box = (152, 52, 280, 180)
    w = np.asarray(Image.open(SRC / "spot-without.png").convert("RGB").crop(box)).astype(int)
    b = np.asarray(Image.open(SRC / "spot-bare.png").convert("RGB").crop(box)).astype(int)
    return np.abs(w - b).sum(2) > 0


def main():
    hc = her_colours()
    slide = slide_px()
    frames, meta = [], {"cell": CELL, "cols": COLS, "dx": DX, "dy": DY, "stand": STAND, "clips": {}, "mid": [], "low": []}
    for name, paths in CLIPS:
        meta["clips"][name] = [len(frames), len(frames) + len(paths) - 1]
        for p in paths:
            a = np.asarray(cut(p)).copy()
            on = a[..., 3] > 0
            px = a[on][:, :3].astype(int)
            near = hc[np.abs(px[:, None, :] - hc[None, :, :]).sum(2).argmin(1)]
            a[on, :3] = near
            white = on & (a[..., :3].min(2) > 200)
            ys, xs = np.nonzero(white)
            meta["mid"].append(round(float(xs.mean()), 1))
            meta["low"].append(int(np.nonzero(on)[0].max()))
            if name == "climb" and len(frames) < LEGS_BEHIND:
                a[legs(a) & slide, 3] = 0
            frames.append(Image.fromarray(a))
    # (Her seat in the last frame: the lowest row under her middle, where the water takes her.)
    last = np.asarray(frames[-1])[..., 3] > 0
    m = int(meta["mid"][-1])
    meta["seat"] = max(int(np.nonzero(last[:, x])[0].max()) for x in range(m - 2, m + 6) if last[:, x].any())
    rows = (len(frames) + COLS - 1) // COLS
    sheet = Image.new("RGBA", (CELL * COLS, CELL * rows))
    for i, f in enumerate(frames):
        sheet.paste(f, (i % COLS * CELL, i // COLS * CELL))
    OUT.mkdir(parents=True, exist_ok=True)
    sheet.save(OUT / "ride.png")
    (OUT / "ride.json").write_text(json.dumps(meta), encoding="utf8")
    print(f"wrote {OUT / 'ride.png'} ({len(frames)} frames)")


if __name__ == "__main__":
    main()
    import epaulettes                      # (her navy epaulettes: tools/epaulettes.py)
    epaulettes.scenes("assets/ship/slide/ride.png")
