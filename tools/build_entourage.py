"""Entourage, the teen club (deck 7), from the toy car's table aft, redecorated round its two hazards (deck 7's play-test, 3; the
user, 2026-12-07; src/world/entourage.js): the racing drone and its pilot, the vending machine and its cans. From
assets/source/entourage/ (its README has the jobs), in their own colours, what stands at the back washed 12% toward the room's
wall as its other pieces are, into assets/ship/entourage/ with entourage.json (each piece's place):

  wall      the neon tubes over the snack corner, the racing band over the drone's course (drawn: flat by nature)
  machine   the vending machine, full colour (its cans trip her)
  tv        the drone's camera's picture, framed
  ring-*    the two racing rings on their stands: the generated hoop, 16 rows taller (the user: "stretch the rings
            vertically"), on the other try's pole; `-near` its near half alone, drawn over the drone as it flies through
  pilot     64 x 64: 0-7 flying, 8-16 her goggles up, 17 her beanbag empty (after the catch)
  drone     36 x 20: level, nose down either way, two blades' frames each
  cans      13 x 13: four colours, eight turns each

    python tools/build_entourage.py"""
import colorsys
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
SRC, OUT = ROOT / "assets/source/entourage", ROOT / "assets/ship/entourage"
WALL, WASH = (11, 74, 80), 0.12
PINK, MINT = (240, 79, 120), (48, 225, 185)
# Where things stand, m (the user's approved layout); px over the floor of their bottom row (negative: under it).
AT = dict(neon=(60.0, 65.0), band=(65.75, 73.0), machine=61.0, tv=(68.4, 52), rings=[("mint", 66.5, 36), ("pink", 70.3, 34)], pilot=(72.3, -1))


def pic(n):
    return Image.open(SRC / f"{n}.png").convert("RGBA")


def trim(im):
    return im.crop(im.getbbox())


def wash(im, k=WASH):
    a = np.array(im).astype(float)
    a[..., :3] = np.round(a[..., :3] + (np.array(WALL) - a[..., :3]) * k)
    return Image.fromarray(a.astype("uint8"))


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
    """The generated hoop (19 x 51), `n` rows taller: rows of its sides repeated evenly, its crown and its clamp as they are."""
    h = trim(pic("ring-b"))
    a, b = 4, 40
    rep = [a + int((k + 0.5) * (b - a) / n) for k in range(n)]
    o, y = Image.new("RGBA", (h.width, h.height + n)), 0
    for r in range(h.height):
        for _ in range(1 + rep.count(r)):
            o.alpha_composite(h.crop((0, r, h.width, r + 1)), (0, y))
            y += 1
    return o


def ring(up):
    """The hoop's clamp's bottom `up` px over the floor, on the pole."""
    hp, post = hoop(), pic("ring-c")
    foot, rod = post.crop((9, 96, 25, 102)), post.crop((9, 70, 25, 71))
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
    ImageDraw.Draw(o).rectangle([1, 1, o.width - 2, o.height - 2], outline=(62, 60, 80, 255))
    o.alpha_composite(s, (3, 3))
    return o


def drone(k, tilt):
    b = pic("drone-a")
    o = Image.new("RGBA", (36, 20))
    o.alpha_composite(b, (4, 3))
    d = ImageDraw.Draw(o)
    for cx in (9, 26):
        w = (7, 4)[k]
        d.line([(cx - w, 5), (cx + w, 5)], fill=(205, 228, 238, 255))
    if not tilt:
        return o
    t = Image.new("RGBA", o.size)
    for c in range(o.width):
        t.paste(o.crop((c, 0, c + 1, 20)), (c, max(-1, min(1, round((c - 18) * tilt / 16)))))
    return t


def can(col):
    """A soda can, 7 x 10: its rims, its side lit."""
    def k(q):
        return tuple(max(0, min(255, round(c * q))) for c in col) + (255,)
    ink = (36, 26, 40, 255)
    o = Image.new("RGBA", (7, 10))
    d = ImageDraw.Draw(o)
    d.rectangle([0, 1, 6, 8], fill=ink)
    d.rectangle([1, 0, 5, 9], fill=ink)
    d.rectangle([1, 2, 5, 7], fill=k(1))
    d.line([(5, 2), (5, 7)], fill=k(0.65))
    d.line([(2, 2), (2, 7)], fill=k(1.45))
    d.rectangle([3, 4, 4, 5], fill=(250, 250, 250, 255))
    d.line([(1, 1), (5, 1)], fill=(205, 214, 222, 255))
    d.line([(1, 8), (5, 8)], fill=(150, 158, 170, 255))
    return o


