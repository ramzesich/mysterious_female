"""The tai chi three's clips: fetched (--fetch), cut off the green, set back on each one's approved colours, into raw/ and clean/<label>-<clip>/;
tries/strip-<clip>.png. python clips.py [--fetch]"""
import sys, urllib.request
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
H = Path(__file__).resolve().parent; font = ImageFont.load_default(16)
JOBS = {
    ("12AB", "arms"): ("54c584a9-2a3c-490d-9f2d-fb7b01e45af7", 12), ("12AC", "arms"): ("787060fa-f704-4e5f-9aa5-e6019d503bf2", 12), ("12AD", "arms"): ("ab8686f1-6bf7-4c9b-af13-38b435e3ad79", 12),
    ("12AB", "step"): ("877cc530-45d6-4df9-a037-82ef32fac3df", 12), ("12AC", "step"): ("343abc9e-b9a9-4c2a-aaad-f2bd7f04f65c", 12), ("12AD", "step"): ("0dfca5d6-ab58-4079-9fea-e6b9feebe707", 12),
    ("12AB", "hold"): ("de261f34-a85d-43c4-964a-a7ca6914c942", 8), ("12AC", "hold"): ("3bbc36fb-98c3-4a98-84f4-2a160dc24477", 8), ("12AD", "hold"): ("cfd571a3-ff49-47e6-94f2-4e80d2dfdc7b", 8),
    ("12AB", "slow"): ("baac04f7-b771-4902-a99d-b6235037f28c", 12), ("12AC", "slow"): ("50827e34-06a5-4342-a0a9-ff56f11beae9", 12),
    ("12AD", "slow"): ("5652337a-79fa-4f0f-9aff-f53e8c77009f", 12),
    ("12AC", "wobble"): ("f878f47e-5ea3-4845-bffd-b512aa500fb2", 16),
}
PAL = {}
def pal(l):
    if l not in PAL:
        PAL[l] = {p[:3] for f in (f"pose-{l}.png", f"rail-{l}.png", f"sets/{l}-east.png") for p in Image.open(H / f).convert("RGBA").get_flattened_data() if p[3]}
    return PAL[l]
def clean(im, l):
    im = im.convert("RGB"); o = Image.new("RGBA", im.size); near = {}
    for y in range(im.height):
        for x in range(im.width):
            p = im.getpixel((x, y))
            if p[1] > p[0] + 34 and p[1] > p[2] + 34: continue
            if p not in near: near[p] = min(pal(l), key=lambda c: 2 * (c[0] - p[0]) ** 2 + 4 * (c[1] - p[1]) ** 2 + 3 * (c[2] - p[2]) ** 2)
            o.putpixel((x, y), (*near[p], 255))
    return o
def mend(m, l, c, log):
    """Specks apart from the figure gone; the young woman's teal only where her top is; each frame's lowest row on the floor (row 75)."""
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
        log.append(f"{len(part)} px apart at {part[0]}")
        for q in part: px[q] = (0, 0, 0, 0)
    if l == "12AD":
        for y in range(48, m.height):
            for x in range(m.width):
                p = px[x, y]
                if p[3] and p[1] > p[0] + 30 and p[2] > p[0] + 30 and p[1] > 70 and not (p[:3] == (63, 83, 112)):
                    log.append(f"teal at {(x, y)}"); near = [px[x + u, y + v] for u, v in ((-1, 0), (1, 0), (0, -1), (0, 1)) if px[x + u, y + v][3] and px[x + u, y + v][1] <= px[x + u, y + v][0] + 30]; px[x, y] = near[0] if near else (40, 30, 40, 255)
    b = m.getbbox(); d = 76 - b[3]
    if d: log.append(f"down {d}"); n = Image.new("RGBA", m.size); n.paste(m, (0, d)); m = n
    return m
def main():
    for (l, c), (job, n) in JOBS.items():
        d = H / "raw" / f"{l}-{c}"; d.mkdir(parents=True, exist_ok=True)
        for i in range(n + 1):
            f = d / f"{i:02d}.png"
            if "--fetch" in sys.argv and not f.exists():
                r = urllib.request.Request(f"https://api.pixellab.ai/mcp/images/{job}/download?index={i}", headers={"User-Agent": "Mozilla/5.0"}); f.write_bytes(urllib.request.urlopen(r).read())
        k = H / "clean" / f"{l}-{c}"; k.mkdir(parents=True, exist_ok=True); lows = []
        for i in range(n + 1):
            log = []; m = mend(clean(Image.open(d / f"{i:02d}.png"), l), l, c, log); print("  ", l, c, i, log) if log else None; m.save(k / f"{i:02d}.png"); lows.append(m.getbbox())
        print(l, c, "top, foot:", [(b[1], b[3]) for b in lows])
    S = 3
    for c in ("arms", "step", "hold", "wobble", "slow"):
        ls = [l for l, k in JOBS if k == c]; n = JOBS[(ls[0], c)][1] + 1; o = Image.new("RGB", (n * 64 * S, len(ls) * 72 * S), (176, 212, 232)); g = ImageDraw.Draw(o)
        for j, l in enumerate(ls):
            for i in range(n):
                m = Image.open(H / "clean" / f"{l}-{c}" / f"{i:02d}.png").crop((12, 8, 76, 80)).resize((64 * S, 72 * S), 0); o.paste(m, (i * 64 * S, j * 72 * S), m); g.text((i * 64 * S + 3, j * 72 * S + 2), f"{l} {i}", fill=(150, 0, 0), font=font)
            g.line((0, (j * 72 + 68) * S, o.width, (j * 72 + 68) * S), fill=(90, 70, 60))
        o.save(H / f"tries/strip-{c}.png")
if __name__ == "__main__": main()
