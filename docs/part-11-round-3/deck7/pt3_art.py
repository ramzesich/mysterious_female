"""Deck 7's play-test, 3: Entourage's first art in its place (the layout's spots), the generated pieces as they would be built:
the machine and the pilot both tries, the racing ring (ring-b on ring-c's pole; pink by hue), the TV framed, the drone with its
blades by rule. Into pt3-art.png (2x).

    python docs/part-11-round-3/deck7/pt3_art.py"""
import colorsys
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
T = ROOT / "assets/source/entourage/tries"
NOW = Image.open(HERE / "pt3-spot-1x.png").convert("RGBA")
SHIP = json.loads((ROOT / "assets/ship/ship.json").read_text(encoding="utf8"))["frames"]
ATLAS = Image.open(ROOT / "assets/ship/ship.png").convert("RGBA")
A, B, FLOOR = 57.0, 74.3, 136
WALL = (11, 74, 80)


def X(m):
    return round((m - A) * 48)


def N(m):
    return round((m - 56) * 48)


def pic(n):
    return Image.open(T / f"{n}.png").convert("RGBA")


def wash(im, k=0.12):
    o = im.copy()
    px = o.load()
    for y in range(o.height):
        for x in range(o.width):
            r, g, b, a = px[x, y]
            if a:
                px[x, y] = tuple(round(c + (w - c) * k) for c, w in zip((r, g, b), WALL)) + (a,)
    return o


def pink(im):
    o = im.copy()
    px = o.load()
    for y in range(o.height):
        for x in range(o.width):
            r, g, b, a = px[x, y]
            h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
            if a and s > 0.25 and 0.3 < h < 0.5:
                px[x, y] = tuple(round(c * 255) for c in colorsys.hsv_to_rgb(0.92, s * 0.85, v)) + (a,)
    return o


def hoop(n=16):
    """ring-b's hoop, `n` rows taller (the user: "stretch the rings vertically, to give it more vertical freedom"): rows of its
    sides repeated evenly, its crown and its clamp as they are."""
    h = pic("ring-b")
    h = h.crop(h.getbbox())                                 # 19 x 51
    a, b = 4, 40
    rep = [a + int((k + 0.5) * (b - a) / n) for k in range(n)]
    o, y = Image.new("RGBA", (h.width, h.height + n)), 0
    for r in range(h.height):
        for _ in range(1 + rep.count(r)):
            o.alpha_composite(h.crop((0, r, h.width, r + 1)), (0, y))
            y += 1
    return o


def ring(up):
    """The hoop's clamp's bottom `up` px over the floor, over ring-c's pole."""
    hp, post = hoop(), pic("ring-c")
    foot = post.crop((9, 96, 25, 102))                      # the foot
    rod = post.crop((9, 70, 25, 71))                        # a row of the pole
    h = up + hp.height
    o = Image.new("RGBA", (24, h))
    for y in range(hp.height - 1, h - 5):
        o.alpha_composite(rod, (4, y))
    o.alpha_composite(foot, (4, h - 6))
    o.alpha_composite(hp, (2, 0))
    return o


def tv():
    s = pic("tv-a").crop((3, 3, 69, 41))
    o = Image.new("RGBA", (s.width + 6, s.height + 6), (26, 22, 34, 255))
    d = ImageDraw.Draw(o)
    d.rectangle([1, 1, o.width - 2, o.height - 2], outline=(62, 60, 80, 255))
    o.alpha_composite(s, (3, 3))
    return o


def drone(k=0):
    b = pic("drone-a")
    o = Image.new("RGBA", (36, 18))
    o.alpha_composite(b, (4, 2))
    d = ImageDraw.Draw(o)
    for cx in (9, 26):
        w = (7, 4)[k % 2]
        d.line([(cx - w, 4), (cx + w, 4)], fill=(205, 228, 238, 255))
    return o


def place():
    im = NOW.crop((N(A), 0, N(B), 144)).copy()
    bare = NOW.crop((N(69.5), 0, N(69.5) + 48, 144))
    for x in range(X(59.5), X(73.8), 48):
        im.paste(bare.crop((0, 0, min(48, X(73.8) - x), 144)), (x, 0))
    return im


