"""Deck 7's play-test, 7: HK, the girl boxing in a VR headset, a moving rough, no generations: the girl is another kid's standing
picture with a headset and arms drawn on. 1: her round, Bumbusik gets by in the breather. 2: a swing from the front. 3: a swing at her
back. 4: a tangerine. Into pt7-rough.gif (2x, 50 ms) and pt7-rough.png.

    python docs/part-11-round-3/deck7/pt7_rough.py"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SPR = ROOT / "assets/sprites"
FLOOR, FPS, W = 136, 20, 480
A = 186.2                                                   # the view's left edge, m


def grab():
    if (HERE / "pt7-base.png").exists():
        return
    sys.path.insert(0, str(ROOT / "tools"))
    import playtest as pt
    import walk
    from playtest import D7, exact_x as EX
    S = "window.__ship"
    b = pt.Browser(stepped=True)
    try:
        b.open("?play&at=arcade7", start=None)
        pt.wait(1)
        b.eval(f"(() => {{ const c = {S}.cameras.main; c.stopFollow(); c.centerOn({EX(A) + 240}, {D7 - 60}); {S}.player.setAlpha(0); }})()")
        b.advance(0.2, draw=False)
        img = walk.snap(b)
        v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
        print(v, EX(A))
        img.crop((0, int(D7 - 136 - v[1]), 480, int(D7 + 8 - v[1]))).save(HERE / "pt7-base.png")
    finally:
        b.close()


grab()
BASE = Image.open(HERE / "pt7-base.png").convert("RGBA")


def X(m):
    return (m - A) * 48


def load(f, c, cols=None):
    d = json.loads((SPR / f"{f}.json").read_text(encoding="utf8"))
    im = Image.open(SPR / f"{f}.png").convert("RGBA")
    n = cols or im.width // c
    an = d.get("anims") or d["clips"]
    return lambda k, j: im.crop((an[k][j] % n * c, an[k][j] // n * c, an[k][j] % n * c + c, an[k][j] // n * c + c))


HER, GAG = load("her", 84, 48), load("gags", 128)
RUNW = 140
KID = Image.open(ROOT / "assets/source/people/splash_runner/stand.png").convert("RGBA")
KID = KID.crop(KID.getbbox()).resize((25, 42), Image.NEAREST)
WALL = np.array((0x1d, 0x1f, 0x3a))
FRUIT = Image.new("RGBA", (9, 9))
ImageDraw.Draw(FRUIT).ellipse((0, 0, 8, 8), fill="#f28c28", outline="#7a3018")


def her(f, src, clip, k, x, up=0, drop=1, flip=False):
    c = src(clip, k)
    if flip:
        c = c.transpose(Image.FLIP_LEFT_RIGHT)
    s = c.width
    f.alpha_composite(c, (round(x) - s // 2, round(FLOOR - (121 if s == 128 else s) + drop - up)))


def arm(d, x0, y0, x1, y1):
    d.line((x0, y0, x1, y1), fill="#2e1f1a", width=5)
    d.line((x0, y0, x1, y1), fill="#e0a07a", width=3)
    d.rectangle((x1 - 3, y1 - 3, x1 + 3, y1 + 3), fill="#e8e8f0", outline="#2e222f")


def kid(f, x, way, pose, u=0.0):
    """The girl: `guard` (fists up, bouncing), `swing` (u 0 to 1: back, out, in), `puff` (bent, washed), `win` (arms up)."""
    l = Image.new("RGBA", (120, 80))
    d = ImageDraw.Draw(l)
    cx, fl = 60, 72
    bob = 0
    if pose == "guard":
        bob = int(u * 8) % 2
    if pose == "win":
        bob = round(9 * abs(math.sin(u * 7)))
    top = fl - 42 - bob
    if pose == "puff":
        sway = round(math.sin(u * 7))
        low = KID.crop((0, 24, 25, 42))
        l.alpha_composite(low, (cx - 12, fl - 18))
        l.alpha_composite(KID.crop((0, 0, 25, 25)), (cx - 12 + 7, fl - 36 + sway))
        hx, hy = cx + 7, fl - 36 + sway
        arm(d, hx - 1, hy + 24, cx + 4, fl - 9)
        arm(d, hx + 3, hy + 24, cx + 9, fl - 9)
    else:
        l.alpha_composite(KID, (cx - 12, top))
        hx, hy = cx, top
        sx, sy = cx + 1, top + 24
        if pose == "guard":
            arm(d, sx, sy, sx + 10, sy - 5)
            arm(d, sx - 2, sy + 1, sx + 7, sy - 2)
        elif pose == "swing":
            q = -8 + 8 * u / 0.3 if u < 0.3 else 22 * (u - 0.3) / 0.25 if u < 0.55 else 22 * (1 - (u - 0.55) / 0.45)
            arm(d, sx - 2, sy + 1, sx + 5, sy)
            arm(d, sx, sy, sx + 4 + round(q), sy + (3 if u < 0.3 else -2))
        else:
            arm(d, sx - 4, sy, sx - 10, sy - 30)
            arm(d, sx + 2, sy, sx + 10, sy - 30)
    d.rectangle((hx + 1, hy + 10, hx + 11, hy + 17), fill="#f0f0f6", outline="#2e222f")      # the headset
    d.rectangle((hx - 9, hy + 12, hx, hy + 14), fill="#3a3550")
    if way < 0:
        l = l.transpose(Image.FLIP_LEFT_RIGHT)
    if pose == "puff":
        a = np.array(l).astype(float)
        a[..., :3] += (WALL - a[..., :3]) * 0.24
        l = Image.fromarray(a.astype("uint8"))
    f.alpha_composite(l, (round(x) - (60 if way > 0 else 59), FLOOR + 1 - 72))


GUARD, SWING, PUFF, STEP = 0.7, 0.45, 2.0, 9
BOX = GUARD + 3 * SWING
ROUND = BOX + PUFF
MID = X(192.55)


def state(t, phase=0):
    """Where she is in her round at t: (x, way, pose, u)."""
    t += phase
    n = int(t // ROUND)
    t -= n * ROUND
    way = -1 if n % 2 == 0 else 1
    x0 = MID - way * 1.5 * STEP
    if t < GUARD:
        return x0, way, "guard", t
    if t < BOX:
        k, q = divmod(t - GUARD, SWING)
        return x0 + way * STEP * (k + min(1, q / 0.2)), way, "swing", q / SWING
    return x0 + way * 3 * STEP, way, "puff", t - BOX


def one(f, t):
    kid(f, *state(t))
    go = BOX + 0.15
    x = X(188.3) + RUNW * min(t, 0.95)
    if t >= go:
        x = X(188.3) + RUNW * 0.95 + RUNW * (t - go)
    her(f, HER, *(("run", int(t * 14) % 8) if t < 0.95 or t >= go else ("stand", 0)), x)


HIT2 = GUARD + SWING * 1.4


def bowled(f, x, u, flip=False):
    j = min(12, 1 + int(u * 14))
    s = 1 if not flip else -1
    her(f, GAG, "jog-bowled", j, x - s * 40 * min(1, u / 0.5) * 0.9, 0, drop=1 if j < 4 else 5 if j > 6 else 3, flip=flip)


def two(f, t):
    kx = state(HIT2)[0]
    hx = kx - 44
    if t < HIT2:
        kid(f, *state(t))
        her(f, HER, "run", int(t * 14) % 8, hx + RUNW * (t - HIT2))
        return
    u = t - HIT2
    kid(f, kx, -1, "swing", min(0.99, 0.5 + u)) if u < 0.4 else kid(f, kx, -1, "win", u)
    bowled(f, hx, u)


def three(f, t):
    # (From aft: she runs by in the breather's last moment and stops; the next round is toward forward, at her back.)
    T0 = ROUND + BOX + 1.0
    st = lambda q: state(T0 + q)
    hit = PUFF - 1.0 + GUARD + SWING * 1.45
    hx = st(hit)[0] - 26
    if t < hit:
        kid(f, *st(t))
        x = hx if t > 1.0 else hx + RUNW * (1.0 - t)
        her(f, HER, *(("run", int(t * 14) % 8) if t < 1.0 else ("stand", 0)), x, flip=True)
        return
    u = t - hit
    k = st(hit)
    kid(f, k[0], -1, "swing", min(0.99, 0.5 + u)) if u < 0.4 else kid(f, k[0], -1, "win", u)
    if u < 0.5:
        her(f, GAG, "jog-shoved", 12 if u < 0.15 else 13 if u < 0.28 else 14, hx - 30 * u / 0.5, drop=0, flip=True)
    elif u < 0.65:
        her(f, GAG, "jog-shoved", 15, hx - 34, drop=0, flip=True)
    else:
        her(f, HER, "dazed-lie", 1 + int(u * 6) % 5, hx - 38, drop=2, flip=True)


def four(f, t):
    hx, thrown = X(189.9), 0.75
    hit = GUARD + SWING * 1.4
    k = state(hit)
    kid(f, *state(t))
    her(f, HER, "stand", 0, hx)
    a, b = (hx + 8, FLOOR - 44), (k[0] - 26, FLOOR - 22)
    if t < thrown:
        return
    if t < hit:
        q = (t - thrown) / (hit - thrown)
        p = (a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q - 20 * 4 * q * (1 - q))
    else:
        u = t - hit
        p = (b[0] - 190 * min(u, 1.6), min(FLOOR - 5, b[1] - 130 * u + 260 * u * u))
        if u > 0.75:
            p = (p[0], FLOOR - 5 - abs(14 * math.sin((u - 0.75) * 7)) * max(0, 1 - (u - 0.75)))
    f.alpha_composite(FRUIT, (max(0, round(p[0]) - 4), round(p[1]) - 4))


FONT = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 15)


def main():
    frames, keep = [], []
    for fn, secs, text, marks in (
            (one, ROUND + 0.6, "1. Three swings, then a breather: she slips by", (0.4, 1.0, BOX + 0.8, BOX + 1.6)),
            (two, HIT2 + 2.3, "2. Caught from the front: onto her bottom", (HIT2 - 0.3, HIT2 + 0.1, HIT2 + 0.3, HIT2 + 1.6)),
            (three, 5.0, "3. Caught from behind: flat on her face", (0.9, 1.9, 2.4, 4.0)),
            (four, 3.6, "4. A tangerine thrown at her: punched right back", (0.9, 1.35, 1.6, 2.2))):
        for i in range(int(secs * FPS)):
            t = i / FPS
            f = BASE.copy()
            fn(f, t)
            g = f.convert("RGB").resize((W * 2, 288), Image.NEAREST)
            c = Image.new("RGB", (W * 2, 312), "white")
            c.paste(g, (0, 24))
            ImageDraw.Draw(c).text((8, 3), text, fill="black", font=FONT)
            frames.append(c)
            if any(abs(t - m) < 0.0251 for m in marks) and (not keep or keep[-1][1] != round(t, 2)):
                keep.append((c, round(t, 2)))
        frames += [frames[-1]] * 8
    pal = Image.new("RGB", (W * 2, 312 * 3))
    for i, k in enumerate((20, 90, 200)):
        pal.paste(frames[k], (0, 312 * i))
    pal = pal.quantize(220)
    out = [f.quantize(palette=pal, dither=Image.Dither.NONE) for f in frames]
    out[0].save(HERE / "pt7-rough.gif", save_all=True, append_images=out[1:], duration=50, loop=0)
    sh = Image.new("RGB", (W * 2 + 8, 160 * ((len(keep) + 1) // 2)), "white")
    for i, (g, _) in enumerate(keep):
        sh.paste(g.resize((W, 156)), (i % 2 * (W + 8), i // 2 * 160))
    sh.save(HERE / "pt7-rough.png")
    print(len(frames), len(keep))


if __name__ == "__main__":
    main()
