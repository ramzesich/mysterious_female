"""Deck 7's play-test, 3, the forward lobby: the florist's art (tools/build_florist.py) on the spot, the rough's two
moments. python docs/part-11-round-3/deck7/pt3b_preview.py [pal]: into pt3b-preview.gif, .png (`pal`: on the palette)."""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

import pt3b_rough as r
from pt3b_rough import BASE, FLOOR, FPS, HERE, MI, MM, RUN, W, X, cell, her

sys.path.insert(0, str(r.ROOT / "tools"))
from palettize import palettize  # noqa: E402

PAL = "pal" in sys.argv
ART = r.ROOT / "assets/source/people/florist"


def load(p):
    im = Image.open(ART / p).convert("RGBA")
    return palettize(im) if PAL else im


WALK = [load(f"walk/{i}.png") for i in range(8)]
FUSS = [load(f"fuss/{i}.png") for i in range(25)]
GASP = [load(f"gasp/{i}.png") for i in range(13)]
BQ, URN = (Image.open(r.ROOT / f"assets/source/people/florist-raw/{n}-a.png").convert("RGBA") for n in ("bouquet", "urn"))
HAT = Image.open(r.ROOT / "assets/ship/florist/bits.png").convert("RGBA").crop((214, 19, 254, 52))


def washed(im, k=0.2, wall=(182, 98, 76)):
    """The deck's 20% toward the wall: the urns; she and the bouquet while she is at one, out of Bumbusik's way."""
    o = im.copy()
    px = o.load()
    for y in range(o.height):
        for x in range(o.width):
            if px[x, y][3]:
                px[x, y] = tuple(round(c * (1 - k) + w * k) for c, w in zip(px[x, y], wall)) + (255,)
    return o


URN, BQW = washed(URN), washed(BQ)
FWD, AFT, STOP, SPEED, WFPS = 75.5, 80.95, 26, 54, 10
STAY, HOLD = 2.6, 0.25


def urn(f, m, full):
    x = round(X(m))
    if full:
        f.alpha_composite(BQW, (x - 20, FLOOR - 34 - 37))
    f.alpha_composite(URN, (x - 14, FLOOR - 36))


def put(f, im, x, way, foot=None):
    b = im.getbbox()
    if way < 0:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
        mid = im.width - 1 - im.width // 2
    else:
        mid = im.width // 2
    f.alpha_composite(im, (round(x) - mid, FLOOR + 1 - b[3]))


def fuss(u):
    """Her fuss over STAY s: primps, steps back with her hands on her hips, shakes her head."""
    k = 1 + int(u / STAY * 23.99)
    return washed(FUSS[min(k, 24)])


def one(t):
    f = BASE.copy()
    x0, x1 = X(AFT) - STOP, X(FWD) + STOP
    walk = (x0 - x1) / SPEED
    a = t - walk
    set_ = HOLD <= a < HOLD + STAY
    urn(f, FWD, set_)
    urn(f, AFT, False)
    hx = X(74.55) if t > 0.5 else X(73.4) + (t / 0.5) * (X(74.55) - X(73.4))
    go = a - HOLD - 0.35
    if go > 0:
        hx += RUN * go
    if a < 0:
        put(f, WALK[int(t * WFPS) % 8], x0 - SPEED * t, -1)
    elif a < HOLD:
        put(f, WALK[7], x1, -1)
    elif set_:
        put(f, fuss(a - HOLD), x1, 1)
    elif a < 2 * HOLD + STAY:
        put(f, WALK[7], x1, -1)
    else:
        u = a - 2 * HOLD - STAY
        put(f, WALK[int(u * WFPS) % 8], x1 + SPEED * u, 1)
    if t < 0.5 or go > 0:
        her(f, "run", int(t * 14), hx, False)
    else:
        her(f, "stand", 0, hx, False)
    return f, hx


HIT, REACH, CX = 0.9, 44, X(77.9)


