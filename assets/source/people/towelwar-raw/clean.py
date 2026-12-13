"""The chosen clips made clean, on a canvas 12 px wider each side (180 x 96, floor row 93), into clean/<clip>/<nn>.png:
the tug (raw/tug2): the towel in every frame the approved still's own, laid where that frame's fists are (the generator smudged
its lower edge), the sporty lady's cap, cut by the picture's edge in a few frames, whole again from the first frame's own;
the flight (raw/fly2). The towel's two ends a frame: clean/towel.json (x of each end on the wide canvas, its top's row).

    python assets/source/people/towelwar-raw/clean.py"""
import json
from pathlib import Path
from PIL import Image
HERE = Path(__file__).resolve().parent
PAD = 12
load = lambda p: Image.open(p).convert("RGBA")
still = load(HERE / "start.png")
for _x in range(48, 112):            # (the pale ticks the lengthening said over, on the first stripe's lower edge)
    if min(still.getpixel((_x, 62))[:3]) > 150:
        still.putpixel((_x, 62), still.getpixel((_x, 61)))
A, Z, TOP, LOW = 37, 122, 54, 73          # the still's towel: from fist to fist, its rows


def skin(p):
    return p[3] and p[0] > 120 and p[0] > p[2] + 30 and p[0] > p[1] + 22 and p[1] > 70


def hers(p):
    """A pixel of one of the two ladies' (skin, coral, purple), never the towel's."""
    r, g, b, a = p
    return a and (skin(p) or (r > g + 60 and r > 120) or (b > g + 22 and r > g + 8))


def fists(im):
    """The towel's side of each fist: the left one's last column of skin, the right one's first, at the towel's top."""
    rows = range(54, 62)
    n = lambda x: sum(1 for y in rows if skin(im.getpixel((x, y))))
    return max(x for x in range(20, 70) if n(x) >= 2), min(x for x in range(90, 145) if n(x) >= 2)


L0, R0 = fists(still)
print("the still's fists", L0, R0)


def towel(width):
    """The still's towel, its plain middle made `width` px longer or shorter."""
    t = still.crop((A, TOP, Z + 1, LOW))
    m = t.width // 2
    out = Image.new("RGBA", (t.width + width, t.height), (0, 0, 0, 0))
    out.paste(t.crop((0, 0, m, t.height)), (0, 0))
    if width > 0:
        out.paste(t.crop((m, 0, m + width, t.height)), (m, 0))
    out.paste(t.crop((m - min(0, width), 0, t.width, t.height)), (m + max(0, width), 0))
    return out


ends = []
frames = [load(p) for p in sorted((HERE / "raw/tug2").glob("*.png"))][:16]
for i, im in enumerate(frames):
    fl, fr = fists(im)
    l, r = fl - L0, fr - R0
    wide = Image.new("RGBA", (im.width + 2 * PAD, im.height), (0, 0, 0, 0))
    wide.paste(im, (PAD, 0))
    for x in range(PAD + fl + 1, PAD + fr):                        # the generator's towel out, whatever it left there
        for y in range(TOP - 1, LOW + 3):
            if not hers(wide.getpixel((x, y))):
                wide.putpixel((x, y), (0, 0, 0, 0))
    t = towel(r - l)
    for x in range(t.width):                                       # the still's in, under their hands
        for y in range(t.height):
            p = t.getpixel((x, y))
            if p[3] and not skin(p) and not wide.getpixel((PAD + A + l + x, TOP + y))[3]:
                wide.putpixel((PAD + A + l + x, TOP + y), p)
    # The cap: frame 0's from the visor back, set by this frame's visor tip and top.
    if any(im.getpixel((im.width - 1, y))[3] for y in range(30, 56)):
        def cap(f):
            px = [(x, y) for x in range(118, f.width) for y in range(30, 46) if f.getpixel((x, y))[3]]
            return min(x for x, y in px), min(y for x, y in px)
        a, b = cap(frames[0]), cap(im)
        dx, dy = b[0] - a[0], b[1] - a[1]
        for x in range(im.width - 6 - dx, frames[0].width):
            for y in range(30, 56):
                p = frames[0].getpixel((x, y))
                if p[3] and x + dx >= im.width - 4:
                    wide.putpixel((PAD + x + dx, y + dy), p)
    (HERE / "clean/tug").mkdir(parents=True, exist_ok=True)
    wide.save(HERE / f"clean/tug/{i:02d}.png")
    ends.append([PAD + A + l, PAD + Z + r, TOP])
    print(i, l, r, wide.getbbox())
for i, p in enumerate(sorted((HERE / "raw/fly2").glob("*.png"))):
    im = load(p)
    wide = Image.new("RGBA", (im.width + 2 * PAD, im.height), (0, 0, 0, 0))
    wide.paste(im, (PAD, 0))
    (HERE / "clean/fly").mkdir(parents=True, exist_ok=True)
    wide.save(HERE / f"clean/fly/{i:02d}.png")
(HERE / "clean/towel.json").write_text(json.dumps(ends))
zoom, cols = 4, 2
sheet = Image.new("RGB", (cols * (180 * zoom + 4), 8 * (70 * zoom + 4)), (120, 170, 205))
for i in range(16):
    f = load(HERE / f"clean/tug/{i:02d}.png").crop((0, 26, 180, 96)).resize((180 * zoom, 70 * zoom), Image.NEAREST)
    sheet.paste(f, (i % cols * (180 * zoom + 4), i // cols * (70 * zoom + 4)), f)
sheet.save(HERE / "clean/tug.png")
