"""Deck 11's hot tub (the secrets' refinement 15, the user, 2026-12-05: "Her animation; the hot tub's animation"): her soak
and the tub's bubbling water.

Her: three PixMiniMax clips made on a green copy of the game's own picture of the spot (`assets/source/her/hot-tub/`, its
README has the jobs), cut out by colour (`cut.py` there), each off colour set to the nearest of her sheet's: `in` (try
i1: from her stand at the foot of the tub's steps up them, onto the rim and into the water), `soak` (try s2, a loop of
its first eight frames: her head back against the rim, a smile), `out` (try o2's first seven frames, up out of the
water onto the rim, then try d3 from that frame: her legs over to the steps, she stands on the top one, turns through
facing us and walks down them facing forward, to her stand facing forward; the user, 2026-12-05: "Instead of walking
backwards when going out, can we try rotating her and walking down"); in one sheet of 128 px cells (`assets/ship/hot-tub/her.png`, eight to a row) with `her.json`: where the cell
stands from the tub's middle (`dx`) and the floor (`dy`), where she stands at the steps' foot (`stand`, from the tub's
middle), and each clip's frames.

The water: one PixMiniMax loop of the game's own tub (`assets/source/ship/hot-tub-water/`, try w1, its first eight
frames), of which only the water and its bubbles are kept, the bubbles over the back rim's dark edge too (the user:
"the water bubbles/foam has to obscure the back rim"), the walls, the front rim and the steps the game's own pixels;
into `water.png` (the whole tub, 52 x 40, a frame each), an atlas (`water.json`) whose frames are named as the map's washed
pieces are, `<n>-w20` as the tub stands on deck 11 and `<n>` its full colours, so that it pulses where E would act on it as
a washed map piece does (src/highlight.js; the user: "Why the bath isn't pulsing?"). The full colours are worked back
out of the wash pixel for pixel from the map's own pair (`hot-tub-w20`, `hot-tub` in the ship's atlas), and a colour of
the loop's own from the wash's rule (c = (m - 0.2 w) / 0.8, the wash's colour found from that pair)."""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
HER = ROOT / "assets" / "source" / "her" / "hot-tub"
WATER = ROOT / "assets" / "source" / "ship" / "hot-tub-water"
OUT = ROOT / "assets" / "ship" / "hot-tub"
sys.path.insert(0, str(HER))
from cut import cut  # noqa: E402

CELL, COLS = 128, 8
# (The box the clips were made in: world x 6790 to 6918, the tub's middle on its column 72, the floor on its row 112, her
# stand's middle on its column 36: make_start.py.)
DX, DY, STAND = -72, -112, -36
CLIPS = [("in", [("i1", range(17))]), ("soak", [("s2", range(8))]), ("out", [("o2", range(7)), ("d3", range(1, 17))])]
# (The tub in the water loop's 64 px canvas: its left column and top row; 52 x 40. Its rows over the front rim: 15.)
TX, TY, TW, TH, RIM = 6, 20, 52, 40, 15


def lum(a):
    return (a[..., :3].astype(int) * [299, 587, 114]).sum(2) // 1000


