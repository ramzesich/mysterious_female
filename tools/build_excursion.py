"""The Excursion Hall (deck 5, 110 to 150 m: Shore Excursions and Restaurant Reservations), redecorated from the user's photo of
the reservations counter and a public gallery of the real ship's desks (2026-12-15): the atrium's cream wall and burl columns go
on through it, four travel posters in gilded frames, Shore Excursions' long ribbed counter before the atrium's dark slatted wall
with two lit maps of the cruise, Restaurant Reservations' padded counter before burl wood, windows on the sea either side of it.

From the generated pieces in `assets/source/excursion/tries/` (its README has the jobs) and the atrium's own pictures
(`tools/build_atrium.py`, run first) into `assets/ship/excursion/`:

- `room.png`: the whole back of the hall as one picture, 1920 x 128 (the ceiling to the floor). The new pieces are washed `WASH`
  toward the corridor wall, as deck 5's props are; the atrium's stay as the atrium shows them. The panes are empty: the game's
  live sea and sky show through them. The posters are the map's own props, in front of it, as everything else in the hall.
- `excursion.json`: its size and the panes' boxes, px from its top left corner (`src/world/roompicture.js`).

    python tools/build_excursion.py"""
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from build_atrium import washed

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "assets" / "source" / "excursion" / "tries"
ATRIUM = ROOT / "assets" / "ship" / "atrium"
OUT = ROOT / "assets" / "ship" / "excursion"
W, H = 1920, 128
WASH = 0.20                             # the user, 2026-12-15, of their own colours, 12% and 20%
COLUMNS = (22, 240, 480, 668, 802, 1180, 1330, 1556, 1690, 1898)      # the columns' middles
POSTERS = (159, 296, 392, 565)          # the four posters' left edges (tools/build_ship_map.py)
DESK = (812, 1172)                      # Shore Excursions' slatted wall
COUNTER, SCREENS = 866, (902, 1082)     # its counter's picture, its two maps' middles
BURL, RESERVATIONS = (1340, 1545), 1454      # the burl wall; the padded counter's middle (140.3 m, the flags on its top)
WINDOWS = ((1255, 3, 28), (1623, 2, 33), (1794, 4, 37))      # each one's middle, its panes, a pane's width

# The Baltic's coast, simplified, by longitude and latitude; the cruise's four ports.
SEA, LAND, SHORE = (52, 118, 196), (142, 190, 140), (104, 158, 128)
COAST = [
    [(4, 63), (4.9, 61), (5, 59), (7, 58), (8.5, 58.2), (10.4, 59.3), (11.1, 59), (11.9, 57.6), (12.8, 56.1), (12.9, 55.4),
     (14.2, 55.4), (14.4, 56), (15.9, 56.1), (16.5, 57.2), (16.7, 58.5), (18.2, 59.1), (18.9, 59.8), (17.3, 60.7), (17.2, 62),
     (18, 63)],
    [(8.2, 57), (10.5, 57.7), (10.3, 56.6), (10.9, 56.4), (9.9, 55.6), (9.7, 54.9), (10.9, 54.3), (12.3, 54.4), (13.7, 54.6),
     (14.2, 53.9), (16.3, 54.4), (18.4, 54.8), (18.8, 54.3), (19.9, 54.5), (21.1, 55.3), (21, 56.8), (21.7, 57.6),
     (22.7, 57.6), (23.3, 57), (24.2, 57.1), (24.4, 58.2), (23.6, 58.7), (23.6, 59.2), (24.8, 59.5), (28, 59.5), (29.9, 59.9),
     (36, 60), (36, 52), (6, 52), (8.3, 54)],
    [(36, 60.1), (29.9, 60.1), (28.4, 60.7), (25, 60.2), (22.9, 59.9), (21.4, 60.6), (21.3, 61.6), (21.6, 63), (36, 63)],
    [(11.1, 55.7), (12.5, 56.1), (12.4, 55.3), (11.3, 55.2)],
    [(10, 55.5), (10.8, 55.4), (10.5, 55)],
    [(18.1, 57), (18.8, 57.9), (19, 57.7), (18.4, 57)],
    [(16.4, 56.3), (17, 57.3), (16.6, 56.3)],
    [(21.9, 58.2), (22.5, 58.6), (23.2, 58.6), (22.3, 58)],
    [(22.1, 58.9), (22.7, 59.1), (23, 58.8)],
    [(19.6, 60.1), (20.1, 60.4), (20.3, 60.1)],
]
COPENHAGEN, STOCKHOLM, HELSINKI, TALLINN = (12.7, 55.8), (18.6, 59.3), (25, 60.1), (24.8, 59.6)


