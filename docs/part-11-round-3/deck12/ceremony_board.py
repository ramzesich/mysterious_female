"""The ceremony on its clock over the real chapel (12V), from the built clips: ceremony-board.png, ceremony-board.gif. The scene in the game keeps this clock (`CEREMONY`, src/config.js)."""
import json, math, random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
HERE = Path(__file__).resolve().parent; R = HERE.parents[2]; S = R / "assets/sprites"; F = ImageFont.truetype("arialbd.ttf", 20)
room = Image.open(R / "assets/ship/chapel-room.png").convert("RGBA"); FL = 128; M = json.loads((R / "assets/ship/ceremony.json").read_text()); SH = Image.open(R / "assets/ship/ceremony.png").convert("RGBA"); BQ = Image.open(R / "assets/ship/bouquet.png").convert("RGBA"); N = M["bouquet"]
m = json.loads((S / "people.json").read_text(encoding="utf8")); PS = [Image.open(S / s).convert("RGBA") for s in m["sheets"]]; P = m["people"]
h = json.loads((S / "her.json").read_text(encoding="utf8")); HER = Image.open(S / "her.png").convert("RGBA"); C = h["cell"]
def fr(n):
    y = n // m["cols"] * 80
    for s in PS:
        if y < s.height: return s.crop((n % m["cols"] * 80, y, n % m["cols"] * 80 + 80, y + 80))
        y -= s.height
