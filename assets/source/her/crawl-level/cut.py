"""Her crawl's frames out of the green set: take c's frames 8, 1 to 7 (the loop begins on all fours, at rest).

    python assets/source/her/crawl-level/cut.py     then tools/build_sprites.py
"""
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage

HERE = Path(__file__).resolve().parent
FLOOR = 76                              # the set's floor begins at this row: her lowest row is 75
ORDER = [8, 1, 2, 3, 4, 5, 6, 7]

# The generator's colours set to her old crawl's, as her sheet had them (the palette's nearest gave pink specks in her hair
# and a greenish blouse).
TO = {
    "2e222f": "0c090d 120e13 0e0d0f 030607 191118 121613 171520 0a1717 2a1b27 3a262e 18182e",
    "45293f": "49323a 563e44",
    "625565": "705158 7f6162",
    "323353": "31385b 232848 1e2240 383750",
    "484a77": "4a5175",
    "fdcbb0": "f7cab7 f8d0bf",
    "fca790": "ecb5a5 e3a898 d99a8e",
    "f68181": "c98a82 bb7f7a be766f 935e62 ac7676 a45d5d",
    "7f708a": "7780a4 696d90",
    "9babb2": "8d99bb 99aacb b0bfdc b8c8e2",
    "ffffff": "d1dded ecf1f7",
}
rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)])
FROM = np.array([rgb(h) for v in TO.values() for h in v.split()])
OUT = np.array([rgb(k) for k, v in TO.items() for _ in v.split()])


def strays(out):
    """A pink pixel or two by themselves, no skin beside them (the user, 2026-12-07: "there's a pink pixel in her hair"): in her hair
    its shine, by her blouse its shade."""
    is_ = lambda *hs: np.any([(out[..., :3] == rgb(h)).all(-1) for h in hs], axis=0) & (out[..., 3] > 0)
    lab, k = ndimage.label(is_("f68181", "fca790", "fdcbb0"), np.ones((3, 3)))
    pink, blouse = is_("f68181"), is_("7f708a", "9babb2", "ffffff")
    for i in range(1, k + 1):
        ys, xs = np.where(lab == i)
        if len(ys) > 2 or ys.max() > 60 or not pink[ys, xs].all():
            continue
        y0, y1, x0, x1 = ys.min() - 1, ys.max() + 2, xs.min() - 1, xs.max() + 2
        out[ys, xs, :3] = rgb("7f708a" if blouse[y0:y1, x0:x1].any() else "625565")


# Her knees and shins came a row or two over the floor her hands and toes are on: brought down to it, these columns of each
# frame (from, to), where they are within 2 px of it (a leg that is lifted stays up).
SHINS = [(26, 49), (20, 54), (18, 54), (36, 51), (34, 48), (23, 55), (20, 56), (30, 52)]

for n, i in enumerate(ORDER):
    a = np.array(Image.open(HERE / "c" / f"{i}.png").convert("RGB")).astype(int)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    her = g - np.maximum(r, b) <= 14
    her[FLOOR:] = False
    lab, k = ndimage.label(her, np.ones((3, 3)))
    her = lab == np.argmax(ndimage.sum(her, lab, range(1, k + 1))) + 1
    near = ((a[:, :, None, :] - FROM) ** 2).sum(-1).argmin(-1)
    out = np.zeros((96, 96, 4), np.uint8)
    out[her, :3] = OUT[near][her]
    out[her, 3] = 255
    # (The shine in her fringe came pinkish, as her cheek's shade: in among her hair it is her hair's.)
    dark = (out[..., 3] > 0) & (out[..., :3].sum(-1) < 330)
    for y, x in zip(*np.where((out[..., :3] == rgb("f68181")).all(-1) & (out[..., 3] > 0))):
        if y < 60 and x > 64 and dark[y - 1:y + 2, x - 1:x + 2].sum() >= 4:
            out[y, x, :3] = rgb("625565")
    for x in range(*SHINS[n]):
        rows = np.where(out[:, x, 3])[0]
        if not len(rows):
            continue
        low = rows.max()
        gap = FLOOR - 1 - low
        if 1 <= gap <= 2:
            t = low - 2                 # (the outline and the row over it go down; the row above them fills in)
            out[t + gap:low + gap + 1, x] = out[t:low + 1, x].copy()
            out[t:t + gap, x] = out[t, x] if out[t, x, 3] else out[low, x]
    strays(out)
    Image.fromarray(out).save(HERE / f"{n}.png")
