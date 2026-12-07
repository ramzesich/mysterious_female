"""Her two clips of the shaft, cut out of the green and set to her crawl's colours (README.md).

    python assets/source/her/shaft-wind/cut.py
"""
from pathlib import Path
import re
import numpy as np
from PIL import Image
from scipy import ndimage

HERE = Path(__file__).resolve().parent
FLOOR = 76                              # the set's floor begins at this row: her lowest row is 75
# The colours' table of the crawl's own cut (one source for both).
src = (HERE.parent / "crawl-level" / "cut.py").read_text(encoding="utf-8")
TO = eval(re.search(r"^TO = (\{.*?^\})", src, re.S | re.M).group(1))
rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)])
FROM = np.array([rgb(h) for v in TO.values() for h in v.split()])
OUT = np.array([rgb(k) for k, v in TO.items() for _ in v.split()])
TAKES = {"brace": ("brace-a", list(range(17)), 0), "back": ("back-a", list(range(17)), 40), "tangle": ("tangle-a", list(range(25)), 40)}
# (The spider in her hair keeps its own colours.)
SP = np.array(Image.open(HERE.parents[1] / "shaft" / "spider" / "small.png").convert("RGBA"))
SPIDER = np.unique(SP[SP[..., 3] > 0][:, :3], axis=0).astype(int)


def strays(out, clip):
    """A pink pixel or two by themselves, no skin beside them (the user, 2026-12-07: "there's a pink pixel in her hair"): in her hair
    its shine, by her blouse its shade, on the spider its purple."""
    is_ = lambda *hs: np.any([(out[..., :3] == rgb(h)).all(-1) for h in hs], axis=0) & (out[..., 3] > 0)
    lab, k = ndimage.label(is_("f68181", "fca790", "fdcbb0"), np.ones((3, 3)))
    pink, blouse = is_("f68181"), is_("7f708a", "9babb2", "ffffff")
    purple = (out[..., 3] > 0) & (np.minimum(out[..., 0], out[..., 2]).astype(int) - out[..., 1] > 30)
    for i in range(1, k + 1):
        ys, xs = np.where(lab == i)
        if len(ys) > 2 or ys.max() > 60 or not pink[ys, xs].all():
            continue
        y0, y1, x0, x1 = ys.min() - 1, ys.max() + 2, xs.min() - 1, xs.max() + 2
        if purple[y0:y1, x0:x1].any():
            out[ys, xs, :3] = rgb("98599d")
        elif clip != "tangle":                  # (there, its others are her face's)
            out[ys, xs, :3] = rgb("7f708a" if blouse[y0:y1, x0:x1].any() else "625565")


if __name__ == "__main__":
    for clip, (take, order, ceiling) in TAKES.items():
        (HERE / clip).mkdir(exist_ok=True)
        for n, i in enumerate(order):
            a = np.array(Image.open(HERE / take / f"{i}.png").convert("RGB")).astype(int)
            r, g, b = a[..., 0], a[..., 1], a[..., 2]
            her = g - np.maximum(r, b) <= 14
            her[FLOOR:] = False
            her[:ceiling] = False
            lab, k = ndimage.label(her, np.ones((3, 3)))
            her = lab == np.argmax(ndimage.sum(her, lab, range(1, k + 1))) + 1
            near = ((a[:, :, None, :] - FROM) ** 2).sum(-1).argmin(-1)
            out = np.zeros((96, 96, 4), np.uint8)
            out[her, :3] = OUT[near][her]
            out[her, 3] = 255
            purple = her & (np.minimum(r, b) - g > 30) if clip == "tangle" else np.zeros_like(her)
            out[purple, :3] = SPIDER[((a[:, :, None, :] - SPIDER) ** 2).sum(-1).argmin(-1)][purple]
            # (A pink speck in among her dark hair is her hair's shine; her far knee in the shade came as her shoe's grey.)
            dark = (out[..., 3] > 0) & (out[..., :3].sum(-1) < 330)
            for y, x in zip(*np.where((out[..., :3] == rgb("f68181")).all(-1) & (out[..., 3] > 0))):
                if y < 58 and dark[y - 1:y + 2, x - 1:x + 2].sum() >= 4:
                    out[y, x, :3] = rgb("625565")
            knee = (out[..., :3] == rgb("625565")).all(-1) & (out[..., 3] > 0)
            if clip == "back":
                knee[:66] = False
                knee[:, :34] = False            # (her shoes are further back)
                out[knee, :3] = rgb("f68181")
            if clip == "tangle":
                for x in range(24, 48):         # (her shins down onto the floor's row, as the crawl's)
                    rows = np.where(out[:, x, 3])[0]
                    low = rows.max() if len(rows) else 0
                    gap = FLOOR - 1 - low
                    if low and 1 <= gap <= 2:
                        t = low - 2
                        out[t + gap:low + gap + 1, x] = out[t:low + 1, x].copy()
                        out[t:t + gap, x] = out[t, x]
            strays(out, clip)
            Image.fromarray(out).save(HERE / clip / f"{n}.png")
            ys = np.where(her.any(1))[0]
            print(clip, n, "rows", ys.min(), ys.max(), "floor px", int(her[75].sum()))
