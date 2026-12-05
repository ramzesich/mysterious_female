"""His moustache out of the smiling frames (the user, 2026-12-05: "Remove the mustache from all the smiling frames"):
in each, the brown px (the moustache's two tones) in the two rows over his teeth and the row of their top, across the
teeth's span and a px past it, become his skin; but his nose stays (the user: "He still has to have his
nose on those frames"): in the row over his teeth, what is on his face's front side of the teeth is the nose's
underside, kept. The smiling frames: the eating clip's last two and the whole walk.
clip/machine (the user's edit read back) and clip/walk-bowl to clip/final/machine, clip/final/walk."""
from pathlib import Path
import numpy as np
from PIL import Image

HERE = Path(__file__).parent
SKIN = (0xE6, 0xAA, 0x82)
BROWN = {(0x93, 0x60, 0x47), (0x62, 0x3E, 0x30)}
TEETH = (0xF3, 0xF1, 0xEC)
SMILING = {"machine": {24, 25}, "walk": set(range(8))}


def shave(a, front):
    a = a.copy()
    rgb = [tuple(p) for p in a[..., :3].reshape(-1, 3)]
    top = np.nonzero(a[..., 3].any(axis=1))[0].min()
    teeth = np.all(a[..., :3] == TEETH, axis=2) & (a[..., 3] > 0)
    teeth[top + 16:] = False                              # the head only (not the spoon: within the head's columns)
    cols = np.nonzero(a[top:top + 8, :, 3].any(axis=0))[0]
    teeth[:, : cols.min()] = False
    teeth[:, cols.max() + 1:] = False
    ys, xs = np.nonzero(teeth)
    if not len(ys):
        return a, 0
    n = 0
    for y in range(ys.min() - 2, ys.min() + 1):
        for x in range(xs.min() - 2, xs.max() + 2):
            if y == ys.min() - 1 and (x < xs.min() if front < 0 else x > xs.max()):
                continue
            if a[y, x, 3] and tuple(a[y, x, :3]) in BROWN:
                a[y, x, :3] = SKIN
                n += 1
    return a, n


if __name__ == "__main__":
    for name, src in (("machine", HERE / "clip" / "machine"), ("walk", HERE / "clip" / "walk-bowl")):
        out = HERE / "clip" / "final" / name
        out.mkdir(parents=True, exist_ok=True)
        for f in sorted(src.glob("*.png")):
            a = np.asarray(Image.open(f).convert("RGBA"))
            if int(f.stem) in SMILING[name]:
                a, n = shave(a, -1 if name == "machine" else 1)
                print(name, f.stem, "px", n)
            Image.fromarray(a).save(out / f.name)
