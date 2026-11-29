"""The new lead-ins' frames cleaned (F1, 2026-11-29; the jobs in ../README.md): the generator moved and bent the cart
(up to 15 px in 8a's first frames), and the cart in these clips is the game's own, standing still. In every frame used:
the generator's cart is found by where its trolley's brass stands, the game's cart laid there, and every pixel that is
that cart's (near its colour at that spot), or is nearer the cart's colours than hers inside its box and not joined to
her, is taken out; what is left is her, moved back by the cart's shift and laid over the game's cart where it stood in
the start picture.

    python assets/source/her-mishaps/cart-start/fix_f1.py

Into ../cart-drape-run/ (8a: she runs into the bags) and ../cart-sit-back/ (8c: knocked backward onto them), numbered
in play order; their last frames are the old clips' own (the pinned ends), so each runs on into what was approved."""
import json
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

HERE = Path(__file__).resolve().parent
SRC = HERE.parent
R = HERE.parents[3]
W, H, FLOOR = 128, 136, 115
atlas = Image.open(R / "assets/ship/ship.png").convert("RGBA")
fr = json.load(open(R / "assets/ship/ship.json"))["frames"]


def piece(n):
    f = fr[n]["frame"]
    return atlas.crop((f["x"], f["y"], f["x"] + f["w"], f["y"] + f["h"]))


def cart(cx, flip):
    img = Image.new("RGBA", (W, H))
    for p, dy in ((piece("luggage-trolley"), 0), (piece("suitcases"), 29)):
        q = p.transpose(Image.FLIP_LEFT_RIGHT) if flip else p
        img.alpha_composite(q, (cx - q.width // 2, FLOOR + 1 - dy - q.height))
    return np.array(img).astype(int)


def brass(a):
    r, g, b, al = [a[..., i] for i in range(4)]
    return (al > 0) & (r > 190) & (g > 120) & (g < 200) & (b < 110)


def shift(a, dx):
    out = np.zeros_like(a)
    if dx > 0:
        out[:, dx:] = a[:, :-dx]
    elif dx < 0:
        out[:, :dx] = a[:, -dx:]
    else:
        out[:] = a
    return out


def near(rgb, pal):
    return ((rgb[..., None, :] - pal[None, None]) ** 2).sum(-1).min(-1)


def clean(path, base, start):
    """`base`: the game's cart alone where the start picture has it; `start`: the start picture (her colours)."""
    a = np.array(Image.open(path).convert("RGBA")).astype(int)
    # (The cart's shift: the trolley's brass, rows under the bags, against the game's.)
    want = brass(base)[96:117].any(0)
    best, dx = -1, 0
    for d in range(-20, 21):
        got = shift(a, -d)
        score = (brass(got)[96:117] & brass(base)[96:117]).sum()
        if score > best:
            best, dx = score, d
    a = shift(a, -dx)                    # the frame with its cart where the game's stands
    op = a[..., 3] > 0
    cm = base[..., 3] > 0
    herpal = np.unique(start[(start[..., 3] > 0) & ~cm][:, :3], axis=0)
    cartpal = np.unique(base[cm][:, :3], axis=0)
    rgb = a[..., :3]
    same = cm & op & (((rgb - base[..., :3]) ** 2).sum(-1) < 40 ** 2)
    ys, xs = np.where(cm)
    box = np.zeros_like(cm)
    box[ys.min() - 2:ys.max() + 3, xs.min() - 3:xs.max() + 4] = True
    herish = op & ~same & (~box | (near(rgb, herpal) <= near(rgb, cartpal)))
    # (Her dark hair lies over the bags' dark sides: a dark px is hers when it is not the cart's own at that spot, or
    # is nearer her hair than the cart's colour there.)
    hair = cm & op & (rgb.sum(-1) < 170) & (((rgb - base[..., :3]) ** 2).sum(-1) > 22 ** 2)
    m = herish | hair
    lab, n = ndimage.label(m, np.ones((3, 3)))
    if n:
        sizes = ndimage.sum(m, lab, range(1, n + 1))
        big = 1 + int(np.argmax(sizes))
        m = lab == big
    out = base.copy()
    out[m] = a[m]
    return Image.fromarray(out.astype(np.uint8)), dx, int(m.sum())


def run(name, tries, flip, cx, start, frames, tail, old):
    base = cart(cx, flip)
    st = np.array(Image.open(HERE / start).convert("RGBA")).astype(int)
    out = SRC / name
    out.mkdir(exist_ok=True)
    made = []
    for i in frames:
        im, dx, n = clean(SRC / "cart-tries/f1" / tries / f"{i}.png", base, st)
        print(name, i, "cart moved", dx, "her px", n)
        made.append(im)
    made += [Image.open(SRC / old / f"{i}.png").convert("RGBA") for i in tail]
    for k, im in enumerate(made):
        im.save(out / f"{k}.png")
    raw = [Image.open(SRC / "cart-tries/f1" / tries / f"{i}.png").convert("RGBA") for i in frames]
    s = Image.new("RGBA", (len(made) * 100, 2 * (H - 30)), (233, 223, 204, 255))
    for k, im in enumerate(made):
        s.alpha_composite(im.crop((14, 30, 114, H)), (k * 100, 0))
    for k, im in enumerate(raw):
        s.alpha_composite(im.crop((14, 30, 114, H)), (k * 100, H - 30))
    s.resize((s.width * 4, s.height * 4), Image.NEAREST).save(R / f"docs/part-11-round-3/f1/clean-{name}.png")


if __name__ == "__main__":
    # 8a: flat against the stack, her legs up behind her, over it; then the old clip's draped frame (the kick's first).
    run("cart-drape-run", "8a-1", True, 70, "start-8a-run.png", [5, 6, 7], [5], "cart-drape")
    # 8c: her knees give, back against the stack, her feet out and up, onto it; then the old clip's last three.
    run("cart-sit-back", "8c-1", False, 52, "start-8c-back.png", [1, 3, 4, 5, 6, 7], [6, 7, 8], "cart-sit")
