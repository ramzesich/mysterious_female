"""Row 50, the angry poker player (FY, the user, 2026-12-07: "Let's try FY"), a moving rough: no generations. The cowboy at
the card table (his stills, an arm by rule), his cards by rule; she runs at him from forward. Twice: a low card she hops and
a high one over her head, then by him while he sulks; then a jump at a high card, which sticks to her face; then, beside
him as he boils over, one of the outburst's own cards (the user: "all of the flying cards are harmful"). Into
r50-rough.gif (2x, 50 ms a frame) and r50-rough.png (eight moments).

    python docs/part-11-round-3/deck7/r50_rough.py"""
import json
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SPR = ROOT / "assets/sprites"
BG = Image.open(HERE / "r50-bg.png").convert("RGBA").crop((0, 0, 480, 144))
FLOOR, C = 136, 355                  # the floor's line; his middle
COW = {n: Image.open(ROOT / f"assets/source/people/cowboy/{n}.png").convert("RGBA") for n in ("stand", "front", "back")}
HM, HI = json.loads((SPR / "her.json").read_text(encoding="utf8")), Image.open(SPR / "her.png").convert("RGBA")
GM, GI = json.loads((SPR / "her-mishaps.json").read_text(encoding="utf8")), Image.open(SPR / "her-mishaps.png").convert("RGBA")
HEADS = json.loads((SPR / "heads.json").read_text(encoding="utf8"))
RUN, V, START, FPS = 140, 130, C - 330, 20
JACKET, DARK, SKIN = (176, 141, 94), (46, 34, 47), (222, 158, 116)


