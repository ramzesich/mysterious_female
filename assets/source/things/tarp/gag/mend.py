"""Mends to CB's frames (2026-12-06), after cut.py, in place on frames/<clip>-N.png: a loose small piece (under 40 px)
of the rope's brown (the generator's frayed rope end come off the cloth's tip, off-b 5, 6, 8, 10) is taken out and drawn
again as a rope from the cloth's nearest pixel to where it was, as ../mend.py does for the round; a loose small piece of
the cloth's khaki is taken out.

    python assets/source/things/tarp/gag/mend.py"""
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROPE_D, ROPE_L = (82, 55, 35, 255), (142, 106, 72, 255)
KHAKI = (150, 145, 102)


def pieces(im):
    px = im.load()
    W, H = im.size
    seen, out = set(), []
    for y in range(H):
        for x in range(W):
            if px[x, y][3] and (x, y) not in seen:
                st, pc = [(x, y)], []
                seen.add((x, y))
                while st:
                    a, b = st.pop()
                    pc.append((a, b))
                    for nx in (a - 1, a, a + 1):
                        for ny in (b - 1, b, b + 1):
                            if 0 <= nx < W and 0 <= ny < H and (nx, ny) not in seen and px[nx, ny][3]:
                                seen.add((nx, ny))
                                st.append((nx, ny))
                out.append(pc)
    return out


def mean(im, pc):
    return tuple(sum(im.getpixel(q)[c] for q in pc) / len(pc) for c in range(3))


def mend(path):
    im = Image.open(path).convert("RGBA")
    ps = sorted(pieces(im), key=len, reverse=True)
    big = [p for p in ps if len(p) >= 40]
    if not big:
        return 0
    cloth = min(big, key=lambda p: sum((a - b) ** 2 for a, b in zip(mean(im, p), KHAKI)))
    n = 0
    for pc in ps:
        if len(pc) >= 40:
            continue
        r, g, b = mean(im, pc)
        for q in pc:
            im.putpixel(q, (0, 0, 0, 0))
        n += 1
        if r > g > b and r - b > 30 and r < 175:
            cx, cy = sum(q[0] for q in pc) / len(pc), sum(q[1] for q in pc) / len(pc)
            far = max(pc, key=lambda q: (q[0] - cx) ** 2 + (q[1] - cy) ** 2)
            near = min(cloth, key=lambda q: (q[0] - cx) ** 2 + (q[1] - cy) ** 2)
            end = (round(cx), round(cy))
            d = ImageDraw.Draw(im)
            d.line([near, end], fill=ROPE_D, width=2)
            d.line([near, end], fill=ROPE_L, width=1)
            d.line([end, far], fill=ROPE_D, width=1)
    im.save(path)
    return n


if __name__ == "__main__":
    for p in sorted((HERE / "frames").glob("*.png")):
        k = mend(p)
        if k:
            print(p.name, k)
