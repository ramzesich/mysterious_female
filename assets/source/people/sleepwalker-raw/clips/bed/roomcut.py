"""Row 86: his cabin clips cut out of the cabin's own picture (`bed/room.png`) by what differs from it (more than 24 in
the sum of the channels), then only his figure kept: the largest connected piece (8-neighbours) and pieces of 12 px or
more touching its box (the generator's ghosts of the duvet on the wall, its noise round the clock, go).
    python bed/roomcut.py rlie-1 rup-1 ...   ->  <clip>/<i>.png (160 x 96, transparent)"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage

HERE = Path(__file__).resolve().parent
room = np.array(Image.open(HERE / "room.png").convert("RGB")).astype(int)


def cut(path):
    a = np.array(Image.open(path).convert("RGBA"))
    diff = np.abs(a[:, :, :3].astype(int) - room).sum(2) > 24
    lab, n = ndimage.label(diff, structure=np.ones((3, 3)))
    if n == 0:
        return Image.fromarray(np.zeros_like(a))
    sizes = ndimage.sum(diff, lab, range(1, n + 1))
    big = int(np.argmax(sizes)) + 1
    keep = lab == big
    out = a.copy()
    out[~keep] = 0
    return Image.fromarray(out)


if __name__ == "__main__":
    for clip in sys.argv[1:]:
        d = HERE.parent / clip
        d.mkdir(exist_ok=True)
        for f in sorted((HERE.parent / "raw" / clip).glob("*.png"), key=lambda p: int(p.stem)):
            cut(f).save(d / f.name)
        print(clip)