def turns(col):
    big = Image.new("RGBA", (104, 104))
    big.alpha_composite(can(col).resize((56, 80), Image.NEAREST), (24, 12))
    return [Image.fromarray(np.array(big.rotate(-45 * k, Image.NEAREST, center=(52, 52)))[4::8, 4::8]) for k in range(8)]


def neon(w):
    o = Image.new("RGBA", (w, 18))
    for y, c in ((6, PINK), (12, MINT)):
        g = Image.new("RGBA", o.size)
        ImageDraw.Draw(g).rectangle([0, y - 3, w - 1, y + 4], fill=c + (40,))
        o.alpha_composite(g)
    d = ImageDraw.Draw(o)
    for y, c in ((6, PINK), (12, MINT)):
        d.rectangle([0, y - 1, w - 1, y + 2], fill=(20, 40, 48, 255))
        d.rectangle([1, y, w - 2, y + 1], fill=c + (255,))
    return o


def band(w):
    o = Image.new("RGBA", (w // 10 * 10, 10))
    d = ImageDraw.Draw(o)
    for k in range(o.width // 10):
        for r in range(2):
            d.rectangle([k * 10, r * 5, k * 10 + 9, r * 5 + 4], fill=(176, 196, 196, 255) if (k + r) % 2 else (18, 40, 48, 255))
    return o


def strip(ims):
    o = Image.new("RGBA", (ims[0].width * len(ims), ims[0].height))
    for i, im in enumerate(ims):
        o.paste(im, (i * im.width, 0))
    return o


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    places = []                                             # [picture, its left m (or middle), px over the floor of its bottom, 'left'/'mid']

    def save(im, name, m=None, up=0, how="mid", depth=None):
        im.save(OUT / f"{name}.png")
        if m is not None:
            places.append([name, m, up, how, depth])
    n0, n1 = AT["neon"]
    save(neon(round((n1 - n0) * 48)), "neon", n0, 136 - 24 - 18, "left", "wall")
    b0, b1 = AT["band"]
    save(band(round((b1 - b0) * 48)), "band", b0, 136 - 22 - 10, "left", "wall")
    save(wash(tv()), "tv", *AT["tv"], "mid", "wall")
    for name, m, up in AT["rings"]:
        r = ring(up)
        r = wash(pink(r) if name == "pink" else r)
        save(r, f"ring-{name}", m, 0, "mid", "back")
        near = r.copy()
        near.paste((0, 0, 0, 0), (11, 0, r.width, r.height))
        near.paste((0, 0, 0, 0), (0, r.height - up - 1, r.width, r.height))
        save(near, f"ring-{name}-near", m, r.height - near.height, "mid", "near")
    save(trim(pic("machine-a")), "machine")
    fly = [pic(f"clips/fly-a/{k}") for k in range(8)]
    oops = [pic(f"clips/oops-b/{k}") for k in range(9)]
    bag = pic("tries/pilot-bag")
    strip([wash(p.transpose(Image.FLIP_LEFT_RIGHT)) for p in fly + oops + [bag]]).save(OUT / "pilot.png")
    strip([drone(k, t) for t in (0, -2, 2) for k in (0, 1)]).save(OUT / "drone.png")
    strip([t for c in ((214, 48, 60), (238, 140, 40), (66, 160, 72), (66, 110, 220)) for t in turns(c)]).save(OUT / "cans.png")
    (OUT / "entourage.json").write_text(json.dumps(dict(places=places, machine=AT["machine"], rings=[r[1] for r in AT["rings"]], pilot=AT["pilot"])) + "\n", encoding="utf8")
    for f in sorted(OUT.glob("*.png")):
        print(f.name, Image.open(f).size)


if __name__ == "__main__":
    main()
