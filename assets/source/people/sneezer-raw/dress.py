"""The stations cleaned (11DM): one dressing table for both, its drawers, seams and handles by rule, its frame, glass and bottles the try's own; the client
in her chair and the chair empty, each cut off it. Into still/: table.png, client.png, chair.png (112 x 96, the floor on row 88), 4 times beside each other in now.png."""
from collections import deque
from pathlib import Path
from PIL import Image, ImageDraw
import station as T
HERE = Path(__file__).resolve().parent
INK, MINT, LIT, SHADE = (49, 36, 44), (124, 171, 147), (146, 190, 167), (100, 146, 126)
CHROME, WHITE = (178, 186, 190), (236, 236, 232)
OPEN = lambda p: Image.open(HERE / f"gen/{p}.png").convert("RGB")


def table():
    a, e = OPEN("station-2"), OPEN("empty-2")
    im = T.rough(False).convert("RGB"); im.paste(a.crop((31, 12, 90, 59)), (31, 12))
    e2 = e.crop((35, 12, 72, 54)); im.paste(e2, (35, 12))          # (the glass and the frame behind her, off the empty one)
    d = ImageDraw.Draw(im); g = T.GREEN[:3]
    # the mirror: frame lit from above, glass in three tones, the counter's white whole
    d.rectangle((35, 12, 85, 53), fill=INK); d.rectangle((36, 13, 84, 52), fill=CHROME)
    d.line((36, 13, 84, 13), fill=(214, 220, 222)); d.line((36, 13, 36, 52), fill=(214, 220, 222)); d.line((84, 14, 84, 52), fill=(142, 150, 158))
    d.rectangle((41, 18, 79, 53), fill=INK); d.rectangle((42, 19, 78, 52), fill=(163, 205, 217))
    d.rectangle((42, 19, 78, 20), fill=(138, 180, 196)); d.line((42, 19, 42, 52), fill=(138, 180, 196))
    for k in range(22):
        for w, c in ((0, (210, 234, 238)), (5, (188, 220, 228))):
            n = 3 if w == 0 else 1
            for j in range(n):
                d.point((48 + k + j + w, 46 - k), fill=c)
    for y in (19, 27, 35, 43):
        for x in (38, 81):
            d.rectangle((x - 1, y - 1, x + 2, y + 2), fill=(206, 206, 190)); d.rectangle((x, y, x + 1, y + 1), fill=(255, 241, 190))
    d.rectangle((31, 54, 89, 58), fill=INK); d.rectangle((32, 55, 88, 57), fill=WHITE); d.line((32, 57, 88, 57), fill=(204, 206, 204))
    # the drawers: two and three, a lit edge over a shaded one, a chrome handle in the middle of each
    d.rectangle((33, 59, 87, 87), fill=INK)
    for x0, x1 in ((34, 59), (61, 86)):
        for y0, y1 in ((59, 67), (69, 77), (79, 86)):
            d.rectangle((x0, y0, x1, y1), fill=MINT); d.line((x0, y0, x1, y0), fill=SHADE if y0 == 59 else LIT); d.line((x0, y1, x1, y1), fill=SHADE)
            m = (x0 + x1) // 2
            d.line((m - 3, y0 + 4, m + 4, y0 + 4), fill=WHITE); d.line((m - 3, y0 + 5, m + 4, y0 + 5), fill=(92, 104, 108))
    # the bottles and the brush, from the try
    ref = (g, CHROME, INK)
    for x in range(72, 90):
        for y in range(43, 54):
            c = a.getpixel((x, y))
            if x < 86 and y < 47 and min(c) > 120 and max(c) - min(c) < 30:
                continue
            if c[1] > 140 and c[1] - c[0] > 100:
                continue
            if 78 <= x <= 79 and y < 53:
                c = (46, 44, 52) if y > 46 else None
            if c and c[1] - max(c[0], c[2]) > 12:
                continue
            if c and not (min(c) > 165 and max(c) - min(c) < 20 and not (74 <= x <= 76)):
                im.putpixel((x, y), c)
    out = im.convert("RGBA"); px = out.load()
    for y in range(96):
        for x in range(112):
            if px[x, y][1] - px[x, y][0] > 100 and px[x, y][1] - px[x, y][2] > 70 or y > 87:
                px[x, y] = (0, 0, 0, 0)
    return out


