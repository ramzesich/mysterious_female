"""Row 50, the angry poker player with his real clips and her groping (2026-12-07), over the casino at the game's offsets:
the rough's three runs. Into r50-preview.gif (2x, 50 ms a frame), r50-preview.png (moments, 2x).

    python docs/part-11-round-3/deck7/r50_preview.py"""
import json
import math
import random
import sys

from PIL import Image

import r50_rough as r

sys.path.insert(0, str(r.ROOT / "tools"))
from palettize import blouse_grey, palettize  # noqa: E402

C, FLOOR, FPS = r.C, r.FLOOR, r.FPS
RAW = r.ROOT / "assets/source/people/cowboy-raw"
own = lambda p: Image.open(p).convert("RGBA")  # noqa: E731  (the cowboy in his own colours: on the palette his hat went mint, r50-colours.png)
load = lambda p: palettize(own(p))  # noqa: E731
CLIP = {c: [own(RAW / f"done/{c}/{i}.png") for i in range(len(list((RAW / f"done/{c}").glob("*.png"))))]
        for c in ("boil", "slam", "turn", "low", "high", "sigh")}
BACK, SIDE = own(RAW / "in/back.png"), own(RAW / "in/stand.png")
# The wind-up's hold, the frame the card leaves in, where the fist is in each winding frame and as it opens (96 px canvas).
THROW = {"low": dict(hold=(2, 3), go=5, fist=[(39, 69), (31, 67), (28, 65), (28, 64), (56, 77)], out=(66, 72), grip=(-3, 3)),
         "high": dict(hold=(1, 2), go=4, fist=[(50, 51), (26, 29), (22, 32), (18, 34)], out=(76, 41), grip=(-2, -4))}
HERF = r.ROOT / "assets/source/her-mishaps/card-face"
TRY = "b"


def grope(name):
    n = len(list((HERF / f"done-{name}").glob("*.png")))
    return [blouse_grey(load(HERF / f"done-{name}/{i}.png")) for i in range(n)], json.loads((HERF / f"done-{name}/card.json").read_text())


# The cards: drawn by rule, 7 x 9 in a dark outline; the face (a red or a black pip), the back (blue), three widths.
INK, WHITE, RED, BLUE, PALE = (46, 34, 47, 255), (255, 255, 255, 255), (174, 35, 52, 255), (77, 155, 230, 255), (143, 211, 255, 255)
PIPS = {"diamond": ["..#..", ".###.", "..#.."], "spade": ["..#..", ".###.", "..#.."]}


