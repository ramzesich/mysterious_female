"""The two diners cut off the green and off the room's own chairs and tables (`bare.png`, drawn at the same places): clips/man.png, clips/lady.png, strips of
88 x 80 cells, the floor on row 72, the table's middle at column 44; with their plates, to be laid over the game's own furniture. What hardly moves is frame 0's,
so that the heap, the plates and the furniture's edge keep still."""
import sys
from pathlib import Path
from PIL import Image
HERE = Path(__file__).resolve().parent
(HERE / "clips").mkdir(exist_ok=True)
dist = lambda a, b: abs(a[0] - b[0]) + abs(a[1] - b[1]) + abs(a[2] - b[2])
green = lambda p: p[1] > 90 and p[1] - p[0] > 60 and p[1] - p[2] > 40


def parts(im):
    seen, out = set(), []
    for y in range(80):
        for x in range(88):
            if (x, y) in seen or not im.getpixel((x, y))[3]:
                continue
            st, part = [(x, y)], []
            seen.add((x, y))
            while st:
                a, b = st.pop()
                part.append((a, b))
                for i in (-1, 0, 1):
                    for j in (-1, 0, 1):
                        q = (a + i, b + j)
                        if 0 <= q[0] < 88 and 0 <= q[1] < 80 and q not in seen and im.getpixel(q)[3]:
                            seen.add(q)
                            st.append(q)
            out.append(part)
    return out


INK = (46, 34, 47)
LEAF = ["..............",
        ".......ddd....",
        "...ddddllgd...",
        "..dlllgggggd..",
        "isssssssssssss",
        ".iwwwwwwwwwwi."]
LEAF_INK = {"d": (36, 92, 40), "l": (150, 208, 84), "g": (98, 168, 64), "s": (155, 171, 178), "w": (250, 250, 250), "i": INK}


def man(x, y, p):
    """Whether a pixel of the man's picture is his or his plate's: by the places measured on it (his chair, drawn 3 px forward, and the table stay out)."""
    if y <= 44:
        return x >= 10
    if y <= 49:
        return 11 <= x <= 23
    if y <= 57:
        return 11 <= x <= 35
    red = p[0] > 110 and p[1] < 80 and p[2] < 90 and p[0] - p[1] > 60
    return 25 <= x <= (34 if y <= 66 else 37) and not (y > 65 and red)


def lady(x, y, p):
    if y <= 44:
        return 30 <= x <= 72
    tan = p[0] - p[2] > 40 and p[0] > 120
    if y <= 49:
        return 60 <= x <= 71 and not (x < 64 and tan) or 55 <= x < 60 and p[2] > p[1] + 8
    if y <= 57:
        return 48 <= x <= 71
    return 48 <= x <= 60


def cut(name, x0, mine):
    bare = Image.open(HERE / "bare.png").convert("RGBA").crop((x0, 0, x0 + 88, 80))
    for y in range(80):
        for x in range(88):
            if green(bare.getpixel((x, y))):
                bare.putpixel((x, y), (0, 0, 0, 0))
    if name == "man":                                       # (his chair, 3 px forward: so it stands in the game too)
        c = bare.crop((0, 30, 30, 74))
        bare.paste((0, 0, 0, 0), (0, 30, 30, 74))
        t = Image.open(HERE / "bare.png").convert("RGBA").crop((x0, 0, x0 + 88, 80))
        for y in range(44, 50):
            for x in range(24, 30):
                if not green(t.getpixel((x, y))):
                    bare.putpixel((x, y), t.getpixel((x, y)))
                    c.putpixel((x, y - 30), (0, 0, 0, 0))
        bare.alpha_composite(c.crop((3, 0, 30, 44)), (0, 30))
    src = [Image.open(p).convert("RGB") for p in sorted((HERE / "gen" / f"{name}1").glob("*.png"))][:16]
    first = src[0]
    base = None
    strip = Image.new("RGBA", (88 * len(src), 80))
    for k, im in enumerate(src):
        out = Image.new("RGBA", (88, 80))
        for y in range(80):
            for x in range(88):
                p, f = im.getpixel((x, y)), first.getpixel((x, y))
                if dist(p, f) < 70 or name == "lady" and y >= 38 and x < 51:
                    p = f
                if green(p) and p[0] <= 90 or not mine(x, y, p):
                    continue
                if max(p) < 110 and p[1] > p[0] + 14 and p[1] > p[2]:        # an outline the green ground got into
                    p = INK
                out.putpixel((x, y), p + (255,))
        ps = parts(out)
        if k == 0:
            base = {q for part in ps if len(part) >= 8 for q in part}
        for part in ps:
            if len(part) < 8 or not any(q in base for q in part):
                for q in part:
                    out.putpixel(q, (0, 0, 0, 0))
        for x in range(11, 25) if name == "man" else range(61, 72):          # sat down onto the seat, a row lower than the generator drew it
            out.putpixel((x, 57), out.getpixel((x, 56 if name == "lady" else 55)))
            if name == "man":
                out.putpixel((x, 56), out.getpixel((x, 55)))
        if name == "lady":                                                   # her plate and its leaf by hand: white on the pale wall they were lost
            for y in range(36, 46):
                for x in range(30, 51):
                    out.putpixel((x, y), (0, 0, 0, 0))
            for y, row in enumerate(LEAF):
                for x, ch in enumerate(row):
                    if ch != ".":
                        out.putpixel((33 + x, 39 + y), LEAF_INK[ch] + (255,))
        strip.paste(out, (k * 88, 0))
    strip.save(HERE / "clips" / f"{name}.png")
    s = Image.new("RGB", (4 * 88, 4 * 64), (238, 240, 238))
    for k in range(16):
        g = bare.copy()
        g.alpha_composite(strip.crop((k * 88, 0, k * 88 + 88, 80)))
        s.paste(g.crop((0, 12, 88, 76)), (k % 4 * 88, k // 4 * 64), g.crop((0, 12, 88, 76)))
    s.resize((s.width * 4, s.height * 4), 0).save(Path(sys.argv[1]) / f"cut-{name}.png")


if __name__ == "__main__":
    cut("man", 0, man)
    cut("lady", 120, lady)