def part(keep):
    """The largest piece of what `keep(x, y, colour)` says, 8 ways, as a set of points."""
    pts = {(x, y) for y in range(96) for x in range(112) if keep(x, y)}
    best = set()
    while pts:
        q = deque([pts.pop()]); s = set(q)
        while q:
            x, y = q.popleft()
            for n in ((x + i, y + j) for i in (-1, 0, 1) for j in (-1, 0, 1)):
                if n in pts:
                    pts.remove(n); s.add(n); q.append(n)
        best = max(best, s, key=len)
    return best


def off(a):
    ref = T.rough(False).convert("RGB")
    flat = [INK, MINT, (163, 205, 217), (178, 186, 190), (236, 236, 232), (3, 170, 66), (255, 240, 190), (210, 234, 238), (200, 232, 234)]
    def keep(x, y):
        c = a.getpixel((x, y)); r = ref.getpixel((x, y))
        if y > 87 or x >= 84 or (x >= 70 and y < 54):
            return False
        if (43 <= x <= 44 and y == 73) or (44 <= x <= 49 and y == 83) or (70 <= x <= 74 and 61 <= y <= 62) or (36 <= y <= 0):
            return False
        near = lambda p, q: sum(abs(p[k] - q[k]) for k in range(3))
        if near(c, r) < 60 or (c[1] - c[0] > 25 and c[1] > 90):
            return False
        if 42 <= x <= 67 and 57 <= y <= 75:
            return near(c, MINT) > 60 and near(c, (236, 236, 232)) > 40
        if r == T.INK[:3] and near(c, INK) < 40:
            return False
        if x < 41 or (y < 34):
            return False
        return True
    s = part(keep); o = Image.new("RGBA", a.size)
    for x, y in s:
        o.putpixel((x, y), a.getpixel((x, y)) + (255,))
    # (what her outline encloses is hers: specks of the glass's colour in her cape; the ground's green on the edges goes)
    for x, y in [(x, y) for x in range(1, 111) for y in range(1, 95) if not o.getpixel((x, y))[3]]:
        n = [o.getpixel((x + i, y + j)) for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))]
        if sum(1 for q in n if q[3]) >= 3 and all(not q[3] or (q[2] > 150 and q[0] > 120) for q in n):
            o.putpixel((x, y), next(q for q in n if q[3]))
    for x in range(112):
        for y in range(96):
            q = o.getpixel((x, y))
            if q[3] and q[1] - max(q[0], q[2]) > 12:
                o.putpixel((x, y), (0, 0, 0, 0))
    return o


if __name__ == "__main__":
    (HERE / "still").mkdir(exist_ok=True)
    t, c, e = table(), off(OPEN("station-2")), off(OPEN("empty-2"))
    # (the empty chair came flat: its padding in the client's chair's tones, its arm's chrome and its seat's foot from hers)
    inside = [(x, y) for x in range(1, 111) for y in range(1, 78) if e.getpixel((x, y))[3] and max(e.getpixel((x, y))[:3]) < 60
              and all(e.getpixel((x + i, y + j))[3] for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)))]
    for p in inside:
        e.putpixel(p, (64, 60, 62, 255))
    for x in range(44, 67):
        for y in range(66, 77):
            q = c.getpixel((x, y))
            if q[3] and max(q[:3]) - min(q[:3]) < 16 and (y < 68 or y > 69 or max(q[:3]) > 90):
                e.putpixel((x, y), q)
    for n, im in (("table", t), ("client", c), ("chair", e)):
        im.save(HERE / f"still/{n}.png")
    o = Image.new("RGBA", (112 * 4, 96), (222, 230, 214, 255))
    for k, ims in enumerate(((t,), (t, c), (t, e), (c,))):
        for im in ims:
            o.alpha_composite(im, (112 * k, 0))
    o.resize((1792, 384), 0).convert("RGB").save(HERE / "now.png")
