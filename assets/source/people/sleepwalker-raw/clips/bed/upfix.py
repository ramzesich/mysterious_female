"""Row 86: his getting up mended by rule: (1) the generator's faint ghosts of the duvet on the wall out: light pixels
(brightest channel 200 or more) that differ from the room by less than 90 in the sum of the channels; then only his
figure kept (the largest connected piece); (2) every pixel of his set to the nearest colour of his own approved frames
(the sleepwalk's first frame and the lying pose's own pixels), so the plaid stays his green and navy all through.
    python bed/upfix.py rup-1 rup-2   ->  <clip>-fix/<i>.png"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage

HERE = Path(__file__).resolve().parent
room = np.array(Image.open(HERE / "room.png").convert("RGB")).astype(int)


def palette():
    cols = set()
    for p in (HERE.parent / "raw/walk-1/0.png",):
        a = np.array(Image.open(p).convert("RGBA"))
        cols |= {tuple(c[:3]) for c in a.reshape(-1, 4) if c[3] > 128}
    lying = np.array(Image.open(HERE / "r-lying.png").convert("RGB")).astype(int)
    d = np.abs(lying - room).sum(2) > 24
    cols |= {tuple(c) for c in lying[d]}
    return np.array(sorted(cols))


PAL = palette()


def fix(path):
    a = np.array(Image.open(path).convert("RGBA")).astype(int)
    rgb = a[:, :, :3]
    diff = np.abs(rgb - room).sum(2)
    him = diff > 24
    ghost = (rgb.max(2) >= 200) & (diff < 90)
    him &= ~ghost
    lab, n = ndimage.label(him, structure=np.ones((3, 3)))
    if n:
        sizes = ndimage.sum(him, lab, range(1, n + 1))
        him = lab == int(np.argmax(sizes)) + 1
    out = np.zeros_like(a)
    px = rgb[him]
    near = PAL[np.argmin(((px[:, None, :] - PAL[None, :, :]) ** 2).sum(2), axis=1)]
    out[him, :3] = near
    out[him, 3] = 255
    return Image.fromarray(out.astype(np.uint8))


if __name__ == "__main__":
    print(len(PAL), "colours")
    for clip in sys.argv[1:]:
        d = HERE.parent / f"{clip}-fix"
        d.mkdir(exist_ok=True)
        for f in sorted((HERE.parent / "raw" / clip).glob("*.png"), key=lambda p: int(p.stem)):
            fix(f).save(d / f.name)
