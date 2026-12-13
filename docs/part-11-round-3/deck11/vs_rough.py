"""VS, the towel war, as a moving rough (no generation): flat shapes for the two, the lounger and the towel, over the game's
own picture of the place; she from her own sheet, by the game's own jump. The user (2026-12-13): "Either one of them bounces
her. When she jumps over, she lands on the towel, and is bounced up and forward (her direction). The towel does not go down,
they tug it and it stays pulled tight between them". Into docs/part-11-round-3/deck11/vs-rough.gif and -strip.png."""
import json
import math
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image, ImageDraw, ImageOps  # noqa: E402
import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import floor_y, exact_x as X  # noqa: E402

OUT = Path(__file__).resolve().parent
S = "window.__ship"
F = floor_y(11)
P1, P2 = X(115.4), X(117.0)          # the two, 77 px apart; the pool's rim at 119 m
TOWEL = 33                           # the towel's top, px up
RUN, G, V0 = 140, 900, 350           # her run, gravity and jump (src/config.js)
SPRING = 240                         # up off the towel, px/s: her feet 65 px up at the top (deck 12 is 128 px over the floor, she is 59)
DT = 0.05

# --- The place, bare ---
b = pt.Browser(stepped=True)
try:
    b.open("?reset&play&cards=all", start=None)
    b.wait(1.0)
    b.eval(f"{S}.scareContact = () => false")
    b.eval(f"{S}.spawnAt({{x: {X(113)}, y: {F}, route: 'inside'}})")
    b.wait(1.0)
    b.eval(f"""(() => {{ const s = {S}; s.player.setAlpha(0); for (const t of s.world.things) if (/^amb_sun_[12]$/.test(t.id)) (t.items || []).forEach(i => i.setAlpha(0));
        s.cameras.main.stopFollow(); s.cameras.main.centerOn({X(116.4)}, {F - 60}); }})()""")
    b.advance(0.2, draw=False)
    bg = walk.snap(b).convert("RGBA")
    v = walk.js(b, f"[{S}.cameras.main.worldView.x, {S}.cameras.main.worldView.y]")
finally:
    b.close()
vx, fy = round(v[0]), F - round(v[1])

H = Image.open(ROOT / "assets/sprites/her.png").convert("RGBA")
hd = json.loads((ROOT / "assets/sprites/her.json").read_text("utf8"))
M = Image.open(ROOT / "assets/sprites/her-mishaps.png").convert("RGBA")
md = json.loads((ROOT / "assets/sprites/her-mishaps.json").read_text("utf8"))


