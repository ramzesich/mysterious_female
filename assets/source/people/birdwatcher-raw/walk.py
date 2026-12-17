"""His walk with the binoculars up (raw/walk-b, PixMiniMax, twelve frames, two steps): cut off its grounds (the clip's ground turns from green to grey),
from the belt up his own still (up.png) at each frame's rise, so that his head, arm and binoculars never change; his legs in the still's own colours.
-> clean/walk/00.png ... 11.png (72 x 72, the still's place at 4, 6); prints each frame's rise and his shoes' places."""
from collections import deque
from pathlib import Path
from PIL import Image
H = Path(__file__).resolve().parent
up = Image.open(H / "up.png").convert("RGBA")
still = Image.new("RGBA", (72, 72), (0, 0, 0, 0)); still.alpha_composite(up, (4, 6))
PAL = sorted({p[:3] for p in up.crop((0, 38, 64, 64)).get_flattened_data() if p[3]})      # (his legs' own colours)
INK = min(PAL, key=sum)
BELT = 43                                   # the vest's lowest row on the 72 px canvas
def dist(a, b): return sum((x - y) ** 2 for x, y in zip(a, b))
def cut(im):
    W, HH = im.size; px = im.load()
    grounds = [(0, 200, 0)] + [px[W - 1, 0][:3], px[0, 0][:3]]
    isbg = lambda c: min(dist(c, g) for g in grounds) < 400
    out = im.copy(); op = out.load(); seen = set()
    q = deque([(x, y) for x in range(W) for y in (0, HH - 1)] + [(x, y) for y in range(HH) for x in (0, W - 1)])
    while q:
        x, y = q.popleft()
        if (x, y) in seen or not (0 <= x < W and 0 <= y < HH) or not isbg(px[x, y][:3]): continue
        seen.add((x, y)); op[x, y] = (0, 0, 0, 0); q.extend(((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)))
    for y in range(HH):                     # (between his legs: a closed patch of the ground)
        for x in range(W):
            if op[x, y][3] and y > BELT + 12 and isbg(px[x, y][:3]): op[x, y] = (0, 0, 0, 0)
    return out
if __name__ == "__main__":
    (H / "clean/walk").mkdir(parents=True, exist_ok=True)
    for old in (H / "clean/walk").glob("*.png"): old.unlink()
    for i in range(1, 13):
        c = cut(Image.open(H / f"raw/walk-b/{i:02d}.png").convert("RGBA")); cp = c.load(); sp = still.load()
        def off(dx, dy):
            return sum(dist(sp[x, y][:3], cp[x + dx, y + dy][:3]) if cp[x + dx, y + dy][3] else 60000 for y in range(8, 40) for x in range(20, 56) if sp[x, y][3])
        dx, dy = min(((a, b) for a in range(-2, 3) for b in range(-4, 5)), key=lambda t: off(*t))
        o = Image.new("RGBA", (72, 72), (0, 0, 0, 0)); p = o.load()
        for y in range(72):
            for x in range(72):
                sx, sy = x, y - dy
                if sy <= BELT:
                    if 0 <= sy and sp[sx, sy][3]: p[x, y] = sp[sx, sy]
                elif 0 <= x + dx < 72 and cp[x + dx, y][3]: p[x, y] = min(PAL, key=lambda g: dist(g, cp[x + dx, y][:3])) + (255,)
        seen = set()                        # (loose specks off; his outline closed where the generator left it open)
        for y in range(72):
            for x in range(72):
                if not p[x, y][3] or (x, y) in seen: continue
                part, q = [], [(x, y)]
                while q:
                    a, b = q.pop()
                    if (a, b) in seen or not (0 <= a < 72 and 0 <= b < 72) or not p[a, b][3]: continue
                    seen.add((a, b)); part.append((a, b)); q += [(a + k, b + l) for k in (-1, 0, 1) for l in (-1, 0, 1)]
                if len(part) < 40:
                    for a, b in part: p[a, b] = (0, 0, 0, 0)
        edge = [(x, y) for y in range(BELT + dy + 1, 72) for x in range(1, 71) if p[x, y][3] and sum(p[x, y][:3]) > 190
                and any(not p[a, b][3] for a, b in ((x - 1, y), (x + 1, y), (x, min(71, y + 1))))]
        for x, y in edge: p[x, y] = INK + (255,)
        low = max(y for y in range(72) if any(p[x, y][3] for x in range(72)))
        if low < 67:                        # (his planted foot on the floor in every frame: a row or two of his shorts said over, his body where it was)
            at = BELT + dy + 5; part = o.crop((0, at, 72, 72)); k = 67 - low
            o.paste((0, 0, 0, 0), (0, at + k, 72, 72)); o.paste(part.crop((0, 0, 72, 72 - at - k)), (0, at + k))
            for j in range(k): o.paste(part.crop((0, 0, 72, 1)), (0, at + j))
        o.save(H / f"clean/walk/{i - 1:02d}.png")
        low = max(y for y in range(72) if any(p[x, y][3] for x in range(72)))
        runs = []; row = [x for x in range(72) if any(p[x, yy][3] for yy in (low, low - 1))]
        for x in row:
            if runs and x == runs[-1][1] + 1: runs[-1][1] = x
            else: runs.append([x, x])
        print(i, "shift", (dx, dy), "lowest", low, "on the floor", runs)
    ims = [Image.open(H / f"clean/walk/{i:02d}.png") for i in range(12)]
    s = Image.new("RGBA", (6 * 72, 144), (150, 190, 215, 255))
    for i, m in enumerate(ims): s.alpha_composite(m, (i % 6 * 72, i // 6 * 72))
    s.resize((s.width * 4, s.height * 4), Image.NEAREST).save(H / "tries/walk-clean.png")
