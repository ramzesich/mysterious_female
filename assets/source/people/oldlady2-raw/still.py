"""Her stills made clean, by rule: her skin brought to her standing picture's tone, the lounger's specks off, her outline closed where the cut took it with
the slats.   clean(im) -> im;  python still.py read3 read [<try> <name> ...]  writes stills/<name>.png (96 x 72, the lounger's feet on the bottom row)."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
H = Path(__file__).resolve().parent
DARK = np.array([13, 1, 3])


def clean(im, tone=True):
    a = np.array(im.convert("RGBA")).astype(int)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    on = a[..., 3] > 0
    # (The slats' pale bits: low colour, light, at the picture's edge, under her shoulders.)
    for _ in range(3):
        pale = on & (a[..., :3].max(-1) - a[..., :3].min(-1) < 46) & (a[..., :3].min(-1) > 120)
        pale[:42] = False; pale[:44, 21:] = False         # (her white bun ends at row 41)
        out = ~on
        n = sum(np.roll(out, s, ax).astype(int) for s, ax in ((1, 0), (-1, 0), (1, 1), (-1, 1)))
        on &= ~(pale & (n >= 1))
    lab, k = ndimage.label(on, np.ones((3, 3)))
    if k > 1:
        sz = ndimage.sum(on, lab, range(1, k + 1)); on = lab == 1 + int(np.argmax(sz))
    if tone:
        skin = on & (r > g + 18) & (g > b + 12) & (r - b < 120) & (r > 130) & (r - g < 75) & ~((g > 150) & (b < 140) & (r - b > 95))
        a[..., 0][skin] = np.minimum(255, r[skin] + 4); a[..., 1][skin] -= 8; a[..., 2][skin] -= 9
    a[..., 3] = np.where(on, 255, 0)
    # (Her outline closed: a bare side of a coloured pixel gets a dark one beside it.)
    light = on & (a[..., :3].sum(-1) > 150)
    rim = ndimage.binary_dilation(light, np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]])) & ~on
    a[rim] = (*DARK, 255)
    a[~(on | rim)] = 0
    # (Greys left of the soft edge go dark; spikes of the rim off.)
    on = a[..., 3] > 0
    k8 = np.ones((3, 3)); k8[1, 1] = 0
    for _ in range(2):
        n = ndimage.convolve(on.astype(int), k8.astype(int), mode="constant")
        on &= ~((n <= 2) & (a[..., :3].sum(-1) < 330))
    edge = on & ndimage.binary_dilation(~on)
    grey = edge & (a[..., :3].max(-1) - a[..., :3].min(-1) < 30) & (a[..., :3].max(-1) < 190)
    a[grey] = (*DARK, 255)
    a[~on] = 0
    return Image.fromarray(a.astype("uint8"))


if __name__ == "__main__":
    from place import cut
    (H / "stills").mkdir(exist_ok=True)
    ims = []
    for t, n in zip(sys.argv[1::2], sys.argv[2::2]):
        im = clean(cut(Image.open(H / "tries" / f"{t}.png"))); im.save(H / "stills" / f"{n}.png"); ims.append(im)
    Z = 10
    s = Image.new("RGBA", (sum(96 * Z + 6 for _ in ims), 72 * Z), (120, 170, 205, 255))
    for i, im in enumerate(ims): s.alpha_composite(im.resize((960, 720), 0), (i * 966, 0))
    s.save(H / "tries/stills.png")
