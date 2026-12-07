"""Deck 7's play-test, 3: Entourage's drone (GC) and its vending machine (GE), a moving rough over the laid-out room
(pt3-base.png, by pt3_layout.py), no generations. She comes from the glass door, three times: crawls under the drone, hops the
machine's cans; runs at the drone, which tangles in her hair and spins her; steps on a can. Into pt3-rough.gif (2x, 50 ms a
frame) and pt3-rough.png (moments).

    python docs/part-11-round-3/deck7/pt3_rough.py"""
import json
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SPR = ROOT / "assets/sprites"
BASE = Image.open(HERE / "pt3-base.png").convert("RGBA")
A, FLOOR, FPS, W = 57.0, 136, 20, 480
INK = (30, 22, 36, 255)
HM, HI = json.loads((SPR / "her.json").read_text(encoding="utf8")), Image.open(SPR / "her.png").convert("RGBA")
GM, GI = json.loads((SPR / "gags.json").read_text(encoding="utf8")), Image.open(SPR / "gags.png").convert("RGBA")
HEADS = json.loads((SPR / "heads.json").read_text(encoding="utf8"))
RUN, CRAWL = 140, 88


def X(m):
    return (m - A) * 48


MACHINE = X(61.0)


SEAT = {"slipfall": (3, 2), "dazed-sit-plain": (0, 2)}     # from which frame, px lower (the game's `herDrop(LIE_DROP.px)`)


