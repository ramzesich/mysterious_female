"""Deck 7's play-test, 7: the VR girl's art (tools/build_vrgirl.py) in the room, on the rough's moments. Into pt7-vr.gif (2x, 50 ms), pt7-vr.png.

    python docs/part-11-round-3/deck7/pt7_vr.py"""
import math
import re
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

import pt7_rough as r
from pt7_rough import BASE, FLOOR, FONT, FPS, FRUIT, GAG, HER, HERE, ROOT, RUNW, W, WALL, X, her

ART = ROOT / "assets/source/people/vrgirl"
pic = lambda p: Image.open(ART / p).convert("RGBA")
STAND, FRONT = pic("stand.png"), pic("front.png")
C = {n: [pic(f"{n}/{i}.png") for i in range(len(list((ART / n).glob("*.png"))))] for n in ("walk", "swing", "puff", "win", "bite")}
FRUITS = {}

K = 0.68
# How far her planted foot has gone back by each frame of her walk and of her flurry (px of the source): she is moved on by as much, so
# that it stays where it is.
STEP = [0, 2, 5, 8, 10, 13, 16, 19, 22, 26, 30, 33]
CYCLE = 37
PUSH = [0, 0, 0, 1, 5, 6, 7, 8, 8, 9, 10, 10, 10, 10, 10.5, 12.5, 13]
WFPS, WALKS = 18, 36                                        # her walk's frames a second, and how many
HOP, MID = WALKS / WFPS, X(192.05)
# (frame, ms) of her flurry; a punch is out on 2, 3; 8, 9; behind her on 11 to 13.
FLURRY = [(1, 80), (2, 110), (3, 90), (4, 70), (5, 60), (6, 60), (7, 90), (8, 110), (9, 90), (10, 90), (11, 130), (12, 90), (13, 90), (14, 80), (15, 80), (16, 60)]
FLUR = sum(m for _, m in FLURRY) / 1000
PUFF = 2.2
ROUND = HOP + FLUR + PUFF
GO = WALKS // 12 * CYCLE * K
SPAN = GO + PUSH[16] * K


def flurry(t):
    a = 0
    for k, ms in FLURRY:
        if t * 1000 < a + ms:
            return k
        a += ms
    return 16


def at(k):
    a = 0
    for j, ms in FLURRY:
        if j == k:
            return a / 1000
        a += ms


def put(f, im, x, way, wash=0.0):
    b = im.getbbox()
    if way < 0:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    if wash:
        a = np.array(im).astype(float)
        a[..., :3] += (WALL - a[..., :3]) * wash
        im = Image.fromarray(a.astype("uint8"))
    f.alpha_composite(im, (round(x) - 38, FLOOR + 1 - b[3]))


def puff(t, left):
    """Down into it, panting, up again."""
    k = int(t * 10)
    if left < 0.2:
        return C["puff"][1]
    return C["puff"][k + 1] if k < 5 else C["puff"][6 + [0, 1, 2, 3, 4, 5, 6, 5, 4, 3, 2, 1][int((t - 0.5) * 8) % 12]]


