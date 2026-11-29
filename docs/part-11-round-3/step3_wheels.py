"""The wheel of parmesan, candidates again (the user, 2026-11-29, of the first: "rolling, its dark grey label changes
forms. Let's regenerate candidates, show me"). The first drew a rectangular label again at each angle, and a 5 px
rectangle turned by a sixteenth is another shape each time. Here every mark is a small picture of its own that is
moved round the middle and never redrawn: its shape is the same pixels in every frame; the disc's outline, rim and
light stay still. Run from the repo's root:

    python docs/part-11-round-3/step3_wheels.py

Into docs/part-11-round-3/clips/wheel-candidates.gif (each rolling over its spot), wheel-candidates.png (their frames)
and assets/source/things/tries/step3/wheels/<letter>/ (sixteen pictures each)."""
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image, ImageDraw  # noqa: E402

import playtest as pt  # noqa: E402
import walk  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "clips"
T = ROOT / "assets/source/things/tries/step3"
S = "window.__ship"
N = 16
FACE, SHADE = (0xd6, 0xb6, 0x6b), (0xcd, 0xa9, 0x66)
DOT, CREAM, RED, DARKRED, BROWN = (0x7a, 0x49, 0x47), (0xf2, 0xea, 0xd8), (0xae, 0x23, 0x34), (0x6e, 0x27, 0x27), (0x95, 0x6a, 0x5a)
RING_COLOURS = {(0x7a, 0x49, 0x47), (0xac, 0x87, 0x67), (0x85, 0x56, 0x4e), (0x95, 0x6a, 0x5a)}
LABEL_COLOURS = {(0xa3, 0x98, 0x8f), (0xda, 0xd1, 0xc3), (0x61, 0x61, 0x6a), (0x50, 0x51, 0x5b), (0xcb, 0xc0, 0xb4), (0xb3, 0xa7, 0x9c), (0xb3, 0xa1, 0x85)}
# A mark is a little picture, rows of letters: its own pixels, the same in every frame.
STICKER = ["_cc_", "cRRc", "cRRc", "_cc_"]              # a round cream sticker, a red middle
SEAL = ["_rr_", "rRRr", "rRRr", "_rr_"]                 # a red wax seal
BRAND = ["bb", "bb"]                                    # a small branded mark
INK = {"c": CREAM, "R": RED, "r": DARKRED, "b": BROWN, "d": DOT}


def bare(src):
    """The disc with its face's own marks off (the first try's dotted ring and label); its outline, rim and light stay."""
    im = Image.open(src).convert("RGBA")
    im = im.crop(im.getbbox())
    px = im.load()
    w, h = im.size
    cx, cy = (w - 1) / 2, (h - 1) / 2
    for y in range(h):
        for x in range(w):
            p = px[x, y]
            r = math.hypot(x - cx, y - cy)
            if p[3] and ((p[:3] in RING_COLOURS and 4.5 < r < 8.2) or p[:3] in LABEL_COLOURS):
                px[x, y] = (SHADE if x > cx + 3 and r > 5 else FACE) + (255,)
    return im


def stamp(q, size, mark, x, y):
    """A mark laid with its middle nearest (x, y), whole px, inside the picture."""
    x0, y0 = round(x - (len(mark[0]) - 1) / 2), round(y - (len(mark) - 1) / 2)
    for j, row in enumerate(mark):
        for i, ch in enumerate(row):
            if ch != "_" and 0 <= x0 + i < size[0] and 0 <= y0 + j < size[1] and q[x0 + i, y0 + j][3]:
                q[x0 + i, y0 + j] = INK[ch] + (255,)


def frames(base, marks, rings):
    """`marks`: (the mark, px from the middle, its angle at rest); `rings`: (dots, px from the middle, colour letter)."""
    w, h = base.size
    cx, cy = (w - 1) / 2, (h - 1) / 2
    out = []
    for i in range(N):
        a = 2 * math.pi * i / N
        f = base.copy()
        q = f.load()
        for n, r, ch in rings:
            for k in range(n):
                t = a + 2 * math.pi * k / n
                stamp(q, f.size, [ch], cx + r * math.cos(t), cy + r * math.sin(t))
        for mark, r, at in marks:
            stamp(q, f.size, mark, cx + r * math.cos(a + at), cy + r * math.sin(a + at))
        out.append(f)
    return out


EDGE = (0x46, 0x38, 0x2c)       # the disc's own outline, for the cut's two sides
WEDGE = math.radians(27)        # half the cut's angle: a slice of 54 degrees, from the middle to the rim


def cut(fs, at=-math.pi / 2):
    """A slice cut out of the wheel (the user, 2026-11-29, of W3: "add a cut out triangle, like a cheese wheel has"):
    in each frame the px inside the slice's angle are taken out, from the middle to the rim, and the cheese left along
    its two sides takes the outline's colour. The slice is the same angle in every frame, turned with the wheel."""
    out = []
    for i, f in enumerate(fs):
        a = 2 * math.pi * i / N + at
        f = f.copy()
        q = f.load()
        w, h = f.size
        cx, cy = (w - 1) / 2, (h - 1) / 2
        gone = set()
        for y in range(h):
            for x in range(w):
                dx, dy = x - cx, y - cy
                if not q[x, y][3] or math.hypot(dx, dy) < 0.8:
                    continue
                d = (math.atan2(dy, dx) - a + math.pi) % (2 * math.pi) - math.pi
                if abs(d) <= WEDGE:
                    gone.add((x, y))
        for x, y in gone:
            q[x, y] = (0, 0, 0, 0)
        for x, y in gone:
            for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if 0 <= nx < w and 0 <= ny < h and q[nx, ny][3]:
                    q[nx, ny] = EDGE + (255,)
        out.append(f)
    return out


