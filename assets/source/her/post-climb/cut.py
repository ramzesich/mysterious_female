"""Her frames cut out of the green set (2026-12-03): a pixel is the set's when green leads its other two channels by more
than 40, else hers; then her largest piece only, so that specks the generator left in the set go.
  python assets/source/her/post-climb/cut.py <try folder>   (writes cut-NN.png beside each frame)"""
import sys
from pathlib import Path
from PIL import Image


def cut(im):
    im = im.convert("RGBA"); px = im.load(); w, h = im.size
    mine = [[False] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            mine[y][x] = a > 0 and not (g - max(r, b) > 40)
    seen, best = set(), []
    for y in range(h):
        for x in range(w):
            if mine[y][x] and (x, y) not in seen:
                stack, part = [(x, y)], []
                seen.add((x, y))
                while stack:
                    cx, cy = stack.pop(); part.append((cx, cy))
                    for nx, ny in ((cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)):
                        if 0 <= nx < w and 0 <= ny < h and mine[ny][nx] and (nx, ny) not in seen:
                            seen.add((nx, ny)); stack.append((nx, ny))
                if len(part) > len(best):
                    best = part
    out = Image.new("RGBA", im.size, (0, 0, 0, 0)); op = out.load()
    for x, y in best:
        op[x, y] = px[x, y][:3] + (255,)
    return out


if __name__ == "__main__":
    d = Path(sys.argv[1])
    for f in sorted(d.glob("[0-9][0-9].png")):
        cut(Image.open(f)).save(d / f"cut-{f.stem}.png")
    print("cut", d)
