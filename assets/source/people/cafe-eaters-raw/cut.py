"""The two eaters cut off the green and off the room's own chairs, tables and fruit bowl (`bare.png`): clips/boy.png (with his sundae), clips/man.png, strips of 88 x 80 cells,
the floor on row 72, the table's middle at column 44, unwashed. What hardly moves is frame 0's, so that the sundae and their still parts keep still."""
from pathlib import Path
from PIL import Image
HERE = Path(__file__).resolve().parent
(HERE / "clips").mkdir(exist_ok=True)
INK, GROUND = (46, 34, 47), (0, 177, 64)
dist = lambda a, b: sum(abs(a[i] - b[i]) for i in range(3))
USED = {"boy": ("boy11", 40), "man": ("man1", 165)}
# Where he can be (his chair's back, the table's far half and the bowl stay out).
MINE = {"boy": lambda x, y: y <= 44 and 34 <= x <= 78 or 44 < y <= 70 and (54 if y <= 50 else 49) <= x <= 74,
        "man": lambda x, y: y <= 71 and 4 <= x <= (36 if y <= 44 else 40)}


def parts(im):
    px, seen, out = im.load(), set(), []
    for y in range(80):
        for x in range(88):
            if (x, y) in seen or not px[x, y][3]:
                continue
            st, part = [(x, y)], []
            seen.add((x, y))
            while st:
                a, b = st.pop()
                part.append((a, b))
                for q in ((a + i, b + j) for i in (-1, 0, 1) for j in (-1, 0, 1)):
                    if 0 <= q[0] < 88 and 0 <= q[1] < 80 and q not in seen and px[q][3]:
                        seen.add(q)
                        st.append(q)
            out.append(part)
    return out


def cut(who):
    job, mid = USED[who]
    bare = Image.new("RGB", (88, 80), GROUND)
    bare.paste(Image.open(HERE / "bare.png").convert("RGB"), (44 - mid, 0))
    src = [Image.open(HERE / "gen" / job / f"{i:02d}.png").convert("RGB") for i in range(16)]
    strip = Image.new("RGBA", (88 * 16, 80))
    for k, im in enumerate(src):
        out = Image.new("RGBA", (88, 80))
        for y in range(80):
            for x in range(88):
                p, f, q = im.getpixel((x, y)), src[0].getpixel((x, y)), bare.getpixel((x, y))
                if dist(p, f) < 60:
                    p = f
                if not MINE[who](x, y) or dist(p, GROUND) < 70 or q != GROUND and dist(p, q) < 75:
                    continue
                if p[1] > p[0] + 14 and p[1] > p[2] + 4 and max(p) < 150:         # an outline the green ground got into
                    p = INK
                out.putpixel((x, y), p + (255,))
        for part in parts(out):
            if len(part) < 12:
                for q in part:
                    out.putpixel(q, (0, 0, 0, 0))
        strip.paste(out, (k * 88, 0))
    strip.save(HERE / "clips" / f"{who}.png")


if __name__ == "__main__":
    for w in USED:
        cut(w)
