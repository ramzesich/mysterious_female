"""The bar's three: the raw frames off the green, on each one's own colours, loose specks gone, into clean/<clip>/NN.png; tries/strip.png. The guests' stools, legs and
laps are their stills' own in every frame (rows 59 and down). The bartender's mug stays empty (the generator filled it as he lifted it) and his apron clean.
python clips.py"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
H = Path(__file__).resolve().parent
CLIPS = {"man-cheer": [("man-cheer", i) for i in (12, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12)], "man-eat": [("man-eat", i) for i in range(17)],
         # (Up and back by the same frames: on the way down the beer had gone from the glass.)
         "woman-raise": [("woman-raise", i) for i in (1, 2, 3, 4, 5, 6, 7, 6, 5, 4, 3, 2, 1)], "woman-sip": [("woman-sip", i) for i in (1, 2, 3, 4, 5, 6, 7, 8, 7, 6, 5, 4, 3, 2, 1)],
         "tender-rub": [("tender-rub", i) for i in range(16)], "tender-look": [("tender-look", i) for i in (0, 1, 2, 3, 4, 5, 6, 5, 6, 5, 4, 3, 2, 1)]}
STILL = {n: Image.open(H / f"{n}.png").convert("RGBA") for n in ("man", "woman", "tender")}
MOUTH = {"man": {(120, 36, 34), (40, 12, 16)}, "woman": {(120, 36, 34), (250, 250, 250)}, "tender": set()}
PAL = {n: {p[:3] for p in m.get_flattened_data() if p[3] > 127} | MOUTH[n] for n, m in STILL.items()}
def own(im, who, seen={}):
    im = im.convert("RGB"); o = Image.new("RGBA", im.size)
    for y in range(im.height):
        for x in range(im.width):
            p = im.getpixel((x, y))
            if p[1] - max(p[0], p[2]) > 95: continue     # (the ground's green, not his shirt's)
            k = (who, p)
            if k not in seen: seen[k] = min(PAL[who], key=lambda c: 2 * (c[0] - p[0]) ** 2 + 4 * (c[1] - p[1]) ** 2 + 3 * (c[2] - p[2]) ** 2)
            o.putpixel((x, y), (*seen[k], 255))
    return o
def largest(m):
    px = m.load(); seen = set(); parts = []
    for y in range(m.height):
        for x in range(m.width):
            if px[x, y][3] and (x, y) not in seen:
                st, part = [(x, y)], []; seen.add((x, y))
                while st:
                    a, b = st.pop(); part.append((a, b))
                    for u in (-1, 0, 1):
                        for v in (-1, 0, 1):
                            q = (a + u, b + v)
                            if 0 <= q[0] < m.width and 0 <= q[1] < m.height and px[q][3] and q not in seen: seen.add(q); st.append(q)
                parts.append(part)
    for part in sorted(parts, key=len)[:-1]:
        for q in part: px[q] = (0, 0, 0, 0)
    return m
def specks(m):
    """Single pixels hanging off an outline by a corner (foam, crumbs) taken out."""
    px = m.load()
    for y in range(1, 58):
        for x in range(1, m.width - 1):
            if px[x, y][3] and sum(1 for u in (-1, 0, 1) for v in (-1, 0, 1) if (u or v) and px[x + u, y + v][3]) <= 2 and not any(px[q][3] for q in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))): px[x, y] = (0, 0, 0, 0)
    return m
MUG = {1: (54, 29, 67, 44), 2: (51, 24, 64, 40), 3: (49, 18, 62, 34), 4: (45, 13, 59, 31)}      # (where the lifted mug is, by the take's frame)
def mug(m, i):
    """The beer the generator poured into the lifted mug taken out: its oranges to the glass's pale blues."""
    px = m.load(); x0, y0, x1, y1 = MUG.get(min(i, 4), (0, 0, 0, 0))
    for y in range(y0, y1):
        for x in range(x0, x1):
            r, g, b, a = px[x, y]
            if a and r > b + 60 and b < 62: px[x, y] = (186, 206, 222, 255) if r > 150 else (140, 166, 190, 255)
    return m
def bib(m, k):
    """The cloth's pale ghost left on his apron while the cloth is up at the mug."""
    px = m.load(); cream = (234, 228, 202)
    for y in range(43, 59):
        for x in range(34, 53):
            r, g, b, a = px[x, y]
            if a and min(r, g, b) > 150 and b > r - 22: px[x, y] = (*cream, 255)
    return m
def main():
    rows = []
    for c, fr in CLIPS.items():
        who = c.split("-")[0]; d = H / "clean" / c; d.mkdir(parents=True, exist_ok=True); [q.unlink() for q in d.glob("*.png")]; row = []
        for k, (t, i) in enumerate(fr):
            raw = Image.open(H / "raw" / t / f"{i:02d}.png")
            m = largest(own(raw, who))
            if who != "tender":
                m.paste((0, 0, 0, 0), (0, 59, 88, 88)); m.paste(STILL[who].crop((0, 59, 88, 88)), (0, 59))
            elif t == "tender-look": m = mug(m, i)
            elif 4 <= i <= 12: m = bib(m, i)
            m = specks(m); m.save(d / f"{k:02d}.png"); row.append(m)
        print(c, len(row), "x", min(m.getbbox()[0] for m in row), max(m.getbbox()[2] for m in row), "top", min(m.getbbox()[1] for m in row), "foot", {m.getbbox()[3] for m in row}); rows.append((c, row))
    S = 3; w, h = 56, 84; n = max(len(r) for _, r in rows); o = Image.new("RGB", (n * w * S, len(rows) * h * S), (225, 212, 190)); g = ImageDraw.Draw(o)
    for j, (c, r) in enumerate(rows):
        for k, m in enumerate(r):
            q = m.crop((20, 2, 20 + w, 2 + h)).resize((w * S, h * S), 0); o.paste(q, (k * w * S, j * h * S), q); g.text((k * w * S + 3, j * h * S), f"{c} {k}", fill=(150, 0, 0), font=ImageFont.load_default(14))
    o.save(H / "tries/strip.png"); print(o.size)
if __name__ == "__main__": main()