def her(f, clip, k, x, up=0, flip=True):
    if clip in SEAT and k >= SEAT[clip][0]:
        up -= SEAT[clip][1]
    a = HM["anims"][clip]
    i = a[k % len(a)]
    c = HI.crop((i % 48 * 84, i // 48 * 84, i % 48 * 84 + 84, i // 48 * 84 + 84))
    if flip:
        c = c.transpose(Image.FLIP_LEFT_RIGHT)
    f.alpha_composite(c, (round(x) - 42, FLOOR - 84 + 1 - round(up)))


def gag(f, clip, k, x):
    """The spin, her middle where it starts at `x` (column 72 of its cell; 64 as it ends); sat, 5 px lower: her bottom on the floor."""
    i = GM["anims"][clip][k]
    cols = GI.width // 128
    c = GI.crop((i % cols * 128, i // cols * 128, i % cols * 128 + 128, i // cols * 128 + 128)).transpose(Image.FLIP_LEFT_RIGHT)
    low = 5 if k >= len(GM["anims"][clip]) - 3 else 1
    f.alpha_composite(c, (round(x) - 55, FLOOR - 121 + low))
    hx, hy, top = HEADS["gags"][clip][k]
    return x - 55 + 127 - hx, FLOOR - 121 + low + top


def drone(f, x, y, t, tilt=0):
    """Its body's middle at (x, y), drawn over: 26 wide."""
    d = ImageDraw.Draw(f)
    x, y = round(x), round(y)
    for s in (-9, 9):
        yy = y - 4 + round(tilt * s / 9)
        d.line([(x, y - 1), (x + s, yy + 2)], fill=INK)
        w = 5 if int(t * 20) % 2 else 3
        d.line([(x + s - w, yy), (x + s + w, yy)], fill=(200, 225, 235, 255))
        d.point([(x + s, yy + 1)], fill=INK)
    d.rectangle([x - 5, y - 2, x + 5, y + 3], fill=(235, 235, 240), outline=INK)
    d.point([(x - 3, y + 1), (x + 3, y + 1)], fill=(230, 40, 60, 255))


def path(way, t):
    """way: [(s, x, height)]: darts between them, with a tremble."""
    x, h, tilt = way[0][1], way[0][2], 0
    for (t0, x0, h0), (t1, x1, h1) in zip(way, way[1:]):
        if t >= t1:
            x, h, tilt = x1, h1, 0
            continue
        if t > t0:
            u = (t - t0) / (t1 - t0)
            e = u * u * (3 - 2 * u)
            x, h = x0 + (x1 - x0) * e, h0 + (h1 - h0) * e
            tilt = 2 if x1 > x0 + 20 else -2 if x1 < x0 - 20 else 0
        break
    return x + 1.5 * math.sin(t * 9), h + 1.5 * math.sin(t * 13 + 1), tilt


GATES = [66.5, 70.3]                                        # the racing rings' middles (m)
CLEAR, GATE_H = 36, (56, 82)                                # px either side of one it must be within its opening, and that
ZONES = [(65.0, 65.7), (67.3, 69.5), (71.1, 71.7)]


def zone(x):
    return 0 if x < X(GATES[0]) else 1 if x < X(GATES[1]) else 2


def wild(seed, secs, lo=42, hi=96, at=None, start=68.4):
    """Random darts and hovers; **from one side of a ring to the other only through its opening** (the user: never through its
    edge or its stand): level with it before, and until past. `at`: [(s, x, h)] it must be at (between the rings)."""
    r = random.Random(seed)
    t, x, h = -1.0, X(start), 70
    way, at = [(t, x, h)], list(at or [])

    def go(n, nx, nh):
        nonlocal t, x, h
        t, x, h = t + n, nx, nh
        way.append((t, x, h))
    while t < secs:
        z = zone(x)
        if at and at[0][0] - t < 1.1:
            s, xx, hh = at.pop(0)
            zz = zone(xx)
            if zz == z:
                if s - t > 0.45:
                    go(s - t - 0.35, min(X(ZONES[z][1]), max(X(ZONES[z][0]), x + r.uniform(-60, 60))), r.uniform(lo, hi))
                go(s - t, xx, hh)
                continue
            nz = z + (1 if zz > z else -1)
            at.insert(0, (s, xx, hh))
        else:
            nz = r.choice([q for q in (z - 1, z, z, z + 1) if 0 <= q <= 2])
        if nz == z:
            go(r.uniform(0.18, 0.38), X(r.uniform(*ZONES[z])), r.uniform(lo, hi))
            if r.random() < 0.3:
                go(r.uniform(0.1, 0.3), x, h)
        else:
            g, side = X(GATES[min(z, nz)]), 1 if nz > z else -1
            gh = r.uniform(*GATE_H)
            go(0.2, g - side * CLEAR, gh)
            go(0.28, g + side * CLEAR, min(GATE_H[1], max(GATE_H[0], gh + r.uniform(-6, 6))))
    return way


def pilot(f, t, oops=False):
    d = ImageDraw.Draw(f)
    x, k = round(X(72.2)), int(t * 6) % 2
    d.rectangle([x - 7, FLOOR - 33, x + 6, FLOOR - 13], fill=(48, 42, 58), outline=INK)
    d.rectangle([x - 8, FLOOR - 48, x + 6, FLOOR - 33], fill=(228, 176, 140), outline=INK)
    d.rectangle([x - 8, FLOOR - 51, x + 8, FLOOR - 44], fill=(240, 80, 150), outline=INK)
    d.rectangle([x + 2, FLOOR - 46, x + 8, FLOOR - 36], fill=(240, 80, 150), outline=INK)
    d.rectangle([x - 11, FLOOR - (50 if oops else 43), x - 1, FLOOR - (45 if oops else 38)], fill=INK)
    d.rectangle([x - 24, FLOOR - 15, x - 2, FLOOR - 9], fill=(60, 80, 140), outline=INK)
    d.rectangle([x - 26, FLOOR - 13, x - 21, FLOOR - 1], fill=(60, 80, 140), outline=INK)
    d.rectangle([x - 17, FLOOR - 26 - k, x - 8, FLOOR - 21 - k], fill=(90, 90, 100), outline=INK)


def machine(f, t, shots):
    """Its tell: it shudders 0.6 s before each shot, its window flickering."""
    if any(s - 0.6 < t < s for s, _ in shots):
        x0, y0 = int(MACHINE) - 22, FLOOR - 70
        c = f.crop((x0, y0, x0 + 44, FLOOR))
        f.paste(BASE.crop((int(X(59.6)), y0, int(X(59.6)) + 44, FLOOR)), (x0, y0))
        f.alpha_composite(c, (x0 + (1 if int(t * 20) % 2 else -1), y0))
        if int(t * 10) % 2:
            f.alpha_composite(Image.new("RGBA", (22, 43), (255, 255, 255, 110)), (x0 + 5, y0 + 9))


SPREAD = 52                                                 # (px it rolls after its hop: 2.1 m from the machine in all; the user: narrower)
COLS = [(240, 190, 40), (225, 90, 60), (70, 160, 70), (90, 110, 220)]


def cans(f, t, shots, gone=None):
    out = []
    for i, (s, way) in enumerate(shots):
        u = t - s
        if u < 0 or i == gone:
            continue
        x = MACHINE - 5 + way * 14
        if u < 0.36:                                        # (out of the flap, over, down to the floor)
            x += way * 110 * u
            h = 9 + 60 * u - 235 * u * u
        else:
            v = 105
            far = min(v * (u - 0.36), SPREAD)
            x += way * (40 + far)
            h = 0
        rolling = u < 0.36 or far < (SPREAD)
        out.append((x, max(0, h), rolling))
        d = ImageDraw.Draw(f)
        xx, y = round(x), FLOOR - round(max(0, h))
        d.ellipse([xx - 4, y - 8, xx + 4, y], fill=COLS[i % 4], outline=INK)
        a = u * 14 * way if rolling else 1
        d.line([(xx - 2.5 * math.cos(a), y - 4 - 2.5 * math.sin(a)), (xx + 2.5 * math.cos(a), y - 4 + 2.5 * math.sin(a))], fill=(250, 250, 250))
    return out


def kicked(f, d, cx):
    d.ellipse([cx - 4, FLOOR - 8, cx + 4, FLOOR], fill=COLS[0], outline=INK)


def hop(t, t0):
    u = t - t0
    h = 342 * u - 450 * u * u
    return h if 0 < u and h > 0 else 0


def walked(t, legs):
    """legs: [(secs, speed, clip)] from x0: her place and clip at t."""
    x, t0 = legs[0], 0
    for secs, v, clip in legs[1:]:
        u = min(secs, t - t0)
        x -= v * u
        if t - t0 < secs:
            return x, clip
        t0 += secs
    return x, legs[-1][2]


# 1. Under the drone on her hands and knees, the cans hopped.
LEGS = [X(73.6), (0.75, RUN, "run"), (0.5, 0, "stand"), (3.25, CRAWL, "crawl"), (2.2, RUN, "run")]
WAY1 = wild(11, 9, at=[(2.4, X(69.3), 42), (3.4, X(67.6), 42)])
SHOTS1 = [(0.2, -1), (2.2, 1), (4.35, 1), (5.75, -1)]


def one(t):
    f = BASE.copy()
    machine(f, t, SHOTS1)
    pilot(f, t)
    x, clip = walked(t, LEGS)
    cans(f, t, SHOTS1)
    up = hop(t, 4.98) or hop(t, 5.9)
    if up and clip == "run":
        her(f, "rise" if up and (hop(t + 0.05, 4.98) or hop(t + 0.05, 5.9)) > up else "fall", 0, x, up)
    else:
        her(f, clip, int(t * 14 if clip == "run" else t * 9), x)
    dx, dh, tilt = path(WAY1, t)
    drone(f, dx, FLOOR - dh, t, tilt)
    return f, x


# 2. At a run: it dips into her hair and spins her.
HIT = 1.15
WAY2 = wild(5, HIT - 0.5, at=[(HIT, X(72.6) - RUN * HIT - 4, 56)])


def two(t):
    f = BASE.copy()
    machine(f, t, [(2.4, 1)])
    pilot(f, t, t > HIT + 0.5)
    cans(f, t, [(2.4, 1)])
    x = X(72.6) - RUN * min(t, HIT)
    u = t - HIT
    if u < 0:
        her(f, "run", int(t * 14), x)
        dx, dh, tilt = path(WAY2, t)
        drone(f, dx, FLOOR - dh, t, tilt)
        return f, x
    SPIN = [1] + [2, 3, 4, 5, 6] * 4 + [7, 8, 9, 10, 11]
    k = int(u * 16)
    if k < len(SPIN):
        hx, top = gag(f, "jog-spin-stand", SPIN[k], x)
    else:
        kk = 1 + int((u - len(SPIN) / 16) * 6) % 5
        her(f, "dazed-sit-plain", kk, x + 8)
        hx, _, top = HEADS["her"]["dazed-sit-plain"][kk]
        hx, top = x + 8 - 42 + 83 - hx, FLOOR - 84 + 3 + top
    v = u - len(SPIN) / 16 - 1.0
    if v < 0:
        drone(f, hx, top - 1 + (1 if k < len(SPIN) else 0), t, [-2, 0, 2, 0][int(t * 16) % 4] if k < len(SPIN) else 2)
    else:
        drone(f, hx + 60 * v + 6 * math.sin(v * 9), top - 1 - 45 * v, t, [-2, 0, 2, 0][int(t * 10) % 4])
    return f, x


# 3. Onto a can.
SHOTS3 = [(0.62, 1)]


def three(t):
    f = BASE.copy()
    machine(f, t, SHOTS3)
    pilot(f, t)
    x0 = X(65.6)
    st = None
    tt = 0
    while tt < 3:                                           # (when she meets it)
        c = cans(BASE.copy(), tt, SHOTS3)
        if c and c[0][1] == 0 and abs(c[0][0] - (x0 - RUN * tt)) < 6:
            st = tt
            break
        tt += 0.02
    x = x0 - RUN * min(t, st)
    u = t - st
    if u < 0:
        cans(f, t, SHOTS3)
        her(f, "run", int(t * 14), x)
    else:
        n = len(HM["anims"]["slipfall"])
        k = int(u * 11)
        d = ImageDraw.Draw(f)
        cx = x + 10 + min(150 * u, 140)
        kicked(f, d, cx)
        her(f, "slipfall" if k < n else "dazed-sit-plain", k if k < n else 1 + int((u - n / 11) * 6) % 5, x)
    dx, dh, tilt = path(wild(21, 5), t)
    drone(f, dx, FLOOR - dh, t, tilt)
    return f, x


def main():
    frames, keep = [], []
    for fn, secs, marks in ((one, 6.6, (0.9, 2.45, 3.5, 5.3)), (two, HIT + 3.6, (HIT - 0.1, HIT + 0.6, HIT + 2.2)), (three, 2.6, (0.5, 1.5))):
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
    both = Image.new('RGB', (W * 2, 288 * 3))
    for k, i in enumerate((20, 118, 180)):
        both.paste(frames[i], (0, 288 * k))
    pal = both.quantize(200)
    out = [f.quantize(palette=pal, dither=Image.Dither.NONE) for f in frames]
    out[0].save(HERE / "pt3-rough.gif", save_all=True, append_images=out[1:], duration=50, loop=0)
    sh = Image.new("RGB", (W * 2 + 8, 148 * ((len(keep) + 1) // 2)), (255, 255, 255))
    for i, g in enumerate(keep):
        sh.paste(g, (i % 2 * (W + 8), i // 2 * 148))
    sh.save(HERE / "pt3-rough.png")
    print(len(frames), len(keep), sh.size)


if __name__ == "__main__":
    main()
