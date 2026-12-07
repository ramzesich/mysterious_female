"""Deck 7's play-test, 4: GT, the bulge under the carpet, a moving rough, no generations. The fitter is his standing picture
slid along; the bulge is drawn in the floor's own colours. 1: his round, Bumbusik hopping the bulge. 2: it pops under her standing.
3: it pops under her running. Into pt4-rough.gif (2x, 50 ms) and pt4-rough.png.

    python docs/part-11-round-3/deck7/pt4_rough.py"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SPR = ROOT / "assets/sprites"
A, B, FLOOR, FPS, W = 85.0, 96.0, 136, 20, 480


def grab():
    """The walk without the fitter, his roll and her, and what is drawn in front of her (the glass rail) as its exact
    share: the same view with a white and a black board at her depth. Kept in pt4-base.png, pt4-white.png, pt4-black.png."""
    if (HERE / "pt4-black.png").exists():
        return
    sys.path.insert(0, str(ROOT / "tools"))
    import playtest as pt
    import walk
    from playtest import D7, exact_x as X
    S = "window.__ship"
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play&stay&at=lobby7", start=None)
        b.teleport(X(90), D7)
        pt.wait(1.0)
        b.eval(f"(() => {{ const w = {S}.world; for (const p of w.people.list ?? w.people.people ?? []) if (p.id === 'blk_fitter') p.sprite.setAlpha(0); }})()")
        print(b.eval(f"Object.keys({S}.world.people).join()"))
        x0 = int(X(A))
        out = {k: Image.new("RGB", (int(X(B)) - x0, 144)) for k in ("base", "white", "black")}
        for lo, hi in ((85, 90.5), (90.5, 96)):
            b.eval(f"(() => {{ const c = {S}.cameras.main; c.stopFollow(); c.centerOn({X((lo + hi) / 2)}, {D7 - 60}); }})()")
            b.advance(0.4, draw=False)
            for k in out:
                if k == "white":
                    b.eval(f"window.__bd = {S}.add.rectangle({X((lo + hi) / 2)}, {D7 - 60}, 700, 400, 0xffffff).setDepth({S}.player.depth); {S}.worldLayer.add(window.__bd)")
                if k == "black":
                    b.eval("window.__bd.setFillStyle(0x000000)")
                b.eval(f"{S}.player.setAlpha(0); {S}.children && 0; (function f(l) {{ for (const o of l) {{ if (o.list) f(o.list); const n = o.frame?.name; if (n === 'carpet-end' || o.texture?.key === 'people' && Math.abs(o.x - {X(87.9)}) < 8) o.setAlpha(0); }} }})({S}.children.list)")
                img = walk.snap(b)
                v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
                a, e = int(X(lo)), int(X(hi))
                out[k].paste(img.crop((int(a - v[0]), int(D7 - 136 - v[1]), int(e - v[0]), int(D7 + 8 - v[1]))), (a - x0, 0))
            b.eval("window.__bd.destroy()")
        for k in out:
            out[k].save(HERE / f"pt4-{k}.png")
    finally:
        b.close()


grab()
BASE = Image.open(HERE / "pt4-base.png").convert("RGB")
WH, BL = (np.asarray(Image.open(HERE / f"pt4-{k}.png").convert("RGB")).astype(float) for k in ("white", "black"))
THRU = (WH - BL) / 255


def over(layer):
    """A layer at her depth over the walk, seen through the rail's glass."""
    l = np.asarray(layer).astype(float)
    m = l[..., 3:] > 127
    return Image.fromarray(np.where(m, l[..., :3] * THRU + BL, np.asarray(BASE)).clip(0, 255).astype("uint8"))


def X(m):
    return (m - A) * 48


