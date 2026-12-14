"""The clips' frames cut off the green into clips/<name>/<i>.png (96 px, feet on row 89): the figure's own piece alone (the generator's strokes and specks in
the air go), its green fringe off; in the squirt his body is his still's own, only what reaches out in front of it the clip's."""
from pathlib import Path
from PIL import Image
import sys
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3] / "tools"))
from palettize import palettize  # noqa: E402


def green(p):
    r, g, b = p[:3]
    return g > 90 and g - r > 45 and g - b > 45


def pieces(im):
    seen, out = set(), []
    for y in range(im.height):
        for x in range(im.width):
            if (x, y) in seen or not im.getpixel((x, y))[3]:
                continue
            st, part = [(x, y)], []
            seen.add((x, y))
            while st:
                a, b = st.pop()
                part.append((a, b))
                for q in ((a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1), (a + 1, b + 1), (a - 1, b - 1), (a + 1, b - 1), (a - 1, b + 1)):
                    if 0 <= q[0] < im.width and 0 <= q[1] < im.height and q not in seen and im.getpixel(q)[3]:
                        seen.add(q)
                        st.append(q)
            out.append(part)
    return out


def cut(path):
    im = Image.open(path).convert("RGBA")
    for y in range(96):
        for x in range(96):
            if green(im.getpixel((x, y))):
                im.putpixel((x, y), (0, 0, 0, 0))
    ps = sorted(pieces(im), key=len)
    for part in ps[:-1]:
        for q in part:
            im.putpixel(q, (0, 0, 0, 0))
    return im


PINK = (229, 120, 103)


def blush(im, still):
    """His four pink cheek pixels on a frame that faces us, where his head is in it (the still's hair and ears laid over it at the best fit); the dance
    draws his face afresh each frame and left most of them out."""
    px, sp = im.load(), still.load()
    head = [(x, y) for y in range(28, 46) for x in range(34, 62) if sp[x, y][3]]
    best = None
    for dy in range(-2, 7):
        for dx in range(-8, 9):
            e = 0
            for x, y in head[::2]:
                a, b = sp[x, y], px[x + dx, y + dy]
                e += 300 if not b[3] else abs(a[0] - b[0]) + abs(a[1] - b[1]) + abs(a[2] - b[2])
            if best is None or e < best[0]:
                best = (e, dx, dy)
    _, dx, dy = best
    old = [(x, y) for y in range(40, 45) for x in range(34, 62) if px[x + dx, y + dy][3] and sum(abs(a - b) for a, b in zip(px[x + dx, y + dy], PINK)) < 30]
    for x, y in old:                                        # (the clip's own, a px off here and there)
        px[x + dx, y + dy] = (232, 162, 117, 255)
    at = [(x, y) for y in range(96) for x in range(96) if sp[x, y][:3] == PINK and sp[x, y][3]]
    for x, y in at:
        q = px[x + dx, y + dy]
        if q[3] and q[0] > 170 and q[0] - q[2] > 40 and q[1] > 90:
            px[x + dx, y + dy] = PINK + (255,)
    return dx, dy, len(at)


CLIPS = {"sing": "sing1", "squirt": "squirt1", "wiggle": "wiggle1", "her-rub": "her-rub1", "her-wiggle": "her-wiggle1", "wash": "wash2"}
if __name__ == "__main__":
    still, front = cut(HERE / "pins/he-east.png"), cut(HERE / "pins/he-south.png")
    for name, src in CLIPS.items():
        d = HERE / "clips" / name
        d.mkdir(parents=True, exist_ok=True)
        ims = [cut(p) for p in sorted((HERE / "gen" / src).glob("*.png"))]
        for i, im in enumerate(ims):
            if name == "squirt":
                FRONT = 54                                   # his chest's front edge: what is forward of it is the arm and the bottle
                body = still.copy()
                for y in range(96):
                    for x in range(FRONT, 96):
                        body.putpixel((x, y), (0, 0, 0, 0))
                arm = im.copy()
                for y in range(96):
                    for x in range(FRONT):
                        arm.putpixel((x, y), (0, 0, 0, 0))
                # (below the arm his own front: the apron and the legs)
                for y in range(60, 96):
                    for x in range(FRONT, 96):
                        arm.putpixel((x, y), still.getpixel((x, y)))
                for y in range(0, 41):
                    for x in range(FRONT, 60):
                        if still.getpixel((x, y))[3] and y < 43 and x < 56:
                            arm.putpixel((x, y), still.getpixel((x, y)))
                body.alpha_composite(arm)
                im = body
            px = im.load()
            for y in range(96):
                for x in range(96):
                    r, g, b, a = px[x, y]
                    if y > 89 or name == "squirt" and x > 70 or name.startswith("her") and y > 66 and min(r, g, b) > 200:
                        px[x, y] = (0, 0, 0, 0)
                    elif a and r > 200 and g < 50 and b < 60 and not name.startswith("her"):
                        px[x, y] = (138, 52, 45, 255)                        # (a mouth of pure red, as dark as in the other frames)
                    if a and name == "wash" and min(r, g, b) > 225 and 42 < x < 55 and 45 < y < 60:
                        px[x, y] = (245, 239, 211, 255)                     # (white flecks on his shirt)
            if name.startswith("her"):
                im = palettize(im)
            elif name not in ("squirt", "wash"):
                print(name, i, blush(im, front))
            im.save(d / f"{i:02d}.png")
        n = len(ims)
        s = Image.new("RGB", (66 * 9, 76 * ((n + 8) // 9)), (238, 240, 238))
        if name == "wiggle":                                  # his raised palm, dark in four frames: frame 6's, laid where each has its own; an eye drawn red in 12
            hand = lambda im: im.crop((56, 28, 74, 48)).getchannel("A").getbbox()
            good = Image.open(d / "06.png")
            gb = hand(good)
            for i in (3, 5, 9, 11):
                im = Image.open(d / f"{i:02d}.png")
                hb = hand(im)
                dx, dy = hb[2] - gb[2], hb[1] - gb[1]
                for y in range(28 + gb[1], 28 + gb[1] + 9):
                    for x in range(56, 74):
                        if 56 <= x + dx < 96:
                            im.putpixel((x + dx, y + dy), good.getpixel((x, y)))
                im.save(d / f"{i:02d}.png")
            im = Image.open(d / "12.png")
            for y in range(28, 40):
                for x in range(34, 62):
                    r, g, b, a = im.getpixel((x, y))
                    if a and r > 150 and g < 70:
                        im.putpixel((x, y), (36, 17, 10, 255))
            im.save(d / "12.png")
        strip = Image.new("RGBA", (96 * n, 96))
        for i in range(n):
            strip.paste(Image.open(d / f"{i:02d}.png"), (i * 96, 0))
        strip.save(HERE / "clips" / f"{name}.png")
        for i in range(n):
            c = Image.open(d / f"{i:02d}.png").crop((16, 18, 82, 94))
            s.paste(c, (i % 9 * 66, i // 9 * 76), c)
        s.resize((s.width * 3, s.height * 3), 0).save(Path(sys.argv[1]) / f"c-{name}.png")