def at(im, p, m, up=0):
    im.alpha_composite(p, (X(m) - p.width // 2, FLOOR - up - p.height))


def piece(im, m, name, up=0):
    r = SHIP[name]["frame"]
    at(im, ATLAS.crop((r["x"], r["y"], r["x"] + r["w"], r["y"] + r["h"])), m, up)


def room(im, machine, pilot):
    d = ImageDraw.Draw(im)
    for y, c in ((30, (240, 79, 120)), (36, (48, 225, 185))):        # the neon tubes over the snack corner
        g = Image.new("RGBA", im.size)
        ImageDraw.Draw(g).rectangle([X(60.0), y - 3, X(65.0), y + 4], fill=c + (40,))
        im.alpha_composite(g)
        d.rectangle([X(60.0), y - 1, X(65.0), y + 2], fill=(20, 40, 48))
        d.rectangle([X(60.0) + 1, y, X(65.0) - 1, y + 1], fill=c)
    for k, x in enumerate(range(X(65.75), X(73.0), 10)):             # the racing band
        for r in range(2):
            d.rectangle([x, 22 + r * 5, x + 9, 26 + r * 5], fill=(176, 196, 196) if (k + r) % 2 else (18, 40, 48))
    m = pic(machine)
    at(im, m.crop(m.getbbox()), 61.0)
    piece(im, 63.9, "bar-table-lt")
    piece(im, 63.2, "chrome-stool-lt" if "chrome-stool-lt" in SHIP else "chrome-stool")
    piece(im, 64.6, "chrome-stool-lt" if "chrome-stool-lt" in SHIP else "chrome-stool")
    at(im, wash(tv()), 68.4, 52)
    at(im, wash(ring(36)), 66.5)
    at(im, wash(pink(ring(34))), 70.3)
    piece(im, 68.4, "beanbag-blue-lt", -1)
    p = pic(pilot)
    at(im, wash(p.crop(p.getbbox()).transpose(Image.FLIP_LEFT_RIGHT)), 72.3, -1)
    im.alpha_composite(drone(), (X(69.35), FLOOR - 70))


def her(im, m):
    h = Image.open(ROOT / "assets/source/entourage/inputs/style-her.png").convert("RGBA")
    at(im, h, m, -1)


def main():
    im = place()
    room(im, "machine-a", "pilot-a")
    her(im, 62.15)
    her(im, 71.2)
    Z = 2
    rows = [im.crop((X(57), 0, X(65.65), 144)), im.crop((X(65.65), 0, X(74.3), 144))]
    o = Image.new("RGB", (rows[0].width * Z, 288 * 2 + 6), (255, 255, 255))
    for i, r in enumerate(rows):
        o.paste(r.resize((r.width * Z, 288), Image.NEAREST).convert("RGB"), (0, i * 294))
    o.save(HERE / "pt3-art.png")
    # The tries side by side.
    s = Image.new("RGBA", (270, 80), WALL + (255,))
    x = 8
    for n in ("machine-a", "machine-b", None, "pilot-a", "pilot-b"):
        if n is None:
            s.alpha_composite(Image.open(ROOT / "assets/source/entourage/inputs/style-her.png").convert("RGBA"), (x, 76 - 59))
            x += 32
            continue
        p = pic(n)
        p = p.crop(p.getbbox())
        s.alpha_composite(p, (x, 76 - p.height))
        x += p.width + 10
    s = s.crop((0, 0, x, 80)).resize((x * 4, 320), Image.NEAREST).convert("RGB")
    t = Image.new("RGB", (s.width, 350), (255, 255, 255))
    t.paste(s, (0, 0))
    F = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 20)
    d = ImageDraw.Draw(t)
    for mx, w in ((26, "GL"), (74, "GM"), (172, "GN"), (236, "GO")):
        d.text((mx * 4, 324), w, fill=(0, 0, 0), font=F, anchor="ma")
    t.save(HERE / "pt3-art-tries.png")
    print(o.size, t.size)


if __name__ == "__main__":
    main()
