"""The two tries mended by hand: what was white on the cafe's pale wall and lost there (the spoon's handle, the banana's flesh) given a tone or an outline, and the
outlines the green ground got into made ink again: gen/pair-<n>.png to gen/mended-<n>.png, green the plain (0, 177, 64)."""
from pathlib import Path
from PIL import Image
HERE = Path(__file__).resolve().parent / "gen"
INK, STEEL, EDGE = (46, 34, 47), (127, 138, 150), (120, 92, 62)
FLESH, FLESH_LIT = (238, 208, 128), (252, 234, 170)
dist = lambda a, b: sum(abs(a[i] - b[i]) for i in range(3))


def mend(n):
    im = Image.open(HERE / f"pair-{n}.png").convert("RGB")
    ground = im.getpixel((0, 0))
    for y in range(80):
        for x in range(208):
            p = im.getpixel((x, y))
            if dist(p, ground) < 62:
                im.putpixel((x, y), (0, 177, 64))
            elif p[1] > p[0] + 14 and p[1] > p[2] + 4 and max(p) < 135:
                im.putpixel((x, y), INK)
    px = im.load()
    if n == 1:
        for y in range(36, 40):
            px[54, y], px[53, y] = STEEL, INK
        px[54, 44] = px[54, 45] = STEEL
        for y in range(34, 38):
            px[151, y] = EDGE
        for y in range(33, 38):
            px[154, y] = EDGE
        px[153, 33] = (240, 234, 220)
        px[152, 32] = px[153, 32] = EDGE
        for y in range(33, 38):
            px[152, y], px[153, y] = FLESH, FLESH_LIT
        px[41, 13] = px[42, 14] = (0, 177, 64)             # (the cherry's stalk in one piece, on the cherry)
        px[43, 15] = px[42, 14] = INK
    else:
        for y in range(36, 43):
            px[52, y], px[51, y] = STEEL, INK
        for y in range(34, 38):
            px[149, y] = EDGE
        for y in range(33, 38):
            px[152, y] = EDGE
        px[150, 33] = px[151, 32] = EDGE
        for y in range(33, 38):
            px[151, y] = FLESH_LIT
            if y > 33:
                px[150, y] = FLESH
        for y in range(28, 44):                            # (green in his cheek and ear)
            for x in range(57, 64):
                if px[x, y] != (0, 177, 64) and px[x, y] != INK and px[x, y][1] >= px[x, y][0] - 4 and max(px[x, y]) > 90:
                    px[x, y] = (214, 152, 122)
    im.save(HERE / f"mended-{n}.png")


for k in (1, 2):
    mend(k)
