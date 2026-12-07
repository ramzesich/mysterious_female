"""Deck 7's play-test, 3: Entourage from the air hockey table aft (57 to 74.2 m), laid out again, a flat rough of what would stand
where (no generations): what is new in flat colours, what stays cut from the game's picture (pt3-spot-1x.png).
Into pt3-layout.png (today over the rough, 1.5x rows).

    python docs/part-11-round-3/deck7/pt3_layout.py"""
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
NOW = Image.open(HERE / "pt3-spot-1x.png").convert("RGBA")
A, B = 57.0, 74.3
SHIP = json.loads((ROOT / "assets/ship/ship.json").read_text(encoding="utf8"))["frames"]
ATLAS = Image.open(ROOT / "assets/ship/ship.png").convert("RGBA")
INK = (30, 22, 36, 255)
FLOOR = 136


def X(m):
    return round((m - A) * 48)


def N(m):
    return round((m - 56) * 48)


def piece(name):
    r = SHIP[name]["frame"]
    return ATLAS.crop((r["x"], r["y"], r["x"] + r["w"], r["y"] + r["h"]))


def put(im, m, name, up=0, flip=False):
    p = piece(name)
    if flip:
        p = p.transpose(Image.FLIP_LEFT_RIGHT)
    im.alpha_composite(p, (X(m) - p.width // 2, FLOOR - up - p.height))


now = NOW.crop((N(A), 0, N(B), 144))
im = now.copy()
bare = NOW.crop((N(69.5), 0, N(69.5) + 48, 144))          # a metre of bare wall
for x in range(X(59.5), X(73.8), 48):
    w = min(48, X(73.8) - x)
    im.paste(bare.crop((0, 0, w, 144)), (x, 0))
# (she is in the picture at 72 m: gone under the wall above)
d = ImageDraw.Draw(im)


def vending(m):
    x = X(m)
    d.rectangle([x - 21, FLOOR - 69, x + 21, FLOOR - 1], fill=(190, 40, 60), outline=INK)
    d.rectangle([x - 17, FLOOR - 62, x + 6, FLOOR - 18], fill=(150, 225, 240), outline=INK)
    for r in range(4):
        for c in range(4):
            d.rectangle([x - 15 + c * 5, FLOOR - 59 + r * 10, x - 12 + c * 5, FLOOR - 53 + r * 10],
                        fill=[(240, 190, 40), (70, 160, 70), (225, 90, 60), (90, 90, 200)][(r + c) % 4])
    d.rectangle([x + 10, FLOOR - 50, x + 17, FLOOR - 34], fill=(60, 50, 70), outline=INK)
    d.rectangle([x - 15, FLOOR - 13, x + 5, FLOOR - 6], fill=INK)


def can(x, up=0, c=(240, 190, 40)):
    d.rectangle([x - 4, FLOOR - 7 - up, x + 4, FLOOR - 1 - up], fill=INK)
    d.rectangle([x - 3, FLOOR - 6 - up, x + 3, FLOOR - 2 - up], fill=c)
    d.rectangle([x - 3, FLOOR - 6 - up, x - 3, FLOOR - 2 - up], fill=(220, 220, 225))


def gate(m, c, cy):
    x = X(m)
    d.line([(x, FLOOR - cy + 25), (x, FLOOR - 3)], fill=INK, width=4)
    d.rectangle([x - 11, FLOOR - 4, x + 11, FLOOR - 1], fill=INK)
    # (Seen almost from its side, as the drone flies along the room: through it.)
    d.ellipse([x - 12, FLOOR - cy - 27, x + 12, FLOOR - cy + 27], outline=INK, width=6)
    d.ellipse([x - 11, FLOOR - cy - 26, x + 11, FLOOR - cy + 26], outline=c, width=4)


def drone(x, up):
    y = FLOOR - up
    d.rectangle([x - 5, y - 2, x + 5, y + 3], fill=(235, 235, 240), outline=INK)
    d.line([(x - 10, y - 3), (x + 10, y - 3)], fill=INK)
    for s in (-10, 10):
        d.line([(x + s - 5, y - 5), (x + s + 5, y - 5)], fill=(190, 215, 225))
    d.point([(x - 3, y + 1), (x + 3, y + 1)], fill=(230, 40, 60))


# the snack corner
d.rectangle([X(60.0), 34, X(64.8), 38], fill=(240, 80, 130)); d.rectangle([X(60.0), 40, X(64.8), 41], fill=(48, 225, 185))
vending(61.0)
put(im, 63.9, "bar-table"); put(im, 63.2, "chrome-stool"); put(im, 64.6, "chrome-stool")
# the drone course
for k, x in enumerate(range(X(65.4), X(73.2), 12)):
    d.rectangle([x, 26, x + 11, 31], fill=(235, 235, 240) if k % 2 else (40, 32, 50))
    d.rectangle([x, 32, x + 11, 37], fill=(40, 32, 50) if k % 2 else (235, 235, 240))
gate(66.5, (48, 225, 185), 78)
gate(70.3, (240, 80, 130), 70)
x = X(68.4)
d.rectangle([x - 34, 46, x + 34, 88], fill=INK); d.rectangle([x - 32, 48, x + 32, 86], fill=(60, 150, 190))
d.polygon([(x - 32, 86), (x - 6, 66), (x + 6, 66), (x + 32, 86)], fill=(60, 60, 90)); d.ellipse([x - 9, 57, x + 9, 75], outline=(240, 80, 130), width=2)
put(im, 68.4, "beanbag-blue")
put(im, 72.2, "beanbag-orange")
im.save(HERE / "pt3-base.png")                             # (the room alone, for pt3_rough.py)
can(X(62.1)); can(X(59.9), 0, (70, 160, 70)); can(X(62.75), 9, (225, 90, 60))
x = X(72.2)                                                # the teen, sat in it facing forward
d.rectangle([x - 7, FLOOR - 33, x + 6, FLOOR - 14], fill=(120, 90, 190), outline=INK)
d.rectangle([x - 8, FLOOR - 48, x + 6, FLOOR - 33], fill=(224, 170, 130), outline=INK)
d.rectangle([x - 8, FLOOR - 50, x + 7, FLOOR - 43], fill=(230, 120, 40), outline=INK)
d.rectangle([x - 24, FLOOR - 15, x - 2, FLOOR - 9], fill=(60, 80, 140), outline=INK); d.rectangle([x - 26, FLOOR - 13, x - 21, FLOOR - 1], fill=(60, 80, 140), outline=INK)
d.rectangle([x - 17, FLOOR - 26, x - 8, FLOOR - 21], fill=INK)
path = [(65.6, 62), (66.1, 84), (66.5, 80), (67.1, 44), (67.5, 40), (68.0, 88), (68.6, 96), (69.1, 50), (69.6, 46), (70.3, 72), (70.8, 70), (71.2, 52)]
for (a, b), (c, e) in zip(path, path[1:]):
    for k in range(0, 10, 3):
        px, py = X(a + (c - a) * k / 10), FLOOR - (b + (e - b) * k / 10)
        d.point([(px, py), (px + 1, py)], fill=(255, 255, 255, 255))
drone(X(69.55), 43)
# she: standing by the table for size, crawling under the drone
SPR = ROOT / "assets/sprites"
HM, HI = json.loads((SPR / "her.json").read_text(encoding="utf8")), Image.open(SPR / "her.png").convert("RGBA")


def her(m, clip, k=0, flip=False):
    i = HM["anims"][clip][k]
    c = HI.crop((i % HM["cols"] * 84, i // HM["cols"] * 84, (i % HM["cols"] + 1) * 84, (i // HM["cols"] + 1) * 84))
    if flip:
        c = c.transpose(Image.FLIP_LEFT_RIGHT)
    im.alpha_composite(c, (X(m) - 42, FLOOR - 84 + 1))


her(69.5, "crawl", 0)
F = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 17)


def sheet(a, marks):
    Z = 2
    rows = []
    for lo, hi in ((57, 65.6), (65.6, 74.3)):
        c = a.crop((X(lo), 0, X(hi), 144))
        c = c.resize((c.width * Z, c.height * Z), Image.NEAREST)
        s = Image.new("RGB", (c.width, c.height + 24), (255, 255, 255))
        s.paste(c.convert("RGB"), (0, 0))
        dd = ImageDraw.Draw(s)
        for m, t in marks:
            if lo <= m < hi:
                dd.text(((X(m) - X(lo)) * Z, c.height + 2), t, fill=(0, 0, 0), font=F, anchor="ma")
        rows.append(s)
    o = Image.new("RGB", (max(r.width for r in rows), sum(r.height for r in rows)), (255, 255, 255))
    y = 0
    for r in rows:
        o.paste(r, (0, y))
        y += r.height
    return o


o = sheet(im, [(58.2, "his toy car: stays"), (61.0, "1 vending machine"), (63.9, "2 snack table"), (66.5, "3 ring"), (68.4, "4 the drone's camera on TV"), (70.3, "3 ring"),
               (72.4, "5 the pilot")])
o.save(HERE / "pt3-layout.png")
print(o.size)