def load(f, c, cols=None):
    d = json.loads((SPR / f"{f}.json").read_text(encoding="utf8"))
    im = Image.open(SPR / f"{f}.png").convert("RGBA")
    n = cols or im.width // c
    an = d.get("anims") or d["clips"]
    return lambda k, j: im.crop((an[k][j] % n * c, an[k][j] // n * c, an[k][j] % n * c + c, an[k][j] // n * c + c))


HER, GAG = load("her", 84, 48), load("gags", 128)
NRUN = 8
GFLOOR = json.loads((SPR / "gags.json").read_text(encoding="utf8"))["floor"]
FIT = Image.open(ROOT / "assets/source/people/fitter/stand.png").convert("RGBA").crop((10, 1, 51, 63))
FRONT = Image.open(ROOT / "assets/source/people/fitter/front.png").convert("RGBA").crop((10, 1, 52, 62))
EDGE, BODY, DOT, LOW = (87, 104, 149, 255), (72, 74, 119, 255), (143, 211, 255, 255), (50, 51, 83, 255)


def bulge(f, x, h, w=50):
    """The carpet pushed up: h px at its top, w wide, its own edge, dots and shade along the rise."""
    if h < 0.6:
        return
    d = f.load()
    for i in range(-w // 2, w // 2 + 1):
        u = h * (0.5 + 0.5 * math.cos(math.pi * 2 * i / w))
        top = FLOOR - round(u)
        cx = round(x) + i
        if not 0 <= cx < f.width or top >= FLOOR:
            continue
        for y in range(top, FLOOR + 3):
            k = y - top
            c = EDGE if k == 0 else BODY
            if k in (1, 6, 11) and (cx + (k // 5) * 3) % 6 < 2:
                c = DOT
            if k > 1 and i > w * 0.2:
                c = LOW if c == BODY else c
            d[cx, y] = c


def fitter(f, x, way, up=0, front=False, bob=0):
    im = FRONT if front else FIT if way > 0 else FIT.transpose(Image.FLIP_LEFT_RIGHT)
    f.alpha_composite(im, (round(x) - im.width // 2, FLOOR + 1 - im.height - round(up) - bob))


def her(f, src, clip, k, x, up=0, drop=1, flip=False, n=None):
    c = src(clip, k)
    if flip:
        c = c.transpose(Image.FLIP_LEFT_RIGHT)
    s = c.width
    foot = GFLOOR if s == 128 else s
    f.paste(c, (round(x) - s // 2, round(FLOOR - foot + drop - up)), c)


def blank():
    return Image.new("RGBA", BASE.size, (0, 0, 0, 0))


def pop(u):
    """A bulge's height u s after it begins to rise: up past its height and back, a wobble."""
    if u < 0:
        return 0
    return 14 * (1 - math.exp(-u * 16) * math.cos(u * 26))


RIPPLE, TREMBLE, WALK, RUN = 260, 0.4, 72, 140


class Bulge:
    """Where it is: popped at `x` from `t0`, squashed at `t1`, a ripple of 4 px to `to`, a tremble, and up."""

    def __init__(self, steps):
        self.steps = steps               # [(x, from, squashed at)]

    def draw(self, f, t):
        for i, (x, t0, t1) in enumerate(self.steps):
            if t0 <= t < t1:
                bulge(f, x, pop(t - t0))
            nxt = self.steps[i + 1] if i + 1 < len(self.steps) else None
            if t1 <= t < t1 + 0.1:
                bulge(f, x, 14 * (1 - (t - t1) / 0.1))
            if nxt and t1 <= t < nxt[1]:
                go = abs(nxt[0] - x) / RIPPLE
                q = min(1, (t - t1) / go)
                bulge(f, x + (nxt[0] - x) * q, 4 if q < 1 else 3 + (int(t * 20) % 2) * 2, 30)


def when(x, t1, to):
    return t1 + abs(to - x) / RIPPLE + TREMBLE


def jump(f, x, way, t, t1, frm):
    """His jump: he gathers, up and forward from `frm` to the bulge's `x`, both feet down on it at t1."""
    T = 0.55
    q = (t - (t1 - T)) / T
    fitter(f, frm + (x - frm) * q, way, 22 * 4 * q * (1 - q))


def one(t):
    """Two rounds: he jumps on it, it runs along and pops up elsewhere; he follows; then Bumbusik comes and hops it."""
    f = blank()
    p = [X(87.4), X(89.6), X(92.6)]
    s1 = 1.1
    u2 = when(p[0], s1, p[1])
    at2 = p[1] - 34
    w2 = s1 + 0.9 + (at2 - p[0]) / WALK
    s2 = w2 + 0.8
    u3 = when(p[1], s2, p[2])
    Bulge([(p[0], -1, s1), (p[1], u2, s2), (p[2], u3, 99)]).draw(f, t)
    if t < s1 - 0.55:
        fitter(f, p[0] - 34, 1)
    elif t < s1:
        jump(f, p[0], 1, t, s1, p[0] - 34)
    elif t < s1 + 0.9:
        fitter(f, p[0], 1, front=True)
    elif t < w2:
        fitter(f, p[0] + WALK * (t - s1 - 0.9), 1, bob=int(t * 8) % 2)
    elif t < s2 - 0.55:
        fitter(f, at2, 1)
    elif t < s2:
        jump(f, p[1], 1, t, s2, at2)
    else:
        fitter(f, p[1], 1, front=True) if t < s2 + 0.9 else fitter(f, p[1], 1)
    end, go = X(91.1), u3 + 0.1
    hx = max(end, X(95.6) - RUN * max(0, t - go))
    q = (p[2] + 48 - hx) / 96
    if 0 < q < 1:
        up = 65 * 4 * q * (1 - q)
        her(f, HER, "rise" if q < 0.4 else "apex" if q < 0.6 else "fall", 0, hx, up, flip=True)
    elif t < go or hx == end:
        her(f, HER, "stand", 0, hx, flip=True)
    else:
        her(f, HER, "run", int(t * 14) % NRUN, hx, flip=True)
    return f, X(91.2)


POP = 1.6


def two(t):
    """Under her standing: the ripple comes to her feet, trembles; up she goes, and down on her bottom."""
    f = blank()
    hx = X(91.2)
    start = X(87.6)
    s = POP - TREMBLE - (hx - start) / RIPPLE
    Bulge([(start, -1, s), (hx, POP, 99)]).draw(f, t) if t < POP else None
    u = t - POP
    if t < s:
        jump(f, start, 1, t, s, start - 34) if t > s - 0.55 else fitter(f, start - 34, 1)
    else:
        fitter(f, start, 1, front=u > 0.5 or t < s + 0.4)
    if u < 0:
        her(f, HER, "stand", 0, hx)
        return f, hx
    AIR = 0.62
    bulge(f, hx, pop(u))
    if u < AIR:
        q = u / AIR
        j = 1 + min(6, int(q * 7))
        x = hx - 21 - 13 * q
        # (feet, then bottom: the clip's own place in its cell, its lift added)
        up = 40 * 4 * q * (1 - q) + 8 * (1 - q)
        her(f, GAG, "jog-bowled", j, x, up, drop=1 + 4 * q)
    else:
        v = u - AIR
        j = min(12, 8 + int(v * 12))
        x = hx - 34
        if v < 0.6:
            her(f, GAG, "jog-bowled", j, x, 5 * max(0, math.sin(v * 14)) if v < 0.22 else 0, drop=5)
        else:
            her(f, GAG, "jog-bowled", 12, x, drop=5)
    return f, hx


def three(t):
    """Under her running: it pops at her feet, she goes over it, forward, and lies flat."""
    f = blank()
    hit = X(91.4)
    start = X(94.2)
    s = POP - TREMBLE - (start - hit) / RIPPLE
    hx = hit + RUN * min(t - POP, 0)
    if t < POP:
        Bulge([(start, -1, s), (hit, POP, 99)]).draw(f, t)
    if t < s:
        jump(f, start, -1, t, s, start + 34) if t > s - 0.55 else fitter(f, start + 34, -1)
    else:
        fitter(f, start, -1, front=s + 0.4 > t)
    u = t - POP
    if u < 0:
        her(f, HER, "run", int(t * 14) % NRUN, hx)
        return f, hx
    bulge(f, hit, pop(u))
    AIR = 0.45
    if u < AIR:
        q = u / AIR
        x = hit + 62 * q
        up = 26 * 4 * q * (1 - q) + 10 * (1 - q)
        if q < 0.45:
            her(f, HER, "tripfall", 0 if q < 0.2 else 1, x, up)
        else:
            her(f, GAG, "jog-shoved", 14, x, up, drop=0)
    elif u < AIR + 0.15:
        her(f, GAG, "jog-shoved", 15, hit + 66, drop=0)
    else:
        her(f, HER, "dazed-lie", 1 + int((u) * 6) % 5, hit + 70, drop=2)
    return f, hx


def main():
    frames, keep = [], []
    for fn, secs, marks in ((one, 7.4, (0.3, 0.8, 1.6, 2.2, 3.9, 4.6, 5.4, 6.0, 6.3, 7.0)), (two, POP + 2.6, (POP - 0.2, POP + 0.1, POP + 0.4, POP + 2)),
                            (three, POP + 2.6, (POP - 0.3, POP + 0.1, POP + 0.35, POP + 2))):
        cam = None
        for i in range(int(secs * FPS)):
            t = i / FPS
            f, x = fn(t)
            c = min(max(x - 240, 0), BASE.width - W)
            cam = c if cam is None else cam + (c - cam) * 0.15
            g = over(f).crop((round(cam), 0, round(cam) + W, 144))
            frames.append(g.resize((W * 2, 288), Image.NEAREST))
            if any(abs(t - m) < 0.024 for m in marks):
                keep.append(g)
        frames += [frames[-1]] * 8
    both = Image.new("RGB", (W * 2, 288 * 2))
    both.paste(frames[30], (0, 0))
    both.paste(frames[-10], (0, 288))
    pal = both.quantize(220)
    out = [f.quantize(palette=pal, dither=Image.Dither.NONE) for f in frames]
    out[0].save(HERE / "pt4-rough.gif", save_all=True, append_images=out[1:], duration=50, loop=0)
    sh = Image.new("RGB", (W * 2 + 8, 148 * ((len(keep) + 1) // 2)), (255, 255, 255))
    for i, g in enumerate(keep):
        sh.paste(g, (i % 2 * (W + 8), i // 2 * 148))
    sh.resize((sh.width * 2, sh.height * 2), Image.NEAREST).save(HERE / "pt4-rough.png")
    print(len(frames), len(keep), sh.size)


if __name__ == "__main__":
    main()