def cell(sheet, d, name, k, flip):
    i, n, c = d["anims"][name][k], d["cols"], d["cell"]
    im = sheet.crop((i % n * c, i // n * c, i % n * c + c, i // n * c + c))
    return ImageOps.mirror(im) if flip else im


def person(d, x, face, lean, shirt, shorts, hair):
    """A flat figure 58 px tall at x, leaning back by `lean` px from the towel, hands on its end."""
    skin, dark = (240, 186, 150, 255), (46, 34, 47, 255)
    hip, sh = (x - face * 1, fy - 27), (x - face * (2 + lean), fy - 43)
    for f, k in ((hip[0] - 5 + face * 4, 0), (hip[0] + 5 + face * 4, 1)):
        d.line([hip, (f, fy - 2)], fill=skin, width=6)
        d.rectangle([f - 4, fy - 3, f + 4, fy - 1], fill=dark)
    d.line([hip, sh], fill=shirt, width=13)
    d.line([hip, (hip[0], fy - 20)], fill=shorts, width=13)
    hx = sh[0] - face * 1
    d.ellipse([hx - 8, fy - 62, hx + 8, fy - 45], fill=skin)
    d.pieslice([hx - 9, fy - 64, hx + 9, fy - 46], 180, 360, fill=hair)
    hand = (x + face * (13 - lean / 2), fy - TOWEL + 1)
    d.line([sh, hand], fill=skin, width=5)
    return hand


def scene(im, t):
    d = ImageDraw.Draw(im)
    a, c = P1 - vx, P2 - vx
    mid = (a + c) // 2                                           # the lounger they both want, behind them
    d.rectangle([mid - 37, fy - 18, mid + 37, fy - 14], fill=(235, 235, 240, 255))
    d.line([(mid - 20, fy - 16), (mid - 38, fy - 36)], fill=(235, 235, 240, 255), width=4)
    for q in (-28, 28):
        d.line([(mid + q, fy - 14), (mid + q, fy - 1)], fill=(150, 155, 170, 255), width=3)
    s = math.sin(t * 2 * math.pi / 1.1)                          # the tug: the whole of it to one and to the other
    sway = round(3 * s)
    h1 = person(d, a + sway, 1, 3 - 2 * s, (214, 70, 70, 255), (60, 60, 110, 255), (90, 60, 40, 255))
    h2 = person(d, c + sway, -1, 3 + 2 * s, (70, 150, 120, 255), (230, 200, 90, 255), (200, 200, 205, 255))
    return d, h1, h2


def towel(d, h1, h2, dip=0, at=None):
    """Pulled tight: straight from hand to hand; only for a moment under her feet a dent of `dip` px."""
    for k in range(int(h1[0]), int(h2[0]) + 1):
        y = fy - TOWEL
        if dip and at is not None:
            w = (k - h1[0]) / (at - h1[0]) if k <= at else (h2[0] - k) / (h2[0] - at)
            y += round(dip * max(0, w))
        col = (245, 245, 250, 255) if (k // 6) % 2 else (80, 140, 210, 255)
        d.line([(k, y), (k, y + 9)], fill=col)


def put(im, name, k, x, up, flip, sheet=H, data=hd):
    s = cell(sheet, data, name, k, flip)
    im.alpha_composite(s, (round(x - vx - s.width / 2), round(fy - s.height + 1 - up)))


frames, keys = [], []
clock = 0.0
top = 0


def step(draw, caption, key=False):
    global clock
    im = bg.copy()
    d, h1, h2 = scene(im, clock)
    draw(im, d, h1, h2)
    d = ImageDraw.Draw(im)
    d.rectangle([4, 4, 10 + 6.1 * len(caption), 18], fill=(0, 0, 0, 190))
    d.text((8, 5), caption, fill=(255, 220, 0, 255))
    frames.append(im.convert("RGB"))
    if key:
        keys.append(frames[-1])
    clock += DT


def run_in(x, to, dirn, cap):
    n = 0
    while (to - x) * dirn > 0:
        step(lambda im, d, a, c: (towel(d, a, c), put(im, "run", n // 2 % 8, x, 0, dirn < 0)), cap)
        x += dirn * RUN * DT
        n += 1
    return x


def bumped(start, person_x, dirn, cap):
    x = run_in(start, person_x - dirn * 22, dirn, cap)
    for k in range(6):
        for j in range(2):
            put_x = x - dirn * min(18, 4 * (k * 2 + j))
            step(lambda im, d, a, c: (towel(d, a, c), put(im, "cart-bounce", k, put_x, -3 if k >= 3 else 0, dirn < 0, M, md)), cap, key=(k == 5 and j == 0))
    for j in range(14):
        step(lambda im, d, a, c: (towel(d, a, c), put(im, "dazed-sit-plain", j // 3 % 6, x - dirn * 18, -3, dirn < 0)), cap)


def over(start, near, dirn, cap):
    """She jumps over the nearer one, lands on the towel, and is sprung up and on over the other."""
    x = run_in(start, near - dirn * 52, dirn, cap)
    global top
    y, vy, sprung, hold = 0.0, V0, False, 0
    sub = 10
    n = 0
    while True:
        pose = "rise" if vy > 90 else ("apex" if vy > -90 else "fall")
        if hold:
            hold -= 1
            dip = (4, 7, 3)[2 - hold]
            step(lambda im, d, a, c: (towel(d, a, c, dip, x - vx), put(im, "fall", 0, x, TOWEL - dip, dirn < 0)), cap, key=hold == 1)
            x += dirn * RUN * DT * 0.35
            if not hold:
                vy, y, sprung = SPRING, TOWEL, True
            continue
        step(lambda im, d, a, c: (towel(d, a, c), put(im, pose, 0, x, y, dirn < 0)), cap, key=(n == 6 or (sprung and abs(vy) < 24)))
        n += 1
        for _ in range(sub):
            y += vy * DT / sub
            top = max(top, y)
            vy -= G * DT / sub
            x += dirn * RUN * DT / sub
            if not sprung and vy < 0 and y <= TOWEL:
                hold = 3
                break
            if y <= 0 and vy < 0:
                break
        if hold:
            y = TOWEL
            continue
        if y <= 0 and vy < 0:
            break
    print(cap, "lands at", round(x / 48 - 10, 2), "m,", round((x - (P2 if dirn > 0 else P1)) * dirn), "px past the second")
    for j in range(12):
        x += dirn * RUN * DT
        wet = X(119) <= x
        step(lambda im, d, a, c: (towel(d, a, c), put(im, "run", j // 2 % 8, x, 0, dirn < 0) if not wet else None), cap)
    for j in range(6):
        step(lambda im, d, a, c: towel(d, a, c), cap)


bumped(P1 - 190, P1, 1, "1  run into either one: she bounces off, as with everyone")
over(P1 - 190, P1, 1, "2  jumped over: the towel springs her up and on, over the other")
over(X(119) - 8, P2, -1, "3  the other way, from the pool's rim")

big = [f.resize((960, 540), Image.NEAREST) for f in frames]
big[0].save(OUT / "vs-rough.gif", save_all=True, append_images=big[1:], duration=50, loop=0)
print("feet at most", top)
w, h = 480, 150
cols = 2
sheet = Image.new("RGB", (w * cols + 4, (h + 4) * math.ceil(len(keys) / cols)), (20, 20, 28))
for i, k in enumerate(keys):
    c = k.crop((0, fy - 118, 480, fy + 32))
    sheet.paste(c, (i % cols * (w + 4), i // cols * (h + 4)))
sheet.save(OUT / "vs-rough-strip.png")
print(len(frames), "frames", len(keys), "keys", fy)
