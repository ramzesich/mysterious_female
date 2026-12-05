"""The bowl set apart from the ice cream (the user, 2026-12-05: "little visual distinction between the bowl and the
ice cream"; "make the bowl's tone darker, frame by frame"), and the drips under it taken out ("no need for them").

In every frame the white shape (light, unsaturated px of the largest such piece above his legs) is the heap and the
bowl together; the bowl is what is under the row where the shape narrows by 3 px or more under its widest rows (the
heap's bulge over the rim); a shape with no such narrowing (the empty bowl) is all bowl. Its light px are darkened by
DARK. Light px hanging under the bowl's bottom in a strand 2 px wide or less are the drips: taken out.
clip/eat and raw/w3 (the walk, set on its floor row) into clip/<name>-bowl/."""
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage

HERE = Path(__file__).parent
DARK = 0.5
LEGS = {"fill": 104, "eat": 104, "walk": 67}       # the row his trousers start at, per canvas


def light(a):
    r, g, b = (a[..., i].astype(int) for i in range(3))
    mx = np.maximum(np.maximum(r, g), b)
    mn = np.minimum(np.minimum(r, g), b)
    return (a[..., 3] > 0) & (mx > 140) & (mx - mn < 45)


def mend(a, legs):
    a = a.copy()
    m = light(a)
    m[legs:] = False
    lab, n = ndimage.label(m)
    if not n:
        return a
    blob = lab == 1 + int(np.argmax(ndimage.sum(m, lab, range(1, n + 1))))
    rows = np.nonzero(blob.any(axis=1))[0]
    width = {y: int(blob[y].sum()) for y in rows}
    # The drips: thin strands at the shape's foot.
    y = rows.max()
    while y > rows.min() and width[y] <= 2:
        a[y][blob[y]] = 0
        blob[y] = False
        y -= 1
    # Loose drips under it (not joined to it).
    cols = np.nonzero(blob.any(axis=0))[0]
    under = light(a)
    under[: y + 1] = False
    under[legs:] = False
    under[:, : max(0, cols.min() - 2)] = False
    under[:, cols.max() + 3:] = False
    # (a strand: air at both sides within 2 px; the trousers' light checks have him round them)
    air = a[..., 3] == 0
    lft = np.zeros_like(air); rgt = np.zeros_like(air)
    for d in (1, 2):
        lft[:, d:] |= air[:, :-d]
        rgt[:, :-d] |= air[:, d:]
    a[under & lft & rgt] = 0
    rows = np.nonzero(blob.any(axis=1))[0]
    widest = max(width[y] for y in rows)
    rim = rows.min()
    top = [y for y in rows if width[y] >= widest - 2]
    for y in rows:
        if y > max(top[:1] or [rows.min()]) and y - 1 in width and width[y - 1] - width[y] >= 3:
            rim = y
            break
    if rows.max() - rows.min() <= 8:
        rim = rows.min()
    bowl = blob.copy()
    bowl[:rim] = False
    rgb = a[..., :3].astype(float)
    rgb[bowl] *= DARK
    a[..., :3] = rgb.clip(0, 255).astype(np.uint8)
    return a


def on_floor(a, floor):
    ys = np.nonzero(a[..., 3].any(axis=1))[0]
    return np.roll(a, floor - ys.max(), axis=0)


if __name__ == "__main__":
    for name, src in (("eat", HERE / "clip" / "eat"), ("walk", HERE / "raw" / "w3")):
        out = HERE / "clip" / f"{name}-bowl"
        out.mkdir(parents=True, exist_ok=True)
        for f in sorted(src.glob("*.png")):
            a = np.asarray(Image.open(f).convert("RGBA"))
            if name == "walk":
                a = on_floor(a, 87)
            Image.fromarray(mend(a, LEGS[name])).save(out / f.name)
