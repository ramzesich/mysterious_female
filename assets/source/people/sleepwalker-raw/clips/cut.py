"""The sleepwalker's clips cut out of their green ground (row 86, 2026-12-03; the technician's cut.py): green (and the generator's near-greens)
to clear, then specks of under 6 px that touch nothing (the generator's dust, a corner pixel) taken out. Frame 0 is the
input (him in the game's own chair, `../compose.py`).

    python cut.py type-1 turn-1 ...        (from this folder)
raw/<clip>/<i>.png into <clip>/<i>.png.
"""
import sys
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent


def green(c):
    r, g, b, a = c
    return a < 128 or (g > 150 and g > r + 60 and g > b + 60)


def cut(img):
    img = img.convert("RGBA")
    px = img.load()
    W, H = img.size
    for y in range(H):
        for x in range(W):
            if green(px[x, y]):
                px[x, y] = (0, 0, 0, 0)
    seen = set()
    for y in range(H):
        for x in range(W):
            if px[x, y][3] and (x, y) not in seen:
                part, todo = [], [(x, y)]
                seen.add((x, y))
                while todo:
                    cx, cy = todo.pop()
                    part.append((cx, cy))
                    for nx, ny in ((cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1), (cx + 1, cy + 1), (cx - 1, cy - 1), (cx + 1, cy - 1), (cx - 1, cy + 1)):
                        if 0 <= nx < W and 0 <= ny < H and px[nx, ny][3] and (nx, ny) not in seen:
                            seen.add((nx, ny))
                            todo.append((nx, ny))
                if len(part) < 6:
                    for p in part:
                        px[p] = (0, 0, 0, 0)
    return img


if __name__ == "__main__":
    for clip in sys.argv[1:]:
        (HERE / clip).mkdir(exist_ok=True)
        for f in sorted((HERE / "raw" / clip).glob("*.png"), key=lambda p: int(p.stem)):
            cut(Image.open(f)).save(HERE / clip / f.name)
        print(clip, len(list((HERE / clip).glob("*.png"))))
