"""Takes the couple off the flat set: gen/<name>/NN.png -> clips/<name>/NN.png (144 x 104, transparent: the two of them and the hat) and her chair's place in each frame
(clips/<name>/chair.json: px from its place at the table). over(): them in the game's own furniture. python cut.py give-1"""
import json
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as nd
import two as Q
from sets import CHAIR, FLOOR, H, HIS, TABLE, W, furniture
HERE = Path(__file__).resolve().parent
DARK = (30, 26, 32)
EIGHT = np.ones((3, 3))


def shape(x, flip=False):
    p = np.array(Q.R.piece("patio-chair"))[..., 3] > 127
    p = p[:, ::-1] if flip else p
    out = np.zeros((H, W), bool)
    x0, y0 = x - p.shape[1] // 2, FLOOR - p.shape[0]
    for y, i in zip(*np.where(p)):
        if 0 <= x0 + i < W:
            out[y0 + y, x0 + i] = True
    return out


SHAPES = {d: shape(CHAIR + d) for d in range(-34, 5)}


HIM = np.zeros((H, W, 4), np.uint8)
HIM[FLOOR - 72:FLOOR + 8] = np.array(Image.open(HERE / "still/him-3-sat.png").convert("RGBA"))
HIM_TEAL = (HIM[..., 3] > 0) & (HIM[..., 1].astype(int) > HIM[..., 0].astype(int) + 12) & (np.arange(H)[:, None] >= 54)   # (not his glasses)
BODY = 58      # (from this row down nothing of hers is ever over him)


def cut(path, still=True):
    a = np.array(Image.open(path).convert("RGB")).astype(int)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    green = (g > r + 45) & (g > b + 45) & (b < 0.6 * g)
    magenta = (r > g + 70) & (b > g + 70)
    yellow = (r > b + 120) & (g > b + 120) & (g > 170)
    ground = green | magenta | yellow
    fore = magenta & (np.arange(W)[None, :] < 72)
    best = max(SHAPES, key=lambda d: (fore & SHAPES[d]).sum() - 0.5 * (fore & ~SHAPES[d]).sum())
    keep = ~ground
    # the fringe where the flat furniture meets the ground (blue-greys, mauves, dull greens): only where it touches furniture or ground
    near = nd.binary_dilation(ground, EIGHT)
    edge = near & keep
    mauve = (r > g + 30) & (b > g + 25)
    blue = (b > r + 25) & (g < 125) & (b > g - 25) & (r + g + b > 110) & nd.binary_dilation(magenta, EIGHT)
    dull = (g > r + 14) & (b < 0.72 * g)
    olive = (r > b + 90) & (g > b + 80)
    out = np.zeros((H, W, 4), np.uint8)
    out[..., :3] = a
    out[edge & dull, :3] = DARK
    keep &= ~(edge & (mauve | blue | olive))
    # (dotted fringe along the chairs: thin, only touching magenta)
    lab, k = nd.label(keep, EIGHT)
    for i, s in enumerate(nd.sum(keep, lab, range(1, k + 1)), 1):
        if s < 14:
            keep[lab == i] = False
    # (teal specks on her edges, the hat's and the hair's: his shirt and shorts are the only teal)
    teal = (g > r + 12) & (b > r + 12) & keep & ~nd.binary_dilation(HIM_TEAL, EIGHT, iterations=2)
    for y, x in zip(*np.where(teal)):
        n = [(u, v) for u in (y - 1, y, y + 1) for v in (x - 1, x, x + 1) if 0 <= u < H and 0 <= v < W and not keep[u, v]]
        if a[y, x].sum() < 330 or len(n) < 3:
            out[y, x, :3] = DARK
        else:
            keep[y, x] = False
    out[..., 3] = keep * 255
    if still:      # (he sleeps on: his body the still's own px, his face too where it is in sight)
        d = np.abs(out[..., :3].astype(int) - HIM[..., :3]).sum(-1)
        own = (HIM[..., 3] > 0) & ((np.arange(H)[:, None] >= BODY) | ((d < 110) & keep))
        out[own] = HIM[own]
        stray = keep & ~own & (np.arange(H)[:, None] >= BODY) & (np.arange(W)[None, :] >= 74) & (HIM[..., 3] == 0)
        out[stray & nd.binary_dilation(HIM[..., 3] > 0, EIGHT), 3] = 0
    return out, best


def arms(dx):
    t = Image.new("RGBA", (W, H))
    p = Q.R.piece("patio-chair-arm")
    t.alpha_composite(p, (CHAIR + 3 + dx - p.width // 2, FLOOR - p.height))
    u = Image.new("RGBA", (W, H))
    u.alpha_composite(p, (CHAIR + 3 - p.width // 2, FLOOR - p.height))
    t.alpha_composite(u.transpose(Image.FLIP_LEFT_RIGHT))
    return t


def over(im, dx, ground=(150, 205, 238, 255), arm=True):
    s = Image.new("RGBA", (W, H), ground)
    furniture(s, CHAIR + dx, True)
    s.alpha_composite(im if isinstance(im, Image.Image) else Image.fromarray(im))
    if arm:
        s.alpha_composite(arms(dx))
    return s


def run(name):
    from fetch import strip
    o = HERE / "clips" / name
    c = HERE / "gen" / name / "over"
    for p in (o, c):
        p.mkdir(parents=True, exist_ok=True)
    places = []
    for f in sorted((HERE / "gen" / name).glob("[0-9]*.png")):
        im, dx = cut(f)
        places.append(int(dx))
        Image.fromarray(im).save(o / f.name)
        over(im, dx).save(c / f.name)
    json.dump(places, open(o / "chair.json", "w"))
    print(name, places)
    strip("over-" + name, box=(26, 24, 114, 94), folder=c, k=4, cols=5, step=2)


def start(name, frame, out):
    """The next clip's start: a cut frame on a clean flat set."""
    places = json.load(open(HERE / "clips" / name / "chair.json"))
    im = Image.new("RGBA", (W, H), (0, 177, 64, 255))
    furniture(im, CHAIR + places[frame])
    im.alpha_composite(Image.open(HERE / "clips" / name / f"{frame:02d}.png").convert("RGBA"))
    (HERE / "starts").mkdir(exist_ok=True)
    im.convert("RGB").save(HERE / f"starts/{out}.png")


if __name__ == "__main__":
    for n in sys.argv[1:]:
        run(n)