def main():
    sheet = np.asarray(Image.open(ROOT / "assets" / "sprites" / "her.png").convert("RGBA"))
    hc = np.array(sorted(set(map(tuple, sheet[sheet[..., 3] > 0][:, :3].tolist()))))
    frames, meta = [], {"cell": CELL, "cols": COLS, "dx": DX, "dy": DY, "stand": STAND, "clips": {}, "outFacing": "left"}
    for name, parts in CLIPS:
        meta["clips"][name] = [len(frames), len(frames) + sum(len(idx) for _, idx in parts) - 1]
        for folder, i in ((folder, i) for folder, idx in parts for i in idx):
            f = np.asarray(cut(HER / "raw" / folder / f"{i:02d}.png")).copy()
            on = f[..., 3] > 0
            px = f[on][:, :3].astype(int)
            f[on, :3] = hc[np.abs(px[:, None, :] - hc[None, :, :]).sum(2).argmin(1)]
            frames.append(Image.fromarray(f))
    rows = (len(frames) + COLS - 1) // COLS
    out = Image.new("RGBA", (CELL * COLS, CELL * rows))
    for i, f in enumerate(frames):
        out.paste(f, (i % COLS * CELL, i // COLS * CELL))
    OUT.mkdir(parents=True, exist_ok=True)
    out.save(OUT / "her.png")
    (OUT / "her.json").write_text(json.dumps(meta), encoding="utf8")
    print(f"her: {len(frames)} frames")

    first = np.asarray(Image.open(WATER / "first.png").convert("RGBA")).astype(int)
    band = np.zeros(first.shape[:2], bool)
    band[TY:TY + RIM, TX:TX + TW] = True
    fl = lum(first)
    # The tub's full colours from its wash: the map's two pictures of it, pixel by pixel; the wash's own colour from them.
    ship = Image.open(ROOT / "assets" / "ship" / "ship.png").convert("RGBA")
    frames_at = json.loads((ROOT / "assets" / "ship" / "ship.json").read_text(encoding="utf8"))["frames"]
    box = lambda n: (lambda f: (f["x"], f["y"], f["x"] + f["w"], f["y"] + f["h"]))(frames_at[n]["frame"])
    washed = np.asarray(ship.crop(box("hot-tub-w20"))).astype(int)
    full = np.asarray(ship.crop(box("hot-tub"))).astype(int)
    on = washed[..., 3] > 0
    pairs = {}
    for m, c in zip(map(tuple, washed[on][:, :3]), map(tuple, full[on][:, :3])):
        pairs.setdefault(m, c)
    wash = ((washed[on][:, :3] - 0.8 * full[on][:, :3]) / 0.2).mean(0)
    unwash = lambda m: pairs.get(tuple(m)) or tuple(int(min(255, max(0, round((v - 0.2 * w) / 0.8)))) for v, w in zip(m, wash))
    water = Image.new("RGBA", (TW * 16, TH))
    atlas = {"frames": {}, "meta": {"image": "water.png", "size": {"w": TW * 16, "h": TH}, "scale": "1"}}
    for i in range(8):
        a = np.asarray(Image.open(WATER / "raw" / "w1" / f"{i:02d}.png").convert("RGBA")).astype(int)
        # (Over the tub's top, down to its front rim: the loop's water and its bubbles, the bubbles over the back rim's dark
        # edge as well; the rest the tub's own.)
        take = band & ((first[..., 3] == 0) | (fl > 150) | ((a[..., 3] > 0) & (lum(a) > 150)))
        f = first.copy()
        f[take] = a[take]
        f = f[TY:TY + TH, TX:TX + TW]
        g = f.copy()
        for y, x in zip(*np.nonzero(g[..., 3] > 0)):
            g[y, x, :3] = unwash(f[y, x, :3])
        for n, (name, pic) in enumerate(((f"{i}-w20", f), (f"{i}", g))):
            at = (i * 2 + n) * TW
            water.paste(Image.fromarray(pic.astype(np.uint8)), (at, 0))
            atlas["frames"][name] = {"frame": {"x": at, "y": 0, "w": TW, "h": TH}, "rotated": False, "trimmed": False,
                                     "spriteSourceSize": {"x": 0, "y": 0, "w": TW, "h": TH}, "sourceSize": {"w": TW, "h": TH}}
    water.save(OUT / "water.png")
    (OUT / "water.json").write_text(json.dumps(atlas), encoding="utf8")
    print(f"water: 8 frames, washed and full; the wash's colour {[round(v) for v in wash]}")


if __name__ == "__main__":
    main()
    import epaulettes                      # (her navy epaulettes: tools/epaulettes.py)
    epaulettes.scenes("assets/ship/hot-tub/her.png")
