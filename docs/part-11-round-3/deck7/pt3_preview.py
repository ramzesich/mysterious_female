"""Deck 7's play-test, 3: Entourage's drone and cans as the rough has them (pt3_rough.py), in the approved art (pt3_art.py), with
the pilot's two clips (flying; her goggles up at a hit) and a can by rule. Into pt3-preview.gif and pt3-preview.png.

    python docs/part-11-round-3/deck7/pt3_preview.py"""
import math

from PIL import Image, ImageDraw

import pt3_art as A
import pt3_rough as R

CLIPS = A.ROOT / "assets/source/entourage/clips"
room = A.place()
_d, A.drone = A.drone, lambda k=0: Image.new("RGBA", (1, 1))
at0 = A.pic
A.pic = lambda n: Image.new("RGBA", (4, 4), (0, 0, 0, 255)) if n == "none" else at0(n)
A.room(room, "machine-a", "none")
A.pic, A.drone = at0, _d
# (the stand-in for the pilot off again)
bare = A.NOW.crop((A.N(69.5), 0, A.N(69.5) + 48, 144))
room.paste(bare.crop((0, 100, 48, 137)), (A.X(71.9), 100))
R.BASE = room
FLY = [A.wash(Image.open(CLIPS / f"fly-a/{k}.png").convert("RGBA").transpose(Image.FLIP_LEFT_RIGHT)) for k in range(8)]
OOPS = [A.wash(Image.open(CLIPS / f"oops-b/{k}.png").convert("RGBA").transpose(Image.FLIP_LEFT_RIGHT)) for k in range(9)]
DRONE = [A.drone(0), A.drone(1)]
NEAR = []                                                  # each ring's near half: over the drone
for m, up, c in ((66.5, 36, lambda i: i), (70.3, 34, A.pink)):
    r = A.wash(c(A.ring(up)))
    NEAR.append((r.crop((0, 0, 11, 66)), A.X(m) - r.width // 2, R.FLOOR - r.height))


def drone(f, x, y, t, tilt=0):
    p = DRONE[int(t * 20) % 2]
    if tilt:
        o = Image.new("RGBA", p.size)
        for c in range(p.width):
            o.alpha_composite(p.crop((c, 0, c + 1, p.height)), (c, max(0, min(2, 1 + round((c - 18) * tilt / 16)))))
        p = o
    f.alpha_composite(p, (round(x) - 18, round(y) - 9))
    for n, nx, ny in NEAR:
        if abs(x - nx - 12) < 24:
            f.alpha_composite(n, (nx, ny))


oops = [None]


def pilot(f, t, hit=False):
    if hit and oops[0] is None:
        oops[0] = t
    if not hit:
        oops[0] = None
    if hit:
        k = int((t - oops[0]) * 10)
        p = OOPS[min(k, 6 + k % 2 if k > 6 else k)]
    else:
        p = FLY[int(t * 9) % 8]
    f.alpha_composite(p, (round(R.X(72.3)) - 32, R.FLOOR - 64 + 1))


def upright(col):
    """A soda can, 7 x 10: its rim, its label, a lit column."""
    k = lambda q: tuple(max(0, min(255, round(c * q))) for c in col) + (255,)
    o = Image.new("RGBA", (7, 10))
    d = ImageDraw.Draw(o)
    d.rectangle([0, 1, 6, 8], fill=(36, 26, 40, 255))
    d.rectangle([1, 0, 5, 9], fill=(36, 26, 40, 255))
    d.rectangle([1, 2, 5, 7], fill=k(1))
    d.line([(5, 2), (5, 7)], fill=k(0.65))
    d.line([(2, 2), (2, 7)], fill=k(1.45))
    d.rectangle([3, 4, 4, 5], fill=(250, 250, 250, 255))
    d.line([(1, 1), (5, 1)], fill=(205, 214, 222, 255))
    d.line([(1, 8), (5, 8)], fill=(150, 158, 170, 255))
    return o


def turns(col):
    """Eight of them, an eighth of a turn apart, on 13 x 13."""
    big = Image.new("RGBA", (13 * 8, 13 * 8))
    u = upright(col).resize((56, 80), Image.NEAREST)
    big.alpha_composite(u, (24, 12))
    out = []
    for k in range(8):
        r = big.rotate(-45 * k, Image.NEAREST, center=(52, 52))
        out.append(Image.fromarray(__import__("numpy").array(r)[4::8, 4::8]))
    return out


CANS = [turns(c) for c in ((214, 48, 60), (238, 140, 40), (66, 160, 72), (66, 110, 220))]


def can(f, x, h, a, i):
    k = round(a / (math.pi / 4)) % 8
    p = CANS[i % 4][k]
    b = p.getbbox()
    f.alpha_composite(p, (round(x) - 6, R.FLOOR - round(h) - b[3] + 1))


def cans(f, t, shots, gone=None):
    out = []
    for i, (s, way) in enumerate(shots):
        u = t - s
        if u < 0:
            continue
        x = R.MACHINE - 5 + way * 8
        if u < 0.36:
            x += way * 110 * u
            h = 9 + 60 * u - 235 * u * u
            far = 0
        else:
            q = u - 0.36
            T = 2 * R.SPREAD / 105
            far = R.SPREAD if q >= T else 105 * q - 105 * q * q / (2 * T)        # (slowing to a stop)
            x += way * (40 + far)
            h = 0
        rolling = far < R.SPREAD
        out.append((x, max(0, h), rolling))
        hopd = 0 if u < 0.36 or not rolling else abs(math.sin(far / 13)) * 3 * (1 - far / R.SPREAD)
        a = (x - R.MACHINE) / 5 if rolling else way * math.pi / 2
        can(f, x, max(0, h) + hopd, a, i)
    return out


R.drone, R.pilot, R.cans = drone, pilot, cans
R.kicked = lambda f, d, cx: can(f, cx, 0, cx / 5, 0)
R.SHOTS1 = [(0.2, -1), (2.2, 1), (4.35, 1), (5.75, -1)]
R.SHOTS3 = [(0.75, 1)]


def main():
    frames, keep = [], []
    for fn, secs, marks in ((R.one, 6.6, (0.9, 2.45, 5.3)), (R.two, R.HIT + 3.6, (R.HIT + 0.6, R.HIT + 2.2)), (R.three, 3.0, (1.6,))):
        cam = None
        for i in range(int(secs * R.FPS)):
            t = i / R.FPS
            f, x = fn(t)
            c = min(max(x - 240, 0), f.width - R.W)
            cam = c if cam is None else cam + (c - cam) * 0.3
            g = f.crop((round(cam), 0, round(cam) + R.W, 144)).convert("RGB")
            frames.append(g.resize((R.W * 2, 288), Image.NEAREST))
            if any(abs(t - m) < 0.024 for m in marks):
                keep.append(g)
        frames += [frames[-1]] * 8
    both = Image.new("RGB", (R.W * 2, 288 * 3))
    for k, i in enumerate((20, 118, 180)):
        both.paste(frames[i], (0, 288 * k))
    pal = both.quantize(256)
    out = [f.quantize(palette=pal, dither=Image.Dither.NONE) for f in frames]
    out[0].save(R.HERE / "pt3-preview.gif", save_all=True, append_images=out[1:], duration=50, loop=0)
    sh = Image.new("RGB", (R.W * 2 + 8, 148 * ((len(keep) + 1) // 2)), (255, 255, 255))
    for i, g in enumerate(keep):
        sh.paste(g, (i % 2 * (R.W + 8), i // 2 * 148))
    sh = sh.resize((sh.width * 2, sh.height * 2), Image.NEAREST)
    sh.save(R.HERE / "pt3-preview.png")
    print(len(frames), len(keep), sh.size)


if __name__ == "__main__":
    main()