def main():
    first = bare(T / "cheese.png")
    cands = [
        ("W1", "a round cream sticker with a red middle, a ring of dots", frames(first, [(STICKER, 3.0, math.pi)], [(9, 6.6, "d")])),
        ("W2", "a red wax seal and a small brand mark across from it, a ring of dots", frames(first, [(SEAL, 3.2, math.pi), (BRAND, 3.6, 0)], [(9, 6.6, "d")])),
        ("W3", "no label: two rings of dots", frames(first, [], [(9, 6.6, "d"), (5, 3.2, "b")])),
    ]
    cands.append(("W5", "W3 with a slice cut out of it", cut(cands[2][2])))
    plain = T / "cheese-plain.png"
    if plain.exists():
        im = Image.open(plain).convert("RGBA")
        im = im.crop(im.getbbox())
        cands.append(("W4", "a new disc with a plain face, the cream sticker", frames(im, [(STICKER, im.width * 0.16, math.pi)], [(9, im.width * 0.33, "d")])))
    for name, _, fs in cands:
        (T / "wheels" / name).mkdir(parents=True, exist_ok=True)
        for i, f in enumerate(fs):
            f.save(T / "wheels" / name / f"{i:02d}.png")
    w, h = max(f.width for _, _, fs in cands for f in fs), max(f.height for _, _, fs in cands for f in fs)
    sheet = Image.new("RGBA", (N * (w + 2) + 2, len(cands) * (h + 12)), (233, 223, 204, 255))
    d = ImageDraw.Draw(sheet)
    for j, (name, what, fs) in enumerate(cands):
        d.text((2, j * (h + 12)), f"{name}", fill=(60, 40, 40))
        for i, f in enumerate(fs):
            sheet.paste(f, (2 + i * (w + 2), j * (h + 12) + 10 + h - f.height), f)
    sheet.resize((sheet.width * 5, sheet.height * 5), Image.NEAREST).save(OUT / "wheel-candidates.png")
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play", start=None)
        b.wait(1.0)
        b.eval(f"{S}.player.setAlpha(0)")
        m0, m1 = 158.6, 165.4
        pano = walk.panorama(b, 5, m0, m1)
        band = pano.crop((0, walk.TOP - 62, pano.width, walk.TOP + 12))
        K = 2
        period = 9.8
        shots = []
        for i in range(98):
            t = i * 0.1
            shot = Image.new("RGB", (band.width, len(cands) * (band.height + 12)), (20, 20, 28))
            d = ImageDraw.Draw(shot)
            for j, (name, what, fs) in enumerate(cands):
                y = j * (band.height + 12)
                d.text((3, y), f"{name}. {what}", fill=(255, 255, 0))
                shot.paste(band, (0, y + 12))
                radius = fs[0].width / 2
                mid, half = (162.0 - m0) * 48, 1.4 * 48 - radius
                x = mid - half * math.cos(2 * math.pi * t / period)
                f = fs[int(round(x / (2 * math.pi * radius) * N)) % N]
                shot.paste(f, (round(x - f.width / 2), y + 12 + 62 - f.height), f)
            shots.append(shot.resize((shot.width * K, shot.height * K), Image.NEAREST))
        shots[0].save(OUT / "wheel-candidates.gif", save_all=True, append_images=shots[1:], duration=100, loop=0, disposal=2)
        fs = dict((n, f) for n, _, f in cands)["W5"]
        one = []
        for i in range(98):
            t = i * 0.1
            radius = fs[0].width / 2
            mid, half = (162.0 - m0) * 48, 1.4 * 48 - radius
            x = mid - half * math.cos(2 * math.pi * t / period)
            f = fs[int(round(x / (2 * math.pi * radius) * N)) % N]
            shot = pano.copy()
            shot.paste(f, (round(x - f.width / 2), walk.TOP - f.height), f)
            one.append(shot.resize((shot.width * 3, shot.height * 3), Image.NEAREST))
        one[0].save(OUT / "wheel-cut.gif", save_all=True, append_images=one[1:], duration=100, loop=0, disposal=2)
        w5 = Image.new("RGBA", (N * 22 + 2, 23), (233, 223, 204, 255))
        for i, f in enumerate(fs):
            w5.paste(f, (2 + i * 22, 2), f)
        w5.resize((w5.width * 6, w5.height * 6), Image.NEAREST).save(OUT / "wheel-cut-frames.png")
        shots[20].save(OUT / "wheel-candidates-still.png")
        print(OUT / "wheel-candidates.gif", len(shots), [n for n, _, _ in cands])
    finally:
        b.close()


if __name__ == "__main__":
    main()
