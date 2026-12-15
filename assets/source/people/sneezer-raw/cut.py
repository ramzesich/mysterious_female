"""His clips off the set (clips/<name>/NN.png, 96 x 96, he alone, the dryer and the chair left to the game): calm-1, sneeze-2, fresh-2."""
import sys
from collections import deque
from pathlib import Path
from PIL import Image, ImageDraw
HERE = Path(__file__).resolve().parent
PINK = lambda c: c[0] > 205 and 150 < c[1] < 205 and abs(c[1] - c[2]) < 14


def cut(p, name, i):
    im = Image.open(p).convert("RGB"); W, H = im.size; px = im.load(); keep = set()
    for y in range(H):
        for x in range(W):
            r, g, b = px[x, y]
            if g - r > 45 and g - b > 40 and not (r > 130):
                continue
            if r - g > 70 and b - g > 70:
                continue
            if y < 33 and not (name == "sneeze-2" and x > 50):
                continue
            keep.add((x, y))
    if name == "sneeze-2":                              # (the generator's white puffs round his head)
        for x, y in list(keep):
            if min(px[x, y]) > 205 and y < 47 and not any(PINK(px[x + a, y + c]) for a in (-1, 0, 1) for c in (-1, 0, 1)) and (i < 17 or x > 60 or y < 42 or i == 17 and x < 48):
                keep.discard((x, y))
    best, pts = set(), set(keep)
    while pts:
        q = deque([pts.pop()]); s = set(q)
        while q:
            x, y = q.popleft()
            for n in ((x + a, y + c) for a in (-1, 0, 1) for c in (-1, 0, 1)):
                if n in pts:
                    pts.remove(n); s.add(n); q.append(n)
        best = max(best, s, key=len)
    o = Image.new("RGBA", (W, H))
    for x, y in best:
        c = px[x, y]
        o.putpixel((x, y), ((46, 34, 47) if sum(c) < 127 and max(c) < 58 else c) + (255,))
    return o


if __name__ == "__main__":
    furn = Image.open(HERE / "still/furniture.png"); k = 6
    for name in sys.argv[1:] or ("calm-1", "sneeze-2", "fresh-2"):
        out = HERE / "clips" / name; out.mkdir(parents=True, exist_ok=True); fs = sorted((HERE / "gen" / name).glob("*.png")); ims = []
        for i, f in enumerate(fs):
            m = cut(f, name, i); m.save(out / f.name); b = Image.new("RGBA", m.size, (222, 230, 214, 255)); b.alpha_composite(furn); b.alpha_composite(m); ims.append(b.crop((24, 28, 78, 66)))
        s = Image.new("RGB", (5 * 54 * k, -(-len(ims) // 5) * 38 * k)); d = ImageDraw.Draw(s)
        for i, b in enumerate(ims):
            at = (i % 5 * 54 * k, i // 5 * 38 * k); s.paste(b.resize((54 * k, 38 * k), 0).convert("RGB"), at); d.text((at[0] + 4, at[1] + 2), str(i), fill="black")
        s.save(HERE / f"now-{name}.png")
