"""The towel war with its real art, in the game's own view, before it is built: the tug, a bump, the spring both ways, her dash
under the flying towel (11J), a tangerine off the towel (11L). By the rules it is to be built by. Into docs/part-11-round-3/
deck11/vs-film-<n>.gif (2x, 20 pictures a second) and vs-film.png (the key moments)."""
import json
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image, ImageDraw, ImageOps  # noqa: E402
import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import floor_y, exact_x as X  # noqa: E402

OUT = Path(__file__).resolve().parent
RAW = ROOT / "assets/source/people/towelwar-raw/clean"
S = "window.__ship"
F = floor_y(11)
MID = X(116.2) + 11                  # the group's middle (column 90 of its pictures)
TUG_FPS, FLY_FPS = 9, 16
TOWEL, UP, G, V0, RUN, DASH = 38, 225, 900, 350, 140, 280
FAR = 41                             # from the towel's end to the far side of whoever holds it
DT = 0.05

b = pt.Browser(stepped=True)
try:
    b.open("?reset&play&cards=all", start=None)
    b.wait(1.0)
    b.eval(f"{S}.scareContact = () => false")
    b.eval(f"""(() => {{ const s = {S}; for (const t of s.world.things) if (/^amb_sun_[12]$/.test(t.id)) (t.items || []).forEach(i => i.setAlpha(0));
        s.worldLayer?.add(s.add.image({MID}, {F}, 'shipart', 'sunlounger-long-w20').setOrigin(0.5, 1).setDepth(3)); }})()""")
    b.eval(f"{S}.spawnAt({{x: {X(112)}, y: {F}, route: 'inside'}})")
    b.wait(1.0)
    b.eval(f"(() => {{ const s = {S}; s.player.setAlpha(0); s.cameras.main.stopFollow(); s.cameras.main.centerOn({MID}, {F - 46}); }})()")
    b.advance(0.2, draw=False)
    bg = walk.snap(b).convert("RGBA")
    v = walk.js(b, f"[{S}.cameras.main.worldView.x, {S}.cameras.main.worldView.y]")
finally:
    b.close()
vx, fy = round(v[0]), F - round(v[1])
load = lambda p: Image.open(p).convert("RGBA")
tug = [load(RAW / f"tug/{i:02d}.png") for i in range(16)]
fly = [load(RAW / f"fly/{i:02d}.png") for i in (2, 3, 4, 5, 6, 7, 8, 9, 10, 11)]
ends = json.loads((RAW / "towel.json").read_text())
fruit = load(ROOT / "assets/source/tangerine/tangerine-10.png")
fruit = fruit.crop(fruit.getbbox())


def sheet(name):
    return load(ROOT / f"assets/sprites/{name}.png"), json.loads((ROOT / f"assets/sprites/{name}.json").read_text("utf8"))


HER, MIS = sheet("her"), sheet("her-mishaps")