def card_pic(side, w, pip=RED):
    im = Image.new("RGBA", (w + 2, 11), INK)
    for y in range(1, 10):
        for x in range(1, w + 1):
            im.putpixel((x, y), WHITE if side == "face" else BLUE)
    for x, y in ((0, 0), (w + 1, 0), (0, 10), (w + 1, 10)):
        im.putpixel((x, y), (0, 0, 0, 0))
    m = (w + 1) // 2
    if side == "face":
        if w == 7:
            for dx, dy in ((0, -2), (-1, -1), (0, -1), (1, -1), (-1, 0), (0, 0), (1, 0), (0, 1)):
                im.putpixel((m + dx, 5 + dy), pip)
            im.putpixel((1, 1), pip)
            im.putpixel((7, 9), pip)
        elif w == 5:
            for dy in (-1, 0, 1):
                im.putpixel((m, 5 + dy), pip)
    elif w >= 5:
        for y in range(2, 9, 2):
            for x in range(2, w, 2):
                im.putpixel((x + (y // 2) % 2 - (1 if x + (y // 2) % 2 > w - 1 else 0), y), PALE)
    return im


WIDTHS = [("face", 7), ("face", 5), ("face", 2), ("back", 2), ("back", 5), ("back", 7), ("back", 5), ("back", 2), ("face", 2), ("face", 5)]
PICS = {p: [card_pic(s, w, c) for s, w in WIDTHS] for p, c in (("red", RED), ("black", INK))}


def card(f, x, y, k=0, pip="red"):
    im = PICS[pip][k % len(WIDTHS)]
    f.alpha_composite(im, (round(x - im.width / 2), round(y - 5.5)))


def lying(f, x, y, face):
    im = Image.new("RGBA", (9, 2), INK)
    for i in range(1, 8):
        im.putpixel((i, 0), WHITE if face else BLUE)
    f.alpha_composite(im, (round(x - 4), round(y - 1)))


def put(f, im, flip=False):
    f.alpha_composite(im.transpose(Image.FLIP_LEFT_RIGHT) if flip else im, (C - 48, FLOOR - 91 + 1))


SLAM_FPS, BOIL, TURN = 14, 0.8, 0.21
SLAM = 12 / SLAM_FPS
OUT = 3 / SLAM_FPS                   # (into the slam: his fists come down, the cards go up)


def him(f, t, plan, boil):
    """boil: when he begins to shake; plan: [(wind from, let go, kind)]."""
    u = t - boil
    if u < 0:
        return put(f, BACK)
    if u < BOIL:
        put(f, CLIP["boil"][min(5, int(u * 12)) if u < 0.5 else 2 + int(u * 16) % 3].copy())
        d = r.ImageDraw.Draw(f)
        for i, dx in enumerate((-10, 10)):              # (steam from under his hat)
            q = (u * 2.5 + i * 0.5) % 1
            if u > 0.15:
                rr = 1 + round(2 * q)
                x, y = C + dx + round(dx * 0.8 * q), FLOOR - 54 - round(12 * q)
                d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=(199, 220, 208))
        return
    u -= BOIL
    if u < SLAM:
        return put(f, CLIP["slam"][min(11, int(u * SLAM_FPS))])
    u -= SLAM
    if not plan:
        return put(f, CLIP["sigh"][min(7, int(u * 8))] if u < 1 else BACK)
    if u < TURN:
        return put(f, CLIP["turn"][min(2, int(u * 14))], True)
    for w0, go, kind in plan:
        T, c = THROW[kind], CLIP[kind]
        if w0 <= t < go:
            k = int((t - w0) * 12)
            last = T["go"] - 1
            if t > go - 0.06 and kind == "low":
                i = last
            elif k <= T["hold"][0]:
                i = k
            else:
                i = T["hold"][int((t - w0) * 8) % 2]
            fx, fy = T["fist"][min(i, len(T["fist"]) - 1)]
            card(f, C + 47 - fx - T["grip"][0], FLOOR - 90 + fy + T["grip"][1], 0)
            return put(f, c[i], True)
        if go <= t < go + (len(c) - T["go"]) / 12:
            return put(f, c[min(len(c) - 1, T["go"] + int((t - go) * 12))], True)
    end = plan[-1][1] + 0.42
    if t < end:
        return put(f, SIDE, True)
    if t < end + TURN:
        return put(f, CLIP["turn"][2 - min(2, int((t - end) * 14))], True)
    v = t - end - TURN
    return put(f, CLIP["sigh"][min(7, int(v * 8))] if v < 1 else BACK)


random.seed(4)
SPRAY = [((i - 6) * 17 + random.uniform(-6, 6), random.uniform(100, 250), random.choice(("red", "black")), random.randrange(10), random.uniform(0.8, 1.3))
         for i in range(13)]
G, TAB = 420, 34


def spot(n, u):
    vx, vy, *_ = SPRAY[n]
    T = (vy + math.sqrt(vy * vy + 2 * G * TAB)) / G
    u = min(u, T)
    return C + vx * u, TAB + vy * u - G * u * u / 2, u >= T


def spray(f, t, at, skip=None, behind=None):
    u = t - at
    if u < 0:
        return
    for n, (vx, vy, pip, k, q) in enumerate(SPRAY):
        if n == skip:
            continue
        x, h, down = spot(n, u)
        if down:
            if u < 4.6:
                lying(f, x, FLOOR + 1 + n % 2, n % 2)
        else:
            card(f, x, FLOOR - h, k + int(u * 18 * q), pip)


def flying(f, t, plan, gone=None):
    for i, (w0, go, kind) in enumerate(plan):
        u = t - go
        if u < 0 or gone == i:
            continue
        ox, oy = THROW[kind]["out"]
        y0, y1 = FLOOR - 90 + oy, FLOOR - (13 if kind == "low" else 76)
        k = min(1, u / 0.25)
        card(f, C + 47 - ox - r.V * u, y0 + (y1 - y0) * k, int(u * 22), "red" if i % 2 == 0 else "black")


def stuck(f, u, x, h0, low):
    up, land = max(0, h0 - 450 * u * u), math.sqrt(h0 / 450)
    if up > 0:
        hx, hy = r.her(f, "fall", 0, x, up)
        return card(f, hx + 2, hy)
    s = u - land
    fr, at = grope_frames
    k = int(s * 11)
    n = len(fr) - 1
    i = min(k, n)
    slide = round(max(0, 1 - u / 0.15) * max(0, low - 18))
    ox = round(x) - 48
    if s < n / 11 + 1.0:
        f.alpha_composite(fr[i], (ox, FLOOR - 91 + 1))
        return card(f, ox + at[i][0] + 0.5, FLOOR - 90 + at[i][1] + 0.5 + slide)
    q = (s - n / 11 - 1.0) / 0.55
    r.her(f, "dazed-sit-plain", 1, x, 0)
    fx, fy = ox + at[-1][0], FLOOR - 90 + at[-1][1]
    if q < 1:
        card(f, fx + 14 * q + 3 * math.sin(q * 9), fy + (FLOOR - 4 - fy) * q, int(q * 9))
    else:
        lying(f, fx + 14, FLOOR + 1, True)


grope_frames = grope(TRY)
# The outburst's hit (the user: "she should be thrown to the floor right away"): the built throw, jog-bowled, the card on her
# face; from behind her the built trip and fall, with no card.
GJ, GS = json.loads((r.SPR / "gags.json").read_text(encoding="utf8")), Image.open(r.SPR / "gags.png").convert("RGBA")
BOWL = []
for _i in GJ["anims"]["jog-bowled"]:
    _c = GS.width // 128
    BOWL.append(GS.crop((_i % _c * 128, _i // _c * 128, _i % _c * 128 + 128, _i // _c * 128 + 128)))
BHEAD = r.HEADS["gags"]["jog-bowled"]


def thrown(f, u, x):
    k = int(u * 14)
    i = min(k + 1, len(BOWL) - 1)
    ox, oy = round(x) - 85, FLOOR - 121 + 1 + (1 if i > 8 else 0)
    f.alpha_composite(BOWL[i], (ox, oy))
    hx, hy = ox + BHEAD[i][0] + 2, oy + BHEAD[i][1]
    q = (u - 2.0) / 0.55
    if q < 0:
        card(f, hx, hy)
    elif q < 1:
        card(f, hx + 14 * q + 3 * math.sin(q * 9), hy + (FLOOR - 4 - hy) * q, int(q * 9))
    else:
        lying(f, hx + 14, FLOOR + 1, True)


def tripped(f, u, x):
    r.her(f, "tripfall", min(6, int(u * 12)), x, 0)


def first(t):
    plan = [(-0.1, 0.571, "low"), (1.15, 1.77, "high")]
    boil = -0.1 - TURN - SLAM - BOIL
    f = r.BG.copy()
    him(f, t, plan, boil)
    spray(f, t, boil + BOIL + OUT)
    r.run(f, t, 1.07)
    flying(f, t, plan)
    return f


def second(t):
    plan = [(-0.1, 0.571, "high")]
    boil = -0.1 - TURN - SLAM - BOIL
    f = r.BG.copy()
    him(f, t, plan, boil)
    spray(f, t, boil + BOIL + OUT)
    if t < r.HIT:
        r.run(f, t, 0.98)
        flying(f, t, plan)
    else:
        stuck(f, t - r.HIT, r.START + r.RUN * r.HIT, r.hop(r.HIT, 0.98), 0)
    return f


def caught():
    u = 0
    while u < 2:
        for n in range(len(SPRAY)):
            x, h, down = spot(n, u)
            if not down and abs(x - r.NEAR) < 8 and 2 < h < 57:
                return n, u, h
        u += 1 / 60


def third(t):
    f = r.BG.copy()
    boil = 0.3
    burst = boil + BOIL + OUT
    n, u, h = caught()
    him(f, t, [], boil)
    hit = burst + u
    spray(f, t, burst, n if t >= hit else None)
    if t < hit:
        r.her(f, "run" if t < 0.5 else "stand", int(t * 14) % 8 if t < 0.5 else 0, r.NEAR - max(0, 0.5 - t) * r.RUN, 0)
    else:
        thrown(f, t - hit, r.NEAR)
    return f


def fourth(t):
    """Beside him on his other side, running off: the outburst reaches her from behind."""
    f = r.BG.copy()
    boil, n = 0.0, 12
    burst = boil + BOIL + OUT
    him(f, t, [], boil)
    x = lambda t: C - 20 + r.RUN * (t - 0.95)  # noqa: E731
    hit = next(burst + u / 60 for u in range(120) if not spot(n, u / 60)[2] and abs(spot(n, u / 60)[0] - x(burst + u / 60)) < 8
               and 2 < spot(n, u / 60)[1] < 57)
    spray(f, t, burst, n if t >= hit else None)
    if t < hit:
        r.her(f, "run", int((t + 9) * 14) % 8, x(t), 0)
    else:
        tripped(f, t - hit, x(hit))
    return f


def main():
    fr, marks = [], {}
    for name, fn, a, b in (("a", first, -2.6, 3.3), ("b", second, -2.2, 5.6), ("c", third, 0, 4.6), ("d", fourth, 0, 3.0)):
        for i in range(int((b - a) * FPS)):
            t = a + i / FPS
            fr.append(fn(t))
            marks[(name, round(t, 2))] = len(fr) - 1
    big = [f.convert("RGB").resize((960, 288), Image.NEAREST) for f in fr]
    k = marks[("c", 0)]
    big[k].save(r.HERE / "r50-burst.gif", save_all=True, append_images=big[k + 1:], duration=50, loop=0)
    big[0].save(r.HERE / "r50-preview.gif", save_all=True, append_images=big[1:], duration=50, loop=0)
    picks = [("a", -1.5), ("a", -0.5), ("a", 0.45), ("a", 0.6), ("a", 1.6), ("a", 1.8), ("a", 2.5), ("b", 2.3), ("b", 3.9), ("c", 1.75)]
    import os
    if os.environ.get("THIRD"):
        picks = [("c", 1.9), ("c", 2.0), ("c", 2.1), ("c", 2.2), ("c", 2.4), ("c", 3.0), ("c", 4.4), ("d", 1.2), ("d", 1.4), ("d", 1.9)]
    sh = Image.new("RGB", (2 * 806, 5 * 252), (255, 255, 255))
    for i, p in enumerate(picks):
        sh.paste(fr[marks[p]].convert("RGB").crop((80, 20, 480, 144)).resize((800, 248), Image.NEAREST), (i % 2 * 806, i // 2 * 252))
    sh.save(r.HERE / ("r50-third.png" if os.environ.get("THIRD") else "r50-preview.png"))
    print(len(fr), caught())


if __name__ == "__main__":
    main()