def piece(name):
    return Image.open(SRC / f"{name}.png").convert("RGBA")


def chart(lon0, lon1, lat, stops, legs, w=62, h=34, k=8):
    """A lit map between two longitudes round a latitude (Mercator): the land, its shore, the ports, the way dashed."""
    def north(a):
        return math.degrees(math.log(math.tan(math.pi / 4 + math.radians(a) / 2)))

    def at(lon, la):
        s = w / (lon1 - lon0)
        return (lon - lon0) * s, (north(lat) - north(la)) * s + h / 2

    big = Image.new("L", (w * k, h * k))
    for coast in COAST:
        ImageDraw.Draw(big).polygon([(x * k, y * k) for x, y in (at(*q) for q in coast)], fill=255)
    land = np.pad(np.array(big.resize((w, h), Image.BOX)) > 127, 1, "edge")
    inner = land[:-2, 1:-1] & land[2:, 1:-1] & land[1:-1, :-2] & land[1:-1, 2:]
    land = land[1:-1, 1:-1]
    a = np.full((h, w, 3), SEA, np.uint8)
    a[land], a[land & ~inner] = LAND, SHORE
    im = Image.fromarray(a)
    d = ImageDraw.Draw(im)
    for leg in legs:
        pts, n = [at(*q) for q in leg], 0
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            m = max(1, int(max(abs(x1 - x0), abs(y1 - y0))))
            for i in range(m):
                if n % 3 < 2:
                    d.point((round(x0 + (x1 - x0) * i / m), round(y0 + (y1 - y0) * i / m)), fill=(255, 255, 255))
                n += 1
    for q in stops:
        x, y = (round(v) for v in at(*q))
        d.rectangle((x - 1, y - 1, x, y), fill=(255, 224, 92))
    return im


def charts():
    """The whole cruise, and its northern half closer."""
    return (chart(5.5, 31.5, 58.2, (COPENHAGEN, STOCKHOLM, HELSINKI, TALLINN),
                  [[COPENHAGEN, (12.8, 54.9), (15, 55.1), (17.6, 56.4), (19.6, 57.9), (19.5, 59.2), STOCKHOLM],
                   [STOCKHOLM, (19.6, 59.4), (22, 59.5), TALLINN, HELSINKI]]),
            chart(17, 30.5, 59.5, (STOCKHOLM, HELSINKI, TALLINN), [[STOCKHOLM, (19.8, 59.5), (22, 59.5), TALLINN, HELSINKI]]))


def atrium_wall(im):
    """The atrium's cream wall, one stretch of it repeated, and its slatted wall with the small lamps behind the counter."""
    wall = Image.open(ATRIUM / "wall-5.png").convert("RGBA")
    for x in range(0, W, 96):
        im.paste(wall.crop((200, 0, 296, H)), (x, 0))
    for x in range(DESK[0], DESK[1] + 1, 144):
        im.paste(wall.crop((726, 12, 726 + min(144, DESK[1] - x + 1), H)), (x, 12))


def counter():
    """The long counter with its three screens and its leaflets, cut off its wall."""
    g, out = piece("counter-s3"), Image.new("RGBA", (256, H))
    for b in ((3, 88, 253, H), (40, 75, 57, 88), (134, 75, 151, 88), (210, 75, 227, 88), (90, 79, 110, 88)):
        out.paste(g.crop(b), b[:2])
    return out


def screen(picture):
    f = piece("counter-s3").crop((2, 36, 70, 75))
    f.paste(picture, (3, 2))
    return f


def window(panes, w):
    """The generated window with so many panes of `w` px: its two sides, a bar and the sill as they are."""
    g = piece("window-s3")
    parts = [g.crop((42, 0, 51, H))]
    for i in range(panes):
        parts += [g.crop((51 + i * 41, 0, 51 + i * 41 + w, H)), g.crop((209, 0, 219, H) if i == panes - 1 else (88, 0, 93, H))]
    out, x = Image.new("RGBA", (sum(p.width for p in parts), H)), 0
    for p in parts:
        out.paste(p, (x, 0))
        x += p.width
    a = np.array(out)
    a[:21] = a[102:] = a[21:97, :3] = a[21:97, -4:] = 0
    return Image.fromarray(a)


