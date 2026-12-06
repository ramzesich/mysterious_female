"""The tarp stack cut out of its redraw's flat grey (2026-12-06): every pixel nearer the ground's grey than 10 in each
channel is empty; then the largest piece and what it encloses (specks dropped). tryN.png -> cutN.png.

    python assets/source/things/tarp/cut.py 1 2"""
import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent


def cut(src, dst):
    im = Image.open(src).convert("RGBA")
    px = im.load()
    W, H = im.size
    bg = im.getpixel((4, 4))[:3]
    for y in range(H):
        for x in range(W):
            r, g, b, a = px[x, y]
            if all(abs(c - k) <= 10 for c, k in zip((r, g, b), bg)):
                px[x, y] = (0, 0, 0, 0)
    # specks: pieces under 6 px go
    seen = set()
    for y in range(H):
        for x in range(W):
            if px[x, y][3] and (x, y) not in seen:
                stack, piece = [(x, y)], []
                seen.add((x, y))
                while stack:
                    cx, cy = stack.pop()
                    piece.append((cx, cy))
                    for nx, ny in ((cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)):
                        if 0 <= nx < W and 0 <= ny < H and (nx, ny) not in seen and px[nx, ny][3]:
                            seen.add((nx, ny))
                            stack.append((nx, ny))
                if len(piece) < 6:
                    for p in piece:
                        px[p] = (0, 0, 0, 0)
    im.save(dst)
    print(dst.name, im.getbbox())


if __name__ == "__main__":
    for n in sys.argv[1:]:
        cut(HERE / f"try{n}.png", HERE / f"cut{n}.png")
