"""The carpenter cut out of the generated frames (gen/<clip>/), off the green, the steps and the generated panel: man/<clip>/. A sheet to look at: man.png"""
import math
from pathlib import Path
from collections import deque
from PIL import Image
from steps import steps
R = Path(__file__).resolve().parent
PAN = Image.open(R / "panel-rough.png").convert("RGBA"); G = (0, 177, 64)
def panel(x, y, deg, w=96, h=96):
    """The one panel, its top left corner at (x, y), turned `deg` clockwise: each pixel asked back into the panel's own picture."""
    im = Image.new("RGBA", (w, h)); c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    for v in range(h):
        for u in range(w):
            dx, dy = u + .5 - x, v + .5 - y; a, b = c * dx + s * dy, -s * dx + c * dy
            if 0 <= a < 32 and 0 <= b < 48: im.putpixel((u, v), PAN.getpixel((int(a), int(b))))
    return im
dist = lambda p, q: abs(p[0] - q[0]) + abs(p[1] - q[1]) + abs(p[2] - q[2])
REDS = [(181, 96, 74), (158, 69, 57), (165, 84, 63), (196, 115, 90), (172, 88, 68)]
def fit(f, guess):
    """Where the generated panel is in a frame: by its red."""
    red = {(x, y) for x in range(34, 96) for y in range(4, 76) if min(dist(f[x, y], q) for q in REDS[:3]) < 30}
    wide = {(x, y) for x in range(34, 96) for y in range(4, 80) if f[x, y][0] > f[x, y][1] + 30}
    best = None
    for deg in range(-8, 21, 1):
        c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
        cx, cy = sum(p[0] for p in red) / len(red) + .5, sum(p[1] for p in red) / len(red) + .5
        for ox in range(-3, 4):
            for oy in range(-3, 4):
                X, Y = cx + ox - (16 * c - 24 * s), cy + oy - (16 * s + 24 * c)
                inside = sum(1 for x, y in red if 0 <= c * (x + .5 - X) + s * (y + .5 - Y) < 32 and 0 <= -s * (x + .5 - X) + c * (y + .5 - Y) < 48)
                # (the panel's own corners and sides are red too: what of it is not counts against)
                edge = sum(1 for a, b in [(1.5, v) for v in range(2, 47, 3)] + [(30.5, v) for v in range(2, 47, 3)] + [(v, 1.5) for v in range(2, 31, 3)] + [(v, 46.5) for v in range(2, 31, 3)]
                           if (int(X + c * a - s * b), int(Y + s * a + c * b)) in wide)
                if best is None or inside + 12 * edge > best[0]: best = (inside + 12 * edge, X, Y, deg)
    return best[1:]
def man(path, rest):
    im = Image.open(path).convert("RGB"); f = im.load(); st = steps(); S = st.load()
    X, Y, deg = (42, 18, 0) if rest else fit(f, None)
    P = panel(X, Y, deg).load(); keep = set()
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    for y in range(96):
        for x in range(96):
            p = f[x, y]
            if dist(p, G) < 110 or (p[1] > p[0] + 25 and p[1] > p[2] + 25): continue
            near = [S[x + i, y + j] for i in (-1, 0, 1) for j in (-1, 0, 1) if 0 <= x + i < 96 and 0 <= y + j < 96 and S[x + i, y + j][3]]
            if near and min(dist(p, q) for q in near) < 50: continue
            a, b = c * (x + .5 - X) + s * (y + .5 - Y), -s * (x + .5 - X) + c * (y + .5 - Y)
            if -1.5 <= a < 33.5 and -1.5 <= b < 49.5:
                edge = a < 2.5 or b < 2.5 or a > 29.5 or b > 45.5
                if min(dist(p, q) for q in REDS) < 62 or dist(p, (242, 208, 138)) < 60: continue
                if edge and (dist(p, (90, 45, 42)) < 75 or dist(p, (217, 138, 108)) < 40): continue
                if not edge and dist(p, (110, 50, 45)) < 40: continue
            keep.add((x, y))
    parts = []
    left = set(keep)
    while left:
        q = deque([left.pop()]); g = {q[0]}
        while q:
            x, y = q.popleft()
            for i in (-1, 0, 1):
                for j in (-1, 0, 1):
                    n = (x + i, y + j)
                    if n in left: left.remove(n); g.add(n); q.append(n)
        parts.append(g)
    main = max(parts, key=len)
    main = {(x, y) for x, y in main if not (y > 77 and sum(f[x, y]) > 520)}
    # What his outline encloses is his too (a hand over the panel has the panel's colours): closed by a pixel, filled, opened again.
    fat = {(x + i, y + j) for x, y in main for i in (-1, 0, 1) for j in (-1, 0, 1)}; out_, q = {(-2, -2)}, deque([(-2, -2)])
    while q:
        x, y = q.popleft()
        for n in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if -2 <= n[0] < 98 and -2 <= n[1] < 98 and n not in out_ and n not in fat: out_.add(n); q.append(n)
    thin = {(x, y) for x in range(96) for y in range(96) if not any((x + i, y + j) in out_ for i in (-1, 0, 1) for j in (-1, 0, 1))}
    main |= {p for p in thin if dist(f[p], G) >= 110 and not (f[p][1] > f[p][0] + 25 and f[p][1] > f[p][2] + 25)
             and not (S[p][3] and dist(f[p], S[p]) < 50)}
    out = Image.new("RGBA", (96, 96))
    for x, y in main: out.putpixel((x, y), f[x, y] + (255,))
    return out, (round(X, 1), round(Y, 1), deg)
CLIPS = {"nod1": ("nod", range(0, 13), True), "slip1": ("slip", range(0, 13), False), "push1": ("push", range(0, 13), False), "proud1": ("proud", range(0, 9), True)}
if __name__ == "__main__":
    sh = Image.new("RGB", (13 * 194, 4 * 290), (120, 170, 200))
    for r, (src, (name, rng, rest)) in enumerate(CLIPS.items()):
        (R / "man" / name).mkdir(parents=True, exist_ok=True)
        for n, i in enumerate(rng):
            m, at = man(R / "gen" / src / f"{i:02d}.png", rest); m.save(R / "man" / name / f"{n:02d}.png")
            if not rest: print(name, n, at)
            t = m.crop((0, 0, 64, 96)).resize((192, 288), 0); sh.paste(t, (n * 194, r * 290), t)
    sh.save(R / "man.png")