def frame():
    """A gilded frame with its picture light and its shadow, the mount in it bare."""
    g = piece("frames-s3").crop((50, 42, 88, 90))
    ImageDraw.Draw(g).rectangle((6, 11, 31, 41), fill=(238, 228, 206))
    a = np.array(g)
    keep = np.zeros(a.shape[:2], bool)
    keep[7:46, 2:36] = keep[8:47, 3:37] = True
    top = a[:7, :, :3].astype(int)
    keep[:7] = (top[..., 0] - top[..., 2] > 95) & (top.sum(2) < 610)
    a[~keep] = 0
    return Image.fromarray(a)


def glow(im, x, y):
    """The picture light on the wall, strongest by the lamp."""
    a = np.array(im).astype(float)
    ys, xs = np.mgrid[40:96, max(0, x - 34):min(W, x + 35)]
    k = np.clip(1 - ((xs - x) / 34) ** 2 - ((ys - y) / np.where(ys > y, 44, 8)) ** 2, 0, None)[..., None] * 0.42
    part = a[40:96, max(0, x - 34):min(W, x + 35), :3]
    part += (np.array((255, 232, 170)) - part) * k
    return Image.fromarray(a.round().astype(np.uint8))


def burl():
    """The wood of the first try, its lower part its upper one mirrored, and two steel strips (none at the counter's top)."""
    g = np.array(piece("desk-s3"))[:, 22:220]
    a = g[12:122].copy()
    a[74:] = g[86:50:-1]
    a[92:94] = g[40:42]
    return Image.fromarray(np.pad(a, ((0, 0), (4, 4), (0, 0)), "reflect")[:, :BURL[1] - BURL[0] + 1])


def padded():
    """The reservations counter, cut off the wood behind it; its top where the flags stand."""
    a = np.array(piece("desk2-s11").crop((101, 90, 164, H)))
    a[5:, :2] = a[5:, -3:] = 0
    c = a[..., :3].astype(int)
    wood = c[..., 0] - c[..., 2] > 55
    wood[:7] = False
    a[wood] = 0
    return Image.fromarray(a)


def letters(im):
    """RESTAURANT RESERVATIONS in brass, the welcome screen's lettering at its own size."""
    font = ImageFont.truetype(str(ROOT / "assets" / "source" / "menu" / "PressStart2P-Regular.ttf"), 8)
    for i, text in enumerate(("RESTAURANT", "RESERVATIONS")):
        m = Image.new("1", (120, 10))
        ImageDraw.Draw(m).text((0, 1), text, fill=1, font=font)
        x, y = sum(BURL) // 2 - (len(text) * 8 - 1) // 2, 45 + i * 12
        im.paste((84, 36, 22, 255), (x + 1, y + 1), m)
        im.paste((240, 200, 112, 255), (x, y), m)
        im.paste((255, 234, 168, 255), (x, y), m.crop((0, 0, 120, 3)))


def room():
    im = Image.new("RGBA", (W, H))
    atrium_wall(im)
    for x in POSTERS:
        im = glow(im, x + 11, 46)
    new = Image.new("RGBA", (W, H))             # the hall's own pieces, washed together
    for x in POSTERS:
        new.alpha_composite(frame(), (x - 8, 42))
    for x, c in zip(SCREENS, charts()):
        new.alpha_composite(screen(c), (x - 34, 37))
    new.alpha_composite(counter(), (COUNTER, 0))
    new.paste(burl(), (BURL[0], 12))
    letters(new)
    new.alpha_composite(padded(), (RESERVATIONS - 31, 90))
    panes = []
    for x, n, w in WINDOWS:
        p = window(n, w)
        new.alpha_composite(p, (x - p.width // 2, 0))
        panes += [[x - p.width // 2 + 9 + i * (w + 5), 26, w, 65] for i in range(n)]
    im.alpha_composite(washed(new, WASH))
    column = Image.open(ATRIUM / "column.png").convert("RGBA")
    for x in COLUMNS:
        im.alpha_composite(column, (x - 17, 0))
    a = np.array(im)
    for x, y, w, h in panes:
        a[y:y + h, x:x + w] = 0
    return Image.fromarray(a), panes


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    im, panes = room()
    im.save(OUT / "room.png")
    (OUT / "excursion.json").write_text(json.dumps({"width": W, "height": H, "wash": WASH, "panes": panes}, separators=(",", ":")) + "\n", encoding="utf8")
    print(f"room {W} x {H}, {len(panes)} panes")
