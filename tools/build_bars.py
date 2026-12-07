"""The bars of the loads that melt, cool or sway (the user, 2026-12-07: under her, bigger, "decorate them contextually, to
represent what they mean"; their A of three): the generated holders in `assets/source/hud/bars/` (its README has the jobs)
into `assets/ship/bars/<kind>.png`, each cut to what is drawn, its dark channel cleared, so that the game draws the channel
and what fills it behind the holder; and `bars.json`: each one's channel, [x, y, width, height] in its picture, and its
colour. Drawn by src/loadbar.js."""
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent.parent
SRC, OUT = ROOT / "assets/source/hud/bars", ROOT / "assets/ship/bars"
KINDS = ("icecream", "coffee", "tea", "cake")


def channel(a):
    """The dark channel's pixels: from its longest row's middle, every dark one joined to it."""
    h, w = a.shape[:2]
    top = a[..., :3].max(2)
    dark = (a[..., 3] > 200) & (top < 66) & (top >= 20)
    best = (0, 0, 0)
    for y in range(h):
        x = 0
        while x < w:
            x0 = x
            while x < w and dark[y, x]: x += 1
            best = max(best, (x - x0, y, x0))
            x += 1
    n, y, x = best
    seen, todo = np.zeros((h, w), bool), [(y, x + n // 2)]
    seen[todo[0]] = True
    while todo:
        y, x = todo.pop()
        for q in ((y, x + 1), (y + 1, x), (y, x - 1), (y - 1, x)):
            if 0 <= q[0] < h and 0 <= q[1] < w and dark[q] and not seen[q]:
                seen[q] = True
                todo.append(q)
    return seen


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    boxes = {}
    for kind in KINDS:
        im = Image.open(SRC / f"{kind}.png").convert("RGBA")
        # (Mirrored, the user: what fills it runs out toward the left, so that is where it is frozen, melted or falling apart.)
        im = ImageOps.mirror(im.crop(im.getbbox()))
        a = np.array(im)
        ch = channel(a.astype(int))
        ys, xs = np.nonzero(ch)
        colour = [int(v) for v in np.median(a[ch][:, :3], axis=0)]
        # (Its outer rows and columns where only a nook of it reaches are left as they are drawn.)
        rows = [y for y in range(a.shape[0]) if ch[y].sum() > 0.5 * ch.sum(1).max()]
        cols = [x for x in range(a.shape[1]) if ch[:, x].sum() > 0.25 * ch.sum(0).max()]
        x0, x1, y0, y1 = cols[0], cols[-1], rows[0], rows[-1]
        inside = np.zeros_like(ch)
        inside[y0:y1 + 1, x0:x1 + 1] = True
        a[ch & inside] = 0
        Image.fromarray(a).save(OUT / f"{kind}.png")
        boxes[kind] = dict(box=[x0, y0, x1 - x0 + 1, y1 - y0 + 1], colour=int(f"{colour[0]:02x}{colour[1]:02x}{colour[2]:02x}", 16))
        print(kind, im.size, boxes[kind])
    json.dump(boxes, open(OUT / "bars.json", "w"))


if __name__ == "__main__":
    main()
