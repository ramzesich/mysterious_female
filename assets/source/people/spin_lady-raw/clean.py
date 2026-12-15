"""The Spinnaker's two guests cut off their seats, frame by frame (the seats are in the room's picture), and mended by rule:
the lady's clips `page5` (a page turned) and `look5` (a look up), the old man's `sip5`. Into `../spin_lady/` and
`../spin_man/` (`stand.png`, `page/`, `look/`, `sip/`), each on a canvas 64 px wide with the figure's middle at 32.
Run `tools/build_people.py` after."""
import shutil
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
PEOPLE = Path(__file__).resolve().parents[1]
TRIES = PEOPLE.parent / "spinnaker" / "tries"
SKIN, SHADE = (242, 194, 165), (186, 123, 102)
WHITE, DARK, LID = (245, 245, 244), (25, 29, 46), (83, 66, 66)


def load(who, name):
    a = np.array(Image.open(PEOPLE / f"{who}-raw" / f"{name}.png").convert("RGBA"))
    a[..., 3] = np.where(a[..., 3] > 90, 255, 0)
    a[a[..., 3] == 0] = 0
    return a


def seat(name, w):
    im, s = Image.new("RGBA", (w, 64)), Image.open(TRIES / f"seat-{name}.png").convert("RGBA")
    im.alpha_composite(s, ((w - s.width) // 2, 62 - s.height))
    return np.array(im)


def own(who, first, s):
    """The figure's own pixels that the still took for the seat's (a grey of his trousers near the sofa's blue): where, and what."""
    a, still = load(who, first), load(who, "still")
    far = (a[..., 3] > 0) & ((np.abs(a[..., :3].astype(int) - s[..., :3].astype(int)).max(2) >= 34) | (s[..., 3] == 0))
    lab, n = ndimage.label(far)
    fig = lab == 1 + int(np.argmax(ndimage.sum(far, lab, range(1, n + 1))))
    fig = ndimage.binary_fill_holes(ndimage.binary_closing(fig, np.ones((3, 3)), iterations=2)) & (a[..., 3] > 0)
    return still, a, fig & (still != a).any(2)


def cut(a, s, x0, back):
    """What is not the seat's own pixels: the figure, in one piece; its canvas from x0, 64 px wide."""
    still, first, lost = back
    lost = lost & (np.abs(a.astype(int) - still.astype(int)).max(2) < 40)
    a = np.where(lost[..., None], first, a)
    near = np.abs(a[..., :3].astype(int) - s[..., :3].astype(int)).max(2) < 34
    fig = (a[..., 3] > 0) & ~(near & (s[..., 3] > 0))
    lab, n = ndimage.label(fig, np.ones((3, 3)))
    size = ndimage.sum(fig, lab, range(1, n + 1))
    fig = np.isin(lab, [i + 1 for i, v in enumerate(size) if v >= 12])
    fig = ndimage.binary_fill_holes(fig | lost) & (a[..., 3] > 0)
    out = np.where(fig[..., None], a, 0).astype("uint8")
    wide = np.zeros((64, 160, 4), "uint8")
    wide[:, 40:40 + a.shape[1]] = out
    return Image.fromarray(wide[:, 40 + x0:104 + x0])


def lady_page(i):
    a, s = load("spin_lady", f"page5/{i}"), load("spin_lady", "still")
    # (Her hand's dark outline across her face: the skin's shade.)
    for y in range(25, 29):
        for x in range(28, 42):
            if a[y, x, :3].sum() < 130 and s[y, x, :3].sum() > 200 and s[y, x, 3]:
                a[y, x, :3] = SHADE
    return a


def lady_look(i):
    a = load("spin_lady", f"look5/{i}")
    if 4 <= i <= 9:
        for x in range(28, 37):                     # (two specks either side of her mouth)
            if tuple(a[23, x, :3]) == LID:
                a[23, x, :3] = SKIN
        # Both eyes open as she looks up, both shut at the blink.
        for x, c in zip(range(28, 31), (LID,) * 3 if i in (7, 8) else (WHITE, DARK, WHITE)):
            a[21, x, :3] = c
        for x, c in zip(range(33, 36), (LID,) * 3 if i in (7, 8) else (WHITE, DARK, WHITE)):
            a[21, x, :3] = c
    return a


def save(who, stand, clips):
    out = PEOPLE / who
    if out.exists():
        shutil.rmtree(out)
    out.mkdir()
    stand.save(out / "stand.png")
    for clip, frames in clips.items():
        (out / clip).mkdir()
        for i, f in enumerate(frames):
            f.save(out / clip / f"{i}.png")


if __name__ == "__main__":
    chair, sofa = seat("cream", 64), seat("navy", 80)
    hers, his = own("spin_lady", "s29", chair), own("spin_man", "s11", sofa)
    print("put back:", int(hers[2].sum()), "px of hers,", int(his[2].sum()), "of his")
    save("spin_lady", cut(load("spin_lady", "still"), chair, 0, hers),
         {"page": [cut(lady_page(i), chair, 0, hers) for i in range(1, 12)], "look": [cut(lady_look(i), chair, 0, hers) for i in range(3, 12)]})
    save("spin_man", cut(load("spin_man", "still"), sofa, 20, his), {"sip": [cut(load("spin_man", f"sip5/{i}"), sofa, 20, his) for i in range(1, 16)]})
