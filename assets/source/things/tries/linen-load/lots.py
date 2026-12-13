"""VN, the pillows (the user, 2026-12-13): the pile cut into three lots of two, one for each door, along the dark line between
two pillows (both keep it), into `../../pillow-lot-<n>.png`, 1 the bottom one, in their own colours. Printed: how each stands on
the one under it (`STEWARD.lots` in src/config.js): its middle from the trolley's middle, its foot up from the top rail."""
from pathlib import Path
from PIL import Image
HERE = Path(__file__).resolve().parent
RAIL, MID = 79, 8 + 21.5
im = Image.open(HERE / "raw-pillows.png").convert("RGBA").crop((0, 0, 60, RAIL))
for y in range(60, RAIL):           # (the trolley's far post, out of it)
    for x in range(47 if y > 71 else 60, 60): im.putpixel((x, y), (0, 0, 0, 0))
lum = lambda q: sum(q[:3]) / 3 if q[3] else 70
def line(y0, y1):
    xs = [x for x in range(60) if any(im.getpixel((x, y))[3] for y in range(y0, y1 + 1))]
    cost, back = {y: lum(im.getpixel((xs[0], y))) for y in range(y0, y1 + 1)}, []
    for x in xs[1:]:
        new, b = {}, {}
        for y in range(y0, y1 + 1):
            p = min((q for q in (y - 1, y, y + 1) if q in cost), key=lambda q: cost[q] + 12 * abs(q - y))
            new[y], b[y] = cost[p] + 12 * abs(p - y) + lum(im.getpixel((x, y))), p
        cost = new; back.append(b)
    y = min(cost, key=cost.get); path = [y]
    for b in reversed(back): y = b[y]; path.append(y)
    got = dict(zip(xs, reversed(path)))
    return {x: got[min(max(x, xs[0]), xs[-1])] for x in range(60)}      # (past its ends, as at its ends)
cuts = [{}, line(53, 56), line(29, 32)]
INK, MIDTONE = (62, 53, 70, 255), (112, 98, 112, 255)
tiles = []
for n in range(3):
    low, up = cuts[n], cuts[n + 1] if n < 2 else {}
    t = Image.new("RGBA", im.size, (0, 0, 0, 0))
    for x in range(60):
        for y in range(RAIL):
            q = im.getpixel((x, y))
            if not q[3] or (low and y > low.get(x, -1)) or (up and y < up.get(x, 999)): continue
            if (y == low.get(x) or y == up.get(x)) and lum(q) > 120: q = MIDTONE
            t.putpixel((x, y), q)
    # (Only what hangs together side by side: corners of the neighbour's outline go.)
    seen, best = set(), set()
    for s0 in ((x, y) for y in range(RAIL) for x in range(60)):
        if s0 in seen or not t.getpixel(s0)[3]: continue
        part, todo = {s0}, [s0]
        while todo:
            x, y = todo.pop()
            for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if 0 <= q[0] < 60 and 0 <= q[1] < RAIL and q not in part and t.getpixel(q)[3]: part.add(q); todo.append(q)
        seen |= part
        if len(part) > len(best): best = part
    for y in range(RAIL):
        for x in range(60):
            if (x, y) not in best: t.putpixel((x, y), (0, 0, 0, 0))
    b = t.getbbox(); t.crop(b).save(HERE.parents[1] / f"pillow-lot-{n + 1}.png")
    tiles.append(t.crop(b)); print(n + 1, "size", t.crop(b).size, "middle", (b[0] + b[2]) / 2 - MID, "foot up", RAIL - b[3])
# Lying on the trolley's flat rail, not on a pillow: lots 2 and 3 with their underside settled flat (`pillow-lot-<n>-flat.png`).
for n in (1, 2):
    t = tiles[n].copy(); w, h = t.size; foot = {}
    for x in range(w):
        ys = [y for y in range(h) if t.getpixel((x, y))[3]]
        if ys and ys[-1] >= h - 7: foot[x] = ys[-1]
    a, b = min(foot) + 2, max(foot) - 2
    for x in range(a, b + 1):
        y0 = foot.get(x, h - 1)
        up = next((y for y in range(y0, 0, -1) if lum(t.getpixel((x, y))) > 190), y0)
        for y in range(up + 1, h - 1): t.putpixel((x, y), (226, 225, 231, 255) if y < h - 2 else (207, 206, 213, 255))
        t.putpixel((x, h - 1), INK)
    for x in range(w):      # (nothing under the rounded ends)
        if not a <= x <= b and t.getpixel((x, h - 1))[3]: t.putpixel((x, h - 1), (0, 0, 0, 0))
    for y in range(h - 7, h - 1):       # (its sides outlined down to it)
        xs = [x for x in range(w) if t.getpixel((x, y))[3]]
        for x in (xs[0], xs[-1]): t.putpixel((x, y), INK)
    t.save(HERE.parents[1] / f"pillow-lot-{n + 1}-flat.png"); tiles.append(t)
s = Image.new("RGB", (310, 40), (236, 226, 204)); x = 4
for t in tiles: s.paste(t, (x, 36 - t.height), t); x += 60
s.resize((2480, 320), Image.NEAREST).save(HERE / "lots.png")