def two(t):
    f = BASE.copy()
    urn(f, FWD, False)
    urn(f, AFT, False)
    u = t - HIT
    fx = CX - SPEED * min(u, 0)
    hx = CX - REACH + RUN * min(u, 0)
    if u < 0:
        put(f, WALK[int(t * WFPS) % 8], fx, -1)
        her(f, "run", int(t * 14), hx, False)
        return f, hx
    g = int(u * 10)
    put(f, GASP[g if g < 13 else 4 + (g - 4) % 9], fx, -1)
    ids = MM["anims"]["cart-bounce"]
    j = min(len(ids) - 1, int(u * 10))
    gx = round(hx) - 18
    f.alpha_composite(cell(MI, ids[j], MM["cols"], 112), (gx - 56, FLOOR - 112 + (2 if j >= 3 else 0)))
    hat = gx - 56 + 53, FLOOR - 112 + 2 + 76 + 7                # (her head's middle, the hat's lowest row)
    LAND = 0.75
    a, b = (fx - 17, FLOOR - 44), (hat[0], hat[1] - 26)
    if u < LAND:
        q = u / LAND
        top = 88
        ha, hb = FLOOR - a[1], FLOOR - b[1]
        up, dn = (top - ha) ** .5, (top - hb) ** .5
        s = q * (up + dn) - up
        x, y = a[0] + (b[0] - a[0]) * q, FLOOR - (top - s * s)
        im = BQ.rotate(90 * int(q * 2.999), expand=True)
        f.alpha_composite(im, (round(x - im.width / 2), max(0, round(y - im.height / 2))))
    else:
        bonk = 1 if u < LAND + 0.1 else 0
        f.alpha_composite(HAT, (hat[0] - 20, hat[1] - 33 + bonk))
        for i in range(8):                                      # (petals, off it as it lands)
            v = u - LAND - 0.05 * i
            if v > 0:
                px = hat[0] - 22 + i * 6 + 2 * (i % 2) + round(2 * (v * 3 % 2 - 1))
                py = min(hat[1] - 6 + 24 * v + 4 * (i % 3), FLOOR)
                ImageDraw.Draw(f).rectangle([px, py, px + 1, py], fill=[(232, 130, 170), (250, 240, 225), (240, 120, 40)][i % 3])
    return f, hx


def main():
    frames, keep = [], []
    for fn, secs, marks in ((one, 9.2, (1.0, 3.0, 5.0, 6.0, 6.8, 8.6)), (two, HIT + 2.9, (0.8, HIT + 0.35, HIT + 0.6, HIT + 2.2))):
        cam = None
        for i in range(int(secs * FPS)):
            t = i / FPS
            f, x = fn(t)
            c = min(max(x - 240, 0), BASE.width - W)
            cam = c if cam is None else cam + (c - cam) * 0.3
            g = f.crop((round(cam), 0, round(cam) + W, 144)).convert("RGB")
            frames.append(g.resize((W * 2, 288), Image.NEAREST))
            if any(abs(t - m) < 0.024 for m in marks):
                keep.append(g)
        frames += [frames[-1]] * 8
    both = Image.new("RGB", (W * 2, 288 * 2))
    both.paste(frames[30], (0, 0))
    both.paste(frames[-10], (0, 288))
    pal = both.quantize(250)
    out = [f.quantize(palette=pal, dither=Image.Dither.NONE) for f in frames]
    n = "-pal" if PAL else ""
    out[0].save(HERE / f"pt3b-preview{n}.gif", save_all=True, append_images=out[1:], duration=50, loop=0)
    sh = Image.new("RGB", (W * 2 + 8, 148 * ((len(keep) + 1) // 2)), (255, 255, 255))
    for i, g in enumerate(keep):
        sh.paste(g, (i % 2 * (W + 8), i // 2 * 148))
    sh.resize((sh.width * 2, sh.height * 2), Image.NEAREST).save(HERE / f"pt3b-preview{n}.png")
    print(len(frames), len(keep), sh.size)


if __name__ == "__main__":
    main()