def cell(sh, name, k, flip):
    im, d = sh
    i, n, c = d["anims"][name][k], d["cols"], d["cell"]
    im = im.crop((i % n * c, i // n * c, i % n * c + c, i // n * c + c))
    return ImageOps.mirror(im) if flip else im


class Film:
    def __init__(self):
        self.t, self.flying, self.frames, self.keys = 0.0, None, [], []

    def span(self):
        """The towel's two ends in the world now."""
        a, z, _ = ends[int(self.t * TUG_FPS) % 16]
        return MID - 90 + a, MID - 90 + z

    def step(self, *draws, dent=None, behind=(), key=False):
        im = bg.copy()
        for d in behind:
            d(im)
        if self.flying is not None and int((self.t - self.flying) * FLY_FPS) < len(fly):
            pic = fly[int((self.t - self.flying) * FLY_FPS)]
        else:
            if self.flying is not None:
                self.t, self.flying = 0.0, None
            pic = tug[int(self.t * TUG_FPS) % 16]
        if dent:
            pic = self.dented(pic, *dent)
        im.alpha_composite(pic, (MID - vx - 90, fy - 94))
        for d in draws:
            d(im)
        self.frames.append(im.convert("RGB"))
        if key:
            self.keys.append(self.frames[-1])
        self.t += DT

    def dented(self, pic, x, depth):
        """The towel pressed down `depth` px under her feet at x (world), straight to both fists: each column moved down."""
        a, z, top = ends[int(self.t * TUG_FPS) % 16]
        at = min(z - 3, max(a + 3, x - (MID - 90)))
        out = pic.copy()
        for c in range(a + 2, z - 1):
            k = (c - a) / (at - a) if c <= at else (z - c) / (z - at)
            dy = round(depth * k)
            if dy:
                col = pic.crop((c, top, c + 1, top + 19))
                out.paste((0, 0, 0, 0), (c, top, c + 1, top + 19 + dy))
                out.paste(col, (c, top + dy))
        return out

    def save(self, n):
        big = [f.resize((960, 540), Image.NEAREST) for f in self.frames]
        big[0].save(OUT / f"vs-film-{n}.gif", save_all=True, append_images=big[1:], duration=50, loop=0)
        print(n, len(big), "frames")


def her(name, k, x, up, flip, sh=HER):
    def d(im):
        c = cell(sh, name, k, flip)
        im.alpha_composite(c, (round(x - vx - c.width / 2), round(fy - c.height + 1 - up)))
    return d


def run(f, x, to, way, speed=RUN):
    n = 0
    while (to - x) * way > 0:
        f.step(her("run", int(n * speed / RUN / 2) % 8, x, 0, way < 0))
        x += way * speed * DT
        n += 1
    return x


def spring(f, start, takeoff, way):
    """Over the nearer lady onto the towel, up off it and on past the other."""
    a, z = f.span()
    near = a if way > 0 else z
    x = run(f, start, takeoff, way)
    y, vy, vx_ = 0.0, V0, RUN * way
    up, n = False, 0
    while True:
        pose = "rise" if vy > 90 else ("apex" if vy > -90 else "fall")
        f.step(her(pose, 0, x, y, way < 0), key=n == 6 or (up and abs(vy) < 23))
        n += 1
        for _ in range(10):
            y += vy * DT / 10
            vy -= G * DT / 10
            x += vx_ * DT / 10
            a, z = f.span()
            if vy < 0 and y <= TOWEL and a <= x <= z:
                for dep in (3, 6, 3):
                    f.step(her("fall" if dep == 3 and not up else "rise" if dep == 3 else "fall", 0, x, TOWEL - dep, way < 0), dent=(round(x), dep), key=dep == 6)
                    x += way * 2
                    up = True
                end = (z if way > 0 else a) + way * (FAR + 4)
                need = abs(end - x) / 0.47
                again = RUN * 0.5 < abs((z if way > 0 else a) - x) - 4
                vx_ = way * (RUN if again else max(RUN, min(250, need)))
                print("  on the towel", round(abs(x - (a if way > 0 else z))), "px in; on at", round(abs(vx_)), "px/s", "(again)" if again else "")
                y, vy = TOWEL, UP
                break
            if y <= 0 and vy < 0:
                break
        if y <= 0 and vy < 0:
            break
    print("  down at", round(x / 48 - 10, 2), "m")
    for j in range(16):
        x += way * RUN * DT
        wet = x >= X(119)
        f.step(*([] if wet else [her("run", j // 2 % 8, x, 0, way < 0)]))


# 1. The tug, two rounds, then a bump.
f = Film()
for j in range(72):
    f.step(key=j == 22)
a, z = f.span()
x = run(f, MID - 215, MID - 90, 1)
for k in range(6):
    for j in range(2):
        f.step(her("cart-bounce", k, x - min(18, 4 * (k * 2 + j)), -3 if k >= 3 else 0, False, MIS), key=k == 5 and j == 0)
for j in range(20):
    f.step(her("dazed-sit-plain", j // 3 % 6, x - 18, -3, False))
f.save("1-tug-and-bump")
K = f.keys
# 2. The spring, toward the pool; 3. and back.
f = Film()
spring(f, MID - 220, MID - 108, 1)
f.save("2-spring-to-the-pool")
K += f.keys[:3]
f = Film()
f.t = 0.6
spring(f, X(119) - 6, X(119) - 9, -1)
f.save("3-spring-back")
K += f.keys[1:3]
# 4. Her dash: the towel flies up as she comes, she under it.
f = Film()
x = run(f, MID - 225, MID - 130, 1)
n = 0
while x < X(119) + 4:
    if f.flying is None and n < 99 and x > MID - 108:
        f.flying, n = f.t, 99
    f.step(her("run", int(len(f.frames)) % 8, x, 0, False), key=abs(x - MID) < 8)      # (in front of them: the user)
    x += DASH * DT
for j in range(16):
    f.step()
f.save("4-dash")
K += f.keys[:1]
# 5. A tangerine lobbed onto the towel, off it and on into the pool, where it floats in the water (LOOSE.float).
f = Film()
tx, ty, tvx, tvy = MID - 130.0, 52.0, 165.0, 250.0
hit, wet, s_ = False, None, 0.0
SURF = fy - 0                         # the pool's surface on the screen: the deck's floor line and 4 px


def fruit_at(im):
    px, py = round(tx - vx - fruit.width / 2), round(fy - ty - fruit.height)
    if wet is None:
        im.alpha_composite(fruit, (px, py))
        return
    top = fy + 4
    for i in range(fruit.width):
        for j in range(fruit.height):
            p = fruit.getpixel((i, j))
            if p[3]:
                if py + j > top:
                    p = tuple(round(p[c] * 0.45 + (77, 155, 230)[c] * 0.55) for c in range(3)) + (255,)
                elif py + j == top:
                    continue
                im.putpixel((px + i, py + j), p)


while len(f.frames) < 84:
    f.step(fruit_at, her("stand", 0, MID - 140, 0, False), dent=(round(tx), 2) if hit and ty < TOWEL + 8 and tvy > 150 else None,
           key=(hit and abs(tvy) < 24 and ty > 45) or (wet is not None and abs(wet - 1.2) < DT / 2))
    if wet is not None:
        wet += DT
        k = wet * 1000 / 900
        tx += tvx * 0.3 * pow(2.718, -3 * k) * DT
        import math
        ty = -4 - 2 - 4 - math.sin(wet / 1.5 * 6.283) - 9 * 1.6 * pow(2.718, -3 * k) * math.sin(k * 6.283)
        continue
    for _ in range(10):
        tx += tvx * DT / 10
        ty += tvy * DT / 10
        tvy -= 700 * DT / 10
        a, z = f.span()
        if tvy < 0 and not hit and ty <= TOWEL and a <= tx <= z:
            ty, tvy, hit = TOWEL, 190, True
        if ty <= 0 and tx < X(119):
            ty = 0
            tvy = -tvy * 0.35 if abs(tvy) > 60 else 0
        if tx >= X(119) and ty <= -4:
            wet = 0.0
            break
f.save("5-tangerine")
K += f.keys[:2]
cols = 2
w, h = 480, 160
s = Image.new("RGB", (cols * (w + 4), -(-len(K) // cols) * (h + 4)), (20, 20, 28))
for i, k in enumerate(K):
    s.paste(k.crop((0, fy - 128, 480, fy + 32)), (i % cols * (w + 4), i // cols * (h + 4)))
s.save(OUT / "vs-film.png")
