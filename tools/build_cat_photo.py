"""The Photo Gallery's cat photo (deck 6, 157.4 m, `sec_cat_photo`; the secrets' refinement 21, the user, 2026-12-06).

The photo: Bumbot sitting on a ship's deck, the sea behind (try 2, `assets/source/things/tries/cat-photo/`), in the
gallery's own frame and mat (its sunset photo's, pixel for pixel), washed as the gallery's photos are, at its place's
level (tools/wash_levels.py: 20% there).
Its round, the user's: he yawns and lazily walks away to the right, out of the picture. He is his own game art, shrunk
(the user's idea, "generate a larger animated picture, but then shrink it ourselves, frame by frame"; their choice of two
ways, "Majority"): his sitting pose (`sat`), a yawn made from it at his game size (PixMiniMax, `shrink/raw-yawn-s11/`),
his `stand-up` and his `walk`, every frame cut from one fixed box on their shared canvas (floor row 56) and shrunk by
each pixel's commonest colour, on the photo's empty deck (`empty.png`, its row bands), cut at the photo's inner edge.

Writes `assets/ship/cat-photo.png` (a strip of whole framed photos, 26 x 25 each) and `cat-photo.json`: `w`, `h`, the
frames' count, `sit` (his photo at rest), `empty` (the photo without him), and `round`: [frame, ms] from his yawn's
first frame to the empty photo, played by src/world/catphoto.js."""
import json
import os
from collections import Counter
from pathlib import Path

import numpy as np
from PIL import Image

import wash_levels

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "assets/source/things/tries/cat-photo"
CLIPS = ROOT / "assets/source/bumbot/remake/clips"
OUT = ROOT / "assets/ship"

WALL = np.array((0xE9, 0xDF, 0xCC), float)    # what tools/build_ship_art.py's twins fade toward
MUTE = wash_levels.level(6, 157.4) / 100       # the place's wash, as its neighbours' (`-w20`)
INSIDE = (3, 3, 20, 19)            # the photo's inside in its frame: x, y, w, h
BOX = (8, 21, 56, 57)              # every clip's frames on their shared 64 px canvas, floor row 56
K = 2.4                            # 48 x 36 to 20 x 15: his still's 36 px long to the photo's cat
AT = (-1, 16)                      # his box's left in the photo; the photo's deck row his lowest pixel stands on
YAWN_MS, UP_MS, WALK_FPS, WALK_SPEED = 100, 100, 10, 9      # ms a frame; his stroll, frames and px a second
HOLD_MS = 400                      # sitting again between the yawn and getting up


def majority(im, k):
    """Each output pixel the commonest colour of the pixels it covers (empty where most are empty)."""
    a = np.array(im)
    h, w = a.shape[:2]
    H, W = round(h / k), round(w / k)
    out = np.zeros((H, W, 4), np.uint8)
    for y in range(H):
        for x in range(W):
            blk = a[int(y * k):max(int(y * k) + 1, int((y + 1) * k)), int(x * k):max(int(x * k) + 1, int((x + 1) * k))].reshape(-1, 4)
            opaque = blk[blk[:, 3] > 0]
            if len(opaque) * 2 < len(blk):
                continue
            out[y, x] = Counter(map(tuple, opaque)).most_common(1)[0][0]
    return Image.fromarray(out)


def clip(d, n=None):
    n = n or len(os.listdir(d))
    return [majority(Image.open(Path(d) / f"{i}.png").convert("RGBA").crop(BOX), K) for i in range(n)]


def wash(im):
    p = np.array(im).astype(float)
    p[:, :, :3] += (WALL - p[:, :, :3]) * MUTE
    return Image.fromarray(p.round().astype("uint8"))


def main():
    frame = Image.open(SRC / "photo.png").convert("RGBA")
    empty = Image.open(SRC / "empty.png").convert("RGBA")
    sat = clip(CLIPS / "sat", 1)[0]
    yawn, up, walk = clip(SRC / "shrink/raw-yawn-s11"), clip(CLIPS / "stand-up"), clip(CLIPS / "walk")
    oy = AT[1] - int(max(np.nonzero(np.array(sat)[:, :, 3])[0]))

    def photo(cat=None, x=AT[0]):
        inside = empty.copy()
        if cat is not None:
            layer = Image.new("RGBA", (INSIDE[2] + 64, INSIDE[3]))
            layer.alpha_composite(cat, (x + 32, oy))
            inside.alpha_composite(layer.crop((32, 0, 32 + INSIDE[2], INSIDE[3])))
        im = frame.copy()
        im.paste(inside, INSIDE[:2])
        return wash(im)

    pics, rnd = [photo(sat), photo()], []          # 0: sitting, 1: empty
    def add(im, ms):
        pics.append(im)
        rnd.append([len(pics) - 1, ms])
    for f in yawn[1:-1]:
        add(photo(f), YAWN_MS)
    rnd.append([0, HOLD_MS])
    for f in up:
        add(photo(f), UP_MS)
    x = float(AT[0])
    for i in range(400):
        x += WALK_SPEED / WALK_FPS
        if round(x) >= INSIDE[2]:
            break
        add(photo(walk[i % len(walk)], round(x)), 1000 // WALK_FPS)
    rnd.append([1, 0])
    w, h = frame.size
    strip = Image.new("RGBA", (w * len(pics), h))
    for i, p in enumerate(pics):
        strip.paste(p, (i * w, 0))
    strip.save(OUT / "cat-photo.png")
    json.dump(dict(w=w, h=h, frames=len(pics), sit=0, empty=1, round=rnd), open(OUT / "cat-photo.json", "w"))
    print(f"cat-photo: {len(pics)} frames, round {sum(ms for _, ms in rnd)} ms")


if __name__ == "__main__":
    main()
