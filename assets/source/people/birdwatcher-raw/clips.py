"""His other clips cut off their green (raw/level, raw/offer, raw/joy), their colours his stills' own. In the joy the binoculars came twice as wide as the pair
on his chest (12AA, the size the user calls the right one): the approved pair's own pixels in their place. -> clean/<clip>/, and tries/joy-sizes.png."""
from collections import deque
from pathlib import Path
from PIL import Image, ImageDraw
H = Path(__file__).resolve().parent
def on72(n):
    o = Image.new("RGBA", (72, 72), (0, 0, 0, 0)); o.alpha_composite(Image.open(H / n).convert("RGBA"), (4, 6)); return o
hung, up, offer = on72("tries/12AA-east.png"), on72("up.png"), on72("offer.png")
PAL = sorted({p[:3] for im in (hung, up, offer) for p in im.get_flattened_data() if p[3]})
dist = lambda a, b: sum((x - y) ** 2 for x, y in zip(a, b))
green = lambda c: c[1] > 90 and c[1] > c[0] + 45 and c[1] > c[2] + 45
def cut(im):
    o = Image.new("RGBA", im.size, (0, 0, 0, 0))
    for y in range(72):
        for x in range(72):
            c = im.getpixel((x, y))[:3]
            if not green(c): o.putpixel((x, y), min(PAL, key=lambda g: dist(g, c)) + (255,))
    seen = set()
    for y in range(72):
        for x in range(72):
            if (x, y) in seen or not o.getpixel((x, y))[3]: continue
            part, q = [], [(x, y)]
            while q:
                a, b = q.pop()
                if (a, b) in seen or not (0 <= a < 72 and 0 <= b < 72) or not o.getpixel((a, b))[3]: continue
                seen.add((a, b)); part.append((a, b)); q += [(a + k, b + l) for k in (-1, 0, 1) for l in (-1, 0, 1)]
            if len(part) < 40:
                for p in part: o.putpixel(p, (0, 0, 0, 0))
    return o
neutral = lambda p: p[3] and max(p[:3]) < 110 and max(p[:3]) - min(p[:3]) < 26
skin = lambda p: p[3] and p[0] > 150 and p[0] - p[2] > 45 and p[0] - p[1] > 35
PAIR = [(x, y) for y in range(29, 39) for x in range(39, 46) if hung.getpixel((x, y))[3] and neutral(hung.getpixel((x, y)))]
RISE = {2: 1, 3: 1, 4: -1, 5: -3, 6: -3, 7: 1, 8: 1, 9: -1, 10: -3, 11: -3}       # (the line under his vest, px down from the still's, by eye on 4x)
def back(o, row):
    """His vest's back edge, the rows over that line."""
    return sorted(min(x for x in range(72) if o.getpixel((x, y))[3]) for y in range(row - 6, row))[3]
def patches(o, row=43):
    """Small spots of skin in the middle of his clothes (the generator's), the cloth's own colour again."""
    seen = set()
    for y in range(26, 56):
        for x in range(20, 56):
            if (x, y) in seen or not skin(o.getpixel((x, y))): continue
            part, q, near = [], [(x, y)], []
            while q:
                a, b = q.pop()
                if (a, b) in seen: continue
                p = o.getpixel((a, b))
                if not skin(p):
                    near.append(p); continue
                seen.add((a, b)); part.append((a, b)); q += [(a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1)]
            cloth = [p for p in near if p[3] and sum(p[:3]) > 190]
            if len(part) <= 14 and max(b for a, b in part) < row + 7 and len(cloth) >= 0.6 * len(near):
                c = max(set(cloth), key=cloth.count)
                for q_ in part: o.putpixel(q_, c)
    return o
def mend(o, dy):
    """The wide pair off; the vest's front and the approved pair from the still, where this frame has his body."""
    dx = back(o, 43 + dy) - back(up, 43)
    n = o.copy()
    hands = [(x, y) for y in range(16, 40) for x in range(38, 60) if skin(o.getpixel((x, y)))]
    foot = max(y for x, y in hands if x > 41 + dx)
    box = [(x, y) for y in range(foot - 5, 43 + dy) for x in range(37 + dx, 56) if o.getpixel((x, y))[3]]
    for x, y in box:                                    # (all that is in front of the vest under his hands, but the hands)
        p = o.getpixel((x, y))
        if skin(p): continue
        if x >= 43 + dx or neutral(p) or min(p[:3]) > 190:
            s = hung.getpixel((x - dx, y - dy)) if 0 <= x - dx < 72 else (0, 0, 0, 0)
            n.putpixel((x, y), s if s[3] else (0, 0, 0, 0))
    for x, y in PAIR:
        if not skin(o.getpixel((x + dx, y + dy))): n.putpixel((x + dx, y + dy), hung.getpixel((x, y)))
    ink = min(PAL, key=sum) + (255,)
    for y in range(foot - 14, 43 + dy):                 # (his hands' and his vest's outline closed again where the wide pair had been it)
        for x in range(40 + dx, 60):
            p = n.getpixel((x, y))
            if p[3] and sum(p[:3]) > 190:
                for a, b in ((x + 1, y), (x, y + 1), (x, y - 1)):
                    if not n.getpixel((a, b))[3]: n.putpixel((a, b), ink)
    return n, (dx, dy)
if __name__ == "__main__":
    out, joy = {}, []
    for name, idx in (("level", range(9)), ("offer", (0, 1, 2, 3, 5, 6, 7, 8)), ("joy", range(17))):
        d = H / "clean" / name; d.mkdir(parents=True, exist_ok=True)
        for old in d.glob("*.png"): old.unlink()
        for k, i in enumerate(idx):
            c = patches(cut(Image.open(H / f"raw/{name}/{i:02d}.png").convert("RGBA")), 43 + (RISE.get(i, 0) if name == "joy" else 0))
            if name == "joy" and 2 <= i <= 11:
                m, at = mend(c, RISE[i]); joy.append((c, m)); print("joy", i, at); c = m
            c.save(d / f"{k:02d}.png")
    z = Image.new("RGBA", (10 * 44, 3 * 72), (150, 190, 215, 255))
    for k, (a, m) in enumerate(joy):
        z.alpha_composite(a.crop((20, 0, 64, 72)), (k * 44, 0)); z.alpha_composite(m.crop((20, 0, 64, 72)), (k * 44, 72))
    z.alpha_composite(hung.crop((20, 0, 64, 72)), (0, 144))
    z = z.resize((z.width * 4, z.height * 4), Image.NEAREST); g = ImageDraw.Draw(z)
    for t, y in (("A  as generated: the binoculars twice as wide", 2), ("B  the pair on his chest, its own pixels", 290), ("12AA, approved", 578)): g.text((6, y), t, fill=(150, 0, 0), font_size=20)
    z.save(H / "tries/joy-sizes.png")