def girl(f, t, n0=0):
    """Her round from t: draws her, and gives (x, way, what)."""
    n = int(t // ROUND) + n0
    t = t % ROUND
    way = -1 if n % 2 == 0 else 1
    x0 = MID - way * SPAN / 2
    if t < HOP:
        j = int(t * WFPS)
        x = x0 + way * (j // 12 * CYCLE + STEP[j % 12]) * K
        put(f, FRONT if t < 0.05 else C["walk"][j % 12], x, way)
        return x, way, "walk"
    x = x0 + way * GO
    if t < HOP + FLUR:
        k = flurry(t - HOP)
        x += way * PUSH[k] * K
        put(f, C["swing"][k], x, way)
        return x, way, k
    x += way * PUSH[16] * K
    u = t - HOP - FLUR
    put(f, puff(u, PUFF - u), x, way, 0.24)
    return x, way, "puff"


def cheer(f, x, way, u):
    im = C["win"][[3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14][int(u * 12) % 12]]
    b = im.getbbox()
    if way < 0:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    f.alpha_composite(im, (round(x) - 38, FLOOR + 1 - 64))


def one(f, t):
    girl(f, t)
    go = HOP + FLUR + 0.25
    stop = X(189.9)
    x = min(stop, X(187.6) + RUNW * t) if t < go else stop + RUNW * (t - go)
    run = x < stop if t < go else True
    her(f, HER, *(("run", int(t * 14) % 8) if run else ("stand", 0)), x)


def ko(f, g, u, back=False):
    x, way, _ = g
    k = 2 if u < 0.12 else 3 if u < 0.22 else 4
    put(f, C["swing"][k], x + way * PUSH[k] * K, way) if u < 0.35 else cheer(f, x + way * PUSH[4] * K, way, u - 0.35)


HIT = HOP + at(2) + 0.04


def two(f, t):
    s = Image.new("RGBA", f.size)
    g = girl(s, HIT)
    hx = g[0] - 41
    if t < HIT:
        girl(f, t)
        stop = X(189.8)
        her(f, HER, "run", int(t * 14) % 8, hx - RUNW * (HIT - t)) if HIT - t < 1.1 else her(f, HER, "stand", 0, hx - RUNW * 1.1)
        return
    u = t - HIT
    ko(f, g, u)
    down(f, hx, u)


def three(f, t):
    """She waits behind the girl's back, thinking it is safe: the third punch comes round behind."""
    hit = HOP + at(11) + 0.04
    s = Image.new("RGBA", f.size)
    g = girl(s, hit, 1)
    hx = g[0] - 30
    if t < hit:
        girl(f, t, 1)
        a = hx - RUNW * 0.9
        x = min(hx, a + RUNW * max(0, t - 2.0))
        her(f, HER, *(("run", int(t * 14) % 8) if a < x < hx else ("stand", 0)), x)
        return
    u = t - hit
    if u < 0.4:
        put(f, C["swing"][11 if u < 0.15 else 12 if u < 0.28 else 13], g[0], g[1])
    else:
        cheer(f, g[0], -g[1], u - 0.4)
    down(f, hx, u)


def four(f, t):
    hx, thrown = X(189.4), HOP - 0.4
    hit = HOP + at(2) + 0.03
    s = Image.new("RGBA", f.size)
    g = girl(s, hit)
    girl(f, t)
    her(f, HER, "stand", 0, hx)
    a, b = (hx + 8, FLOOR - 44), (g[0] - 34, FLOOR - 24)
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
    if p[0] > 2:
        f.alpha_composite(BITES[0], (round(p[0]) - BITES[0].width // 2, round(p[1]) - BITES[0].height // 2))


def fruits():
    """The game's own tangerine, whole and bitten (src/textures.js)."""
    js = (ROOT / "src/textures.js").read_text(encoding="utf8")
    pal = dict(re.findall(r"(\w): '(#[0-9a-fA-F]{6})'", js[js.index("const FRUIT_PALETTE"):js.index("const FRUIT = {")]))
    out = []
    body = js[js.index("const FRUIT = {"):]
    for key in ("    tangerine: [", "'tangerine-bit1': [", "'tangerine-bit2': ["):
        at_ = body.index(key) + len(key)
        rows = re.findall("'([^']*)'", body[at_:body.index("]", at_)])
        im = Image.new("RGBA", (max(map(len, rows)), len(rows)))
        for y, r_ in enumerate(rows):
            for x, ch in enumerate(r_):
                if ch in pal:
                    im.putpixel((x, y), tuple(int(pal[ch][i:i + 2], 16) for i in (1, 3, 5)) + (255,))
        out.append(im)
    return out


BITES = fruits()
len_toss = 8
FISTS = [(9, 25), (9, 28), (8, 29), (8, 29), (9, 29), (10, 28), (10, 26), (9, 25)]


def washed(im, k):
    a = np.array(im).astype(float)
    a[..., :3] += (WALL - a[..., :3]) * k
    return Image.fromarray(a.astype("uint8"))


TOSS = 0.5                              # her throw begins; the fruit leaves her hand a quarter of a second on (THROW in src/config.js)


def five(f, t):
    """As the game has it: thrown straight at her, caught as it comes in her reach, up into her hand in a quarter of a second, eaten."""
    x, way = MID, -1
    hx = X(189.9)
    u = t - TOSS
    her(f, HER, *(("toss", min(len_toss - 1, int(u * 16))) if 0 <= u < 0.44 else ("stand", 0)), hx)
    off, got = TOSS + 0.25, TOSS + 0.25 + (x - 12 - hx - 18) / 240
    def fly(q):
        return hx + 18 + 240 * q, FLOOR - 32 - 60 * q + 450 * q * q
    if t < got:
        put(f, puff(t + 0.6, 9), x, way, 0.24)
        if t >= off:
            p = fly(t - off)
            f.alpha_composite(BITES[0], (round(p[0]) - 5, round(p[1]) - 6))
        return
    v = t - got - 0.26
    if v < 0:
        put(f, C["bite"][0], x, way, 0.14)
        q = math.sin((v + 0.26) / 0.26 * math.pi / 2)
        a, b = fly(got - off), (x - FISTS[0][0], FLOOR + 1 - FISTS[0][1])
        f.alpha_composite(BITES[0], (round(a[0] + (b[0] - a[0]) * q) - 5, round(a[1] + (b[1] - a[1]) * q) - 5))
        return
    j = int(v * 6)
    k, n = j % 8, j // 8
    if n > 2:
        put(f, puff(v - 4 + 0.6, 9), x, way, 0.24)
        return
    put(f, C["bite"][k], x, way, 0.14)
    n += k >= 5
    if n < 3:
        im = washed(BITES[n].transpose(Image.FLIP_LEFT_RIGHT), 0.14)
        f.alpha_composite(im, (round(x) - FISTS[k][0] - im.width // 2, FLOOR + 1 - FISTS[k][1] - im.height // 2))


def down(f, x, u, s=1):
    """Punched: up off her feet, down on her bottom; then dazed, butterflies over her head (x: where she stood; s: 1 falling toward forward)."""
    # (The jogger's throw to its landing, its frame 7, her hands in her lap; then the funnel stairway's last scene, the same lap, her
    # head swaying, the butterflies: the user's HV.)
    if u < 7 / 14:
        r.bowled(f, x, u, flip=s < 0)
        return
    c = GAG("stairs-dazed", int((u - 0.5) / 0.11) % 8)
    if s < 0:
        c = c.transpose(Image.FLIP_LEFT_RIGHT)
    f.alpha_composite(c, (round(x - s * 39) - 64, FLOOR - 100 + 1))


def main():
    frames, keep = [], []
    for fn, secs, text, marks in (
            (one, ROUND + 0.4, "1. Her round; Bumbusik slips by in the breather", (0.6, HOP + at(2) + 0.02, HOP + at(8) + 0.03, HOP + at(11) + 0.05, HOP + FLUR + 0.9, HOP + FLUR + 1.4)),
            (two, HIT + 3.0, "2. Caught from the front", (HIT + 0.02, HIT + 0.5, HIT + 0.6, HIT + 2.0)),
            (three, HOP + at(11) + 3.0, "3. Behind her is no safer: the third punch swings round", (2.2, HOP + at(8), HOP + at(11) + 0.08, HOP + at(11) + 1.8)),
            (four, HOP + 2.0, "4. A tangerine thrown while she boxes: punched right back", (HOP - 0.2, HOP + at(2) + 0.1)),
            (five, 5.9, "5. And in the breather: eaten", (0.85, 1.05, 1.2, 1.8, 2.6, 4.0))):
        marks = [round(m * FPS) for m in marks]
        for i in range(int(secs * FPS)):
            f = BASE.copy()
            fn(f, i / FPS)
            c = Image.new("RGB", (W * 2, 312), "white")
            c.paste(f.convert("RGB").resize((W * 2, 288), Image.NEAREST), (0, 24))
            ImageDraw.Draw(c).text((8, 3), text, fill="black", font=FONT)
            frames.append(c)
            if i in marks:
                keep.append(c)
        frames += [frames[-1]] * 8
    pal = Image.new("RGB", (W * 2, 312 * 3))
    for i, k in enumerate((20, 120, 220)):
        pal.paste(frames[k], (0, 312 * i))
    pal = pal.quantize(250)
    out = [f.quantize(palette=pal, dither=Image.Dither.NONE) for f in frames]
    out[0].save(HERE / "pt7-vr.gif", save_all=True, append_images=out[1:], duration=50, loop=0)
    sh = Image.new("RGB", (660 * 2 + 10, 216 * ((len(keep) + 1) // 2)), "white")
    for i, g in enumerate(keep):
        c = g.crop((300, 24 + 120, 960, 312)) if i else g.crop((300, 144, 960, 312))
        sh.paste(c, (i % 2 * 670, i // 2 * 180))
    sh.crop((0, 0, sh.width, 180 * ((len(keep) + 1) // 2))).save(HERE / "pt7-vr.png")
    print(len(frames), len(keep), "a round", round(ROUND, 2), "span", SPAN, MID)


if __name__ == "__main__":
    main()