def cell(im, m, i, c):
    return im.crop((i % m["cols"] * c, i // m["cols"] * c, (i % m["cols"] + 1) * c, (i // m["cols"] + 1) * c))


def her(f, clip, k, x, up):
    a = HM["anims"][clip]
    im = cell(HI, HM, a[k % len(a)], 84)
    f.alpha_composite(im, (round(x) - 42, FLOOR - 84 + 1 - round(up)))
    hx, hy = HEADS["her"].get(clip, HEADS["her"]["stand"])[min(k, len(HEADS["her"].get(clip, [0])) - 1)][:2]
    return x - 42 + hx, FLOOR - 83 - up + hy


def card(d, x, y, k, red=True):
    """A playing card turning over: 7 x 9, thinner as it turns."""
    w = [7, 5, 2, 5][k % 4]
    x0, y0 = round(x - w / 2), round(y - 4)
    d.rectangle([x0 - 1, y0 - 1, x0 + w, y0 + 9], fill=DARK)
    d.rectangle([x0, y0, x0 + w - 1, y0 + 8], fill=(255, 255, 255) if k % 8 < 4 else (77, 155, 230))
    if w >= 5 and k % 8 < 4:
        d.rectangle([x0 + w // 2 - 1, y0 + 3, x0 + w // 2 + 1, y0 + 5], fill=(174, 35, 52) if red else DARK)


def lying(d, x, y, red):
    d.rectangle([x - 4, y - 2, x + 4, y], fill=DARK)
    d.rectangle([x - 3, y - 2, x + 3, y - 1], fill=(255, 255, 255) if red else (77, 155, 230))


def cowboy(f, t, plan):
    """plan: [(wind from, let go, 'low' or 'high')], the slam from plan[0][0] - 0.8."""
    d = ImageDraw.Draw(f)
    slam = plan[0][0] - 0.8
    top = FLOOR - 63
    if t < plan[0][0]:
        j = 0
        if t > slam - 0.8:
            j = [0, -2, -1, 0][int((t - slam) * 12) % 4] if 0 < t - slam < 0.35 else 0
            f.alpha_composite(COW["back"], (C - 32 + (int((t + 9) * 16) % 2 if t < slam else 0), top + 1 + j))
            if t < slam:                                # (the tell: his shoulders shake, steam)
                for i, dx in enumerate((-13, 13)):
                    q = ((t - slam) * 2.5 + i * 0.5) % 1
                    r = 1 + round(2 * q)
                    x, y = C + dx + round(dx * 0.4 * q), top + 8 - round(9 * q)
                    d.ellipse([x - r, y - r, x + r, y + r], fill=(199, 208, 220))
        else:
            f.alpha_composite(COW["back"], (C - 32, top + 1))
        return
    end = plan[-1][1] + 0.35
    if t >= end:
        f.alpha_composite(COW["back"], (C - 32, top + 1 + (1 if t > end + 0.2 else 0)))
        return
    im = COW["stand"].transpose(Image.FLIP_LEFT_RIGHT)
    f.alpha_composite(im, (C - 32, top))
    sh = (C + 2, top + 24)
    hand = (C + 4, top + 40)
    for w0, w1, kind in plan:
        if w0 <= t < w1:
            hand = (C + 13, top + 41) if kind == "low" else (C + 12, top + 4)
            if t - w0 > 0.12:
                card(d, hand[0] + 2, hand[1] + (2 if kind == "low" else -4), 0)
        elif w1 <= t < w1 + 0.35:
            hand = (C - 15, top + 40) if kind == "low" else (C - 14, top + 12)
        else:
            continue
        for w, col in ((7, DARK), (5, JACKET)):
            d.line([sh, hand], fill=col, width=w)
        d.rectangle([hand[0] - 2, hand[1] - 2, hand[0] + 2, hand[1] + 2], fill=SKIN, outline=DARK)


random.seed(4)
SPRAY = [((i - 5) * 19 + random.uniform(-6, 6), random.uniform(90, 250), i % 2 == 0, random.randrange(4)) for i in range(11)]


def spray(f, t, at, skip=None):
    """His slam: the cards off the table up and out both ways, down to the floor: each hits her while it is in the air."""
    d = ImageDraw.Draw(f)
    u = t - at
    if u < 0:
        return
    for n, (vx, vy, red, k) in enumerate(SPRAY):
        if n == skip:
            continue
        g = 420
        T = (vy + math.sqrt(vy * vy + 2 * g * 30)) / g
        if u < T:
            card(d, C + vx * u, FLOOR - 30 - (vy * u - g * u * u / 2), int(u * 14) + k, red)
        elif u < 4.2:
            lying(d, round(C + vx * T), FLOOR + 1 + k % 2, red)


def flying(f, t, plan, stop=None):
    d = ImageDraw.Draw(f)
    for i, (w0, w1, kind) in enumerate(plan):
        u = t - w1
        if u < 0 or (stop is not None and stop[0] == i and t >= stop[1]):
            continue
        y0, y1 = (FLOOR - 24, FLOOR - 13) if kind == "low" else (FLOOR - 56, FLOOR - 76)
        k = min(1, u / 0.25)
        x, y = C - 18 - V * u, y0 + (y1 - y0) * k
        card(d, x, y, int(u * 16), i % 2 == 0)


def hop(t, t0):
    u = t - t0
    h = 342 * u - 450 * u * u
    return h if u > 0 and h > 0 else 0


def run(f, t, take):
    x = START + RUN * t
    up = hop(t, take) if take is not None else 0
    if up:
        v = 342 - 900 * (t - take)
        return her(f, "rise" if v > 90 else "apex" if v > -90 else "fall", 0, x, up), x, up
    return her(f, "run", int((t + 9) * 14) % 8, x, 0), x, 0


def first(t):
    plan = [(-0.1, 0.571, "low"), (1.15, 1.77, "high")]
    f = BG.copy()
    cowboy(f, t, plan)
    spray(f, t, -0.9)
    run(f, t, 1.07)
    flying(f, t, plan)
    return f


HIT = 1.36
NEAR, BURST = C - 72, 1.0            # (the third run: where she stands, when he bursts)


def caught():
    """The first of the outburst's cards to touch her there: (which, seconds after the burst, her height where it struck)."""
    u = 0
    while u < 2:
        for i, (vx, vy, red, k) in enumerate(SPRAY):
            x, h = C + vx * u, 30 + vy * u - 210 * u * u
            if abs(x - NEAR) < 8 and 2 < h < 57:
                return i, u, h
        u += 1 / 60


def third(t):
    f = BG.copy()
    plan = [(BURST + 0.8, BURST + 9, "none")]
    i, u, h = caught()
    cowboy(f, min(t, BURST + 0.79), plan)
    spray(f, t, BURST, skip=i if t >= BURST + u else None)
    if t < BURST + u:
        x = NEAR - max(0, 0.5 - t) * RUN
        her(f, "run" if t < 0.5 else "stand", int(t * 14) % 8 if t < 0.5 else 0, x, 0)
        return f
    stuck(f, t - BURST - u, NEAR, 0, 57 - h)
    return f


def second(t):
    plan = [(-0.1, 0.571, "high")]
    f = BG.copy()
    cowboy(f, t, plan if t < 1.3 else plan)
    spray(f, t, -0.9)
    if t < HIT:
        run(f, t, 0.98)
        flying(f, t, plan)
        return f
    stuck(f, t - HIT, START + RUN * HIT, hop(HIT, 0.98), 0)
    return f


def stuck(f, u, x, h0, low):
    """The card on her, `u` s after it struck, she at x and h0 px up; `low`, how far under her face it struck."""
    d = ImageDraw.Draw(f)
    up = max(0, h0 - 450 * u * u)
    land = math.sqrt(h0 / 450)
    slide = max(0, 1 - u / 0.15) * max(0, low - 18)
    if up > 0:
        hx, hy = her(f, "fall", 0, x, up)
        card(d, hx + 6, hy + 1, 0)
    elif u < land + 1.1:                         # (she gropes about, the card over her face: her built stumble, back and forth)
        s = u - land
        k = [0, 1, 2, 3, 2, 1][int(s * 9) % 6]
        hx, hy = her(f, "stumble", k, x - s * 14, 0)
        card(d, hx + 5, hy + 1 + slide, 0)
    else:
        s = u - land - 1.1
        ids = GM["anims"]["cart-bounce"]
        k = min(len(ids) - 1, int(s * 10))
        im = cell(GI, GM, ids[k], 112)
        gx = round(x - 15) - 18
        f.alpha_composite(im, (gx - 56, FLOOR - 112 + (2 if k >= 3 else 0)))
        hx, hy = HEADS["her-mishaps"]["cart-bounce"][k][:2]
        fx, fy = gx - 56 + hx + 5, FLOOR - 112 + hy + 1
        if s < 1.1:
            card(d, fx, fy, 0)
        else:
            q = min(1, (s - 1.1) / 0.5)
            if q < 1:
                card(d, fx + 12 * q + 3 * math.sin(q * 9), fy + (FLOOR - 4 - fy) * q, int(q * 8))
            else:
                lying(d, round(fx + 12), FLOOR + 1, True)


def main():
    fr, marks = [], {}
    t = -2.0
    while t < 3.3:
        fr.append(first(t)); marks[("a", round(t, 2))] = len(fr) - 1
        t += 1 / FPS
    t = -1.9
    while t < 4.8:
        fr.append(second(t)); marks[("b", round(t, 2))] = len(fr) - 1
        t += 1 / FPS
    t = 0.0
    while t < 5.4:
        fr.append(third(t)); marks[("c", round(t, 2))] = len(fr) - 1
        t += 1 / FPS
    print("caught", caught())
    big = [f.convert("RGB").resize((960, 288), Image.NEAREST) for f in fr]
    big[0].save(HERE / "r50-rough.gif", save_all=True, append_images=big[1:], duration=50, loop=0)
    picks = [("c", 0.6), ("c", 1.2), ("c", 1.4), ("c", 1.6), ("c", 2.2), ("c", 3.5)]
    sh = Image.new("RGB", (2 * 966, 3 * 252), (255, 255, 255))
    for i, p in enumerate(picks):
        im = fr[marks[p]].convert("RGB").crop((0, 20, 480, 144)).resize((960, 248), Image.NEAREST)
        sh.paste(im, (i % 2 * 966, i // 2 * 252))
    sh.save(HERE / "r50-rough.png")
    print(len(fr))


if __name__ == "__main__":
    main()