def her(n): return HER.crop((n % h["cols"] * C, n // h["cols"] * C, n % h["cols"] * C + C, n // h["cols"] * C + C))
cake = Image.open(R / "assets/source/things/wedding-cake.png").convert("RGBA"); tray = Image.open(R / "assets/ship/tray-cake.png").convert("RGBA"); HEART = Image.open(R / "assets/source/people/ceremony-raw/heart.png").convert("RGBA") if (R / "assets/source/people/ceremony-raw/heart.png").exists() else None
def paste(im, p, x, y):
    x, y = round(x), round(y); sx, sy = max(0, -x), max(0, -y); im.alpha_composite(p.crop((sx, sy, p.width, p.height)), (x + sx, y + sy))
def clip(im, name, k, x, flip=False, up=0):
    c = M["clips"][name]; f = c[k % len(c)]; p = SH.crop((f % 12 * 128, f // 12 * 104, f % 12 * 128 + 128, f // 12 * 104 + 104)); p = p.transpose(0) if flip else p; paste(im, p, x - 64, FL - 100 - up)
def person(im, who, f, x, flip=False): p = fr(f); paste(im, p.transpose(0) if flip else p, x - 40, FL - 80)
X = dict(old=92, young=118, mint=146, couple=202, hat=259, planner=28)
KISS = [(0, .09), (1, .09), (2, .09), (3, .09), (4, 1.35), (6, .09), (7, .09), (8, .09)]
TOSS = [(0, .07), (1, .07), (2, .07), (3, .07), (4, .07), (5, .12), (6, .09), (7, .25), (8, .07), (9, .07), (10, .07), (11, .07), (12, .07), (13, .07), (14, .08), (15, .08), (16, .08), (17, .08), (18, .08), (19, .08)]
def at(seq, t):
    for f, d in seq:
        if t < d: return f
        t -= d
    return None
T_KISS, T_TOSS = .6, 2.95; KL = sum(d for _, d in KISS); REL = T_TOSS + sum(d for _, d in TOSS[:10])
LEGS = [((204, 74), (150, 72), 108, 1.5), ((150, 72), (122, 72), 106, 1.4), ((122, 72), (101, 46), 104, 1.3)]         # from, to (room x, px up), its top, s
def ball(t):
    for a, b, top, d in LEGS:
        if t < d: k = t / d; mid = (a[1] + b[1]) / 2; return a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k + 4 * (top - mid) * k * (1 - k), int(t / .11)
        t -= d
    return None
def scene(T, caught=None):
    im = room.copy(); paste(im, tray, 290 - 15, 102 - 7); paste(im, cake, 290 - 11, 97 - 30); joy = caught is not None and T >= caught + .35; clap = .95 < T < T_KISS + KL + .35 or joy; k = int(T / .09)
    L1, L2 = REL + 1.5, REL + 2.9; end = REL + 4.2; free = caught is None or T < caught
    # (The guests: clapping, batting, or waiting with their faces up.)
    if clap: clip(im, "toast", min(7, int((T % 1.6) / .2)), X["old"]); clip(im, "clap-young", k, X["young"]); clip(im, "joy-mint", k, X["mint"]); clip(im, "clap-hat", k, X["hat"], False); person(im, "planner", P["planner"]["anims"]["applaud"][k % 8], X["planner"])
    else:
        if caught is None and T >= end - .18: clip(im, "old-gets", min(3, int((T - end + .18) / .12)), X["old"])
        else: clip(im, "toast", 0, X["old"])
        if free and L2 - .25 < T < L2 + .3: clip(im, "bat-young", min(4, int((T - L2 + .25) / .11)), X["young"])
        else: person(im, "wed_guest_d", P["wed_guest_d"]["stand"], X["young"])
        if free and L1 - .35 < T < L1 + .37: clip(im, "bat-mint", min(7, int((T - L1 + .35) / .09)), X["mint"])
        else: person(im, "wed_guest_c", P["wed_guest_c"]["stand"], X["mint"])
        person(im, "wed_guest_b", P["wed_guest_b"]["stand"], X["hat"], True); person(im, "planner", P["planner"]["stand"], X["planner"])
    if T < T_KISS: clip(im, "kiss", 0, X["couple"])
    elif T < T_TOSS: f = at(KISS, T - T_KISS); clip(im, "kiss", 8 if f is None else f, X["couple"]) if f is not None else clip(im, "kiss", 0, X["couple"])
    else:
        (clip(im, "clap-groom", k, X["couple"] - 11) if T > REL + .2 else person(im, "wed_groom", P["wed_groom"]["stand"], X["couple"] - 11)); f = at(TOSS, T - T_TOSS)
        clip(im, "toss", f, X["couple"] + 11) if f is not None else clip(im, "bride", k, X["couple"] + 11)
    # (The hearts, one after another, each its own way up.)
    if HEART:
        for i in range(6):
            t = T - T_KISS - .5 - i * .28
            if 0 < t < 1.5: paste(im, HEART, X["couple"] - 4 + (-14, 10, -3, 16, -18, 4)[i] * min(1, t) + 2 * math.sin(t * 5 + i), FL - 66 - t * 26)
    rnd = random.Random(4)
    for i in range(70):
        t0 = .9 + rnd.random() * 2.2 if i < 35 else (caught or 99) + .3 + rnd.random() * 1.6; x, v, s = 110 + rnd.random() * 170 if i < 35 else 60 + rnd.random() * 120, 42 + rnd.random() * 20, rnd.random() * 6; t = T - t0; y = 22 + v * t; col = rnd.choice([(232, 59, 59), (249, 194, 43), (77, 155, 230), (30, 188, 115), (144, 94, 169), (246, 129, 129)])
        if t > 0 and y < FL - 1: ImageDraw.Draw(im).rectangle((round(x + 5 * math.sin(t * 3 + s)), round(y), round(x + 5 * math.sin(t * 3 + s)) + 1, round(y) + (1 if int(t * 8 + s) % 2 else 0)), fill=col + (255,))
    # (Bumbusik.)
    b = ball(T - REL) if T >= REL and (caught is None or T < caught) else None
    hx = 59 if T < REL else min(133, 59 + (T - REL) * 60)
    if caught is not None and T >= caught:
        u = T - caught; bx = 134
        if u < .35: clip(im, "catch", 0, bx, False, 24 - 24 * (u / .35) ** 2)
        else: clip(im, "joy", min(11, int((u - .35) / .085)), bx)
    elif caught is not None and T > caught - .32: u = (T - caught + .32) / .32; p = her(h["frames"]["rise"]); paste(im, p, 134 - C / 2, FL + 1 - C - 30 * u)
    else: n = h["frames"]["stand"]; run = h["anims"].get("run"); p = her(run[int(T / .07) % len(run)] if run and 59 < hx < 133 else n); paste(im, p, hx - C / 2, FL + 1 - C)
    if b: paste(im, BQ.crop((b[2] % 4 * N, 0, b[2] % 4 * N + N, N)), b[0] - N / 2, FL - b[1] - N / 2)
    return im.convert("RGB").crop((0, 8, 312, 138))
if __name__ == "__main__":
    caught = REL + 2.15; W, H = 312 * 3, 390
    L = [(0.3, None, "1  She steps in"), (1.9, None, "2  The kiss; everyone claps"), (T_TOSS + .75, None, "3  The bride turns her back"), (REL + .75, None, "4  Over her shoulder it goes; the player is free"), (REL + 1.5, None, "5  Nobody caught it: the guests bat it on"), (caught + .02, caught, "6  She jumps and has it"), (caught + .85, caught, "7  Everyone cheers"), (REL + 4.6, None, "8  If she misses: the old man, astonished")]
    o = Image.new("RGB", (W * 2 + 8, 4 * (H + 36)), "white"); d = ImageDraw.Draw(o)
    for i, (t, c, s) in enumerate(L): x, y = i % 2 * (W + 8), i // 2 * (H + 36); d.text((x + 4, y + 6), s, fill="black", font=F); o.paste(scene(t, c).resize((W, H), 0), (x, y + 32))
    o.save(HERE / "ceremony-board.png"); G = [scene(i * .07, caught).resize((W, H), 0) for i in range(int((caught + 2) / .07))] + [scene(REL + i * .07).resize((W, H), 0) for i in range(int(5.4 / .07))]
    cl = Image.open(R / "assets/source/people/ceremony-raw/tries/closeup3.png").convert("RGBA"); dim = Image.blend(scene(caught + 1.4, caught).resize((W, H), 0), Image.new("RGB", (W, H), (13, 20, 34)), .62).convert("RGBA")
    q = cl.resize((cl.width * 3, cl.height * 3), 0); dim.alpha_composite(q, ((W - q.width) // 2, (H - q.height) // 2)); dim.convert("RGB").save(HERE / "bouquet-closeup.png")
    G[0].save(HERE / "ceremony-board.gif", save_all=True, append_images=G[1:], duration=70, loop=0); print(o.size, len(G), round(REL, 2))
