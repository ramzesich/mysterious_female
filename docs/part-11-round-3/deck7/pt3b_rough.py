"""Deck 7's play-test, 3, the forward lobby: GF, the florist behind her bouquet, a moving rough, no generations. Stand-ins: the
minibar stewardess with her hair greyed is the florist, the bouquet is the vases' own blooms heaped, the two urns are drawn.
1: she carries it from one urn to the other, at each her back to us (out of her way); Bumbusik waits and passes. 2: run into.
Into pt3b-rough.gif (2x, 50 ms a frame) and pt3b-rough.png (moments).

    python docs/part-11-round-3/deck7/pt3b_rough.py"""
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SPR = ROOT / "assets/sprites"
A, B, FLOOR, FPS, W = 72, 84, 136, 20, 480
INK = (46, 34, 47, 255)


def bare():
    """The lobby without her, from the renderer, kept in pt3b-base.png."""
    p = HERE / "pt3b-base.png"
    if not p.exists():
        sys.path.insert(0, str(ROOT / "tools"))
        import playtest as pt
        import walk
        from playtest import D7, exact_x as X
        S = "window.__ship"
        b = pt.Browser(stepped=True)
        try:
            b.open("?reset&play", start=None)
            pt.wait(1.0)
            b.eval(f"{S}.spawnAt({{x: {X(76.4)}, y: {D7}}})")
            pt.wait(1.0)
            a = Image.new("RGB", (int(X(B)) - int(X(A)), 144))
            for lo, hi in ((72, 78), (78, 84)):
                b.eval(f"(() => {{ const c = {S}.cameras.main; c.stopFollow(); c.centerOn({X((lo + hi) / 2)}, {D7 - 60}); {S}.player.setAlpha(0); }})()")
                b.advance(0.4, draw=False)
                b.eval(f"{S}.player.setAlpha(0)")
                img = walk.snap(b)
                v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
                x0, x1 = int(X(lo)), int(X(hi))
                a.paste(img.crop((int(x0 - v[0]), int(D7 - 136 - v[1]), int(x1 - v[0]), int(D7 + 8 - v[1]))), (x0 - int(X(A)), 0))
        finally:
            b.close()
        a.save(p)
    return Image.open(p).convert("RGBA")


def X(m):
    return (m - A) * 48


HM, HI = json.loads((SPR / "her.json").read_text(encoding="utf8")), Image.open(SPR / "her.png").convert("RGBA")
MM, MI = json.loads((SPR / "her-mishaps.json").read_text(encoding="utf8")), Image.open(SPR / "her-mishaps.png").convert("RGBA")
PM, PI = json.loads((SPR / "people.json").read_text(encoding="utf8")), Image.open(SPR / "people.png").convert("RGBA")
SM, SI = json.loads((ROOT / "assets/ship/ship.json").read_text(encoding="utf8")), Image.open(ROOT / "assets/ship/ship.png").convert("RGBA")


def cell(img, i, cols, c):
    return img.crop((i % cols * c, i // cols * c, i % cols * c + c, i // cols * c + c))


def piece(name):
    q = SM["frames"][name]["frame"]
    return SI.crop((q["x"], q["y"], q["x"] + q["w"], q["y"] + q["h"]))


def grey(im):
    im = im.copy()
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            if a and y < 34 and r > g + 30 and r < 215:            # (her ginger hair)
                l = (r * 2 + g) // 3 + 40
                px[x, y] = (min(l, 215), min(l, 210), min(l + 8, 225), 255)
            elif a and y > 34 and (b > g + 25 and b > 110 or min(r, g, b) > 170):      # (her basket of bottles: her apron)
                px[x, y] = (11, 118, 112, 255)
    return im


V = piece("flower-vase")
BLOOM = V.crop((0, 0, 19, 15))


def bouquet():
    """38 x 46: the paper's cone at the foot, its blooms' heap over it; its middle is the heap's."""
    o = Image.new("RGBA", (40, 50), (0, 0, 0, 0))
    d = ImageDraw.Draw(o)
    d.polygon([(10, 28), (29, 28), (22, 49), (17, 49)], fill=(236, 226, 200), outline=INK)
    d.line([(14, 40), (25, 40)], fill=(214, 60, 90), width=2)
    d.ellipse([2, 3, 37, 35], fill=(40, 92, 60), outline=INK)
    for i, (x, y) in enumerate(((1, 13), (20, 14), (11, 19), (3, 4), (18, 3), (10, 0), (0, 20), (21, 21), (10, 10))):
        b = BLOOM if i % 2 else BLOOM.transpose(Image.FLIP_LEFT_RIGHT)
        o.alpha_composite(b, (x, y))
    return o


BQ = bouquet()
HATQ = BQ.crop((0, 0, 40, 36))


def hat():
    """The blooms come down over her hair: a bonnet of them, 30 wide, her face under it."""
    o = Image.new("RGBA", (30, 24), (0, 0, 0, 0))
    for i, (x, y) in enumerate(((0, 8), (11, 9), (2, 2), (10, 1), (6, 0), (6, 6))):
        o.alpha_composite(BLOOM if i % 2 else BLOOM.transpose(Image.FLIP_LEFT_RIGHT), (x, y))
    return o


HAT = hat()


def urn(f, m, full):
    x, d = round(X(m)), ImageDraw.Draw(f)
    d.rectangle([x - 8, FLOOR - 16, x + 7, FLOOR - 1], fill=(222, 208, 180), outline=INK)
    d.rectangle([x - 10, FLOOR - 18, x + 9, FLOOR - 15], fill=(240, 230, 205), outline=INK)
    d.polygon([(x - 8, FLOOR - 32), (x + 7, FLOOR - 32), (x + 4, FLOOR - 19), (x - 5, FLOOR - 19)], fill=(78, 124, 158), outline=INK)
    if full:
        f.alpha_composite(HATQ, (x - 20, FLOOR - 64))


def florist(f, x, clip, k, way, dy=1):
    P = PM["people"]["minibar"]
    i = P["anims"]["walk"][k % 6] if clip == "walk" else P[clip]
    c = grey(cell(PI, i, PM["cols"], PM["cell"]))
    if way < 0 and clip in ("walk", "stand"):
        c = c.transpose(Image.FLIP_LEFT_RIGHT)
    f.alpha_composite(c, (round(x) - 40, FLOOR - 80 + dy))


def carried(f, x, way, bob):
    f.alpha_composite(BQ if way > 0 else BQ.transpose(Image.FLIP_LEFT_RIGHT), (round(x) + way * 13 - 20, FLOOR - 66 + bob))


def her(f, clip, k, x, flip):
    a = HM["anims"][clip]
    c = cell(HI, a[k % len(a)], 48, 84)
    if flip:
        c = c.transpose(Image.FLIP_LEFT_RIGHT)
    f.alpha_composite(c, (round(x) - 42, FLOOR - 84 + 1))


FWD, AFT, SPEED, RUN = 75.45, 80.95, 62, 140                   # (the urns' middles in m; she stops 14 px short of each, on the lobby's side)
BASE = bare()


def stopx(m):
    return X(m) + (16 if m == FWD else -16)


def one(t):
    """She comes forward with it, sets it in the forward urn; Bumbusik, stood by the door, goes by; back she takes it."""
    f = BASE.copy()
    walk = (stopx(AFT) - stopx(FWD)) / SPEED
    set_, stay = walk, 2.6
    u = t - set_
    fus = 0 <= u < stay
    urn(f, FWD, fus)
    urn(f, AFT, False)
    hx = X(74.55) if t > 0.5 else X(73.4) + (t / 0.5) * (X(74.55) - X(73.4))
    if u > 0.45:
        hx += RUN * (u - 0.45)
    if u < 0:
        x, way = stopx(AFT) - SPEED * t, -1
        clip = "walk"
    elif fus:
        x, way, clip = stopx(FWD), -1, "back"
    else:
        x, way, clip = stopx(FWD) + SPEED * (u - stay), 1, "walk"
    k = int(t * 8)
    sh = 0
    if fus and stay - u < 0.7:
        sh = [0, 1, 0, -1][int(t * 10) % 4]                         # (not right: her head shakes)
    florist(f, x + sh, clip, k, way)
    if not fus:
        carried(f, x, way, [0, 0, 1, 1, 0, 1][k % 6])
    if t < 0.5 or u > 0.45:
        her(f, "run", int(t * 14), hx, False)
    else:
        her(f, "stand", 0, hx, False)
    return f, hx


def seat_drop():
    """px lower her seated frame must be for her bottom to stand on her standing feet's row."""
    ids = MM["anims"]["cart-bounce"]
    c = cell(MI, ids[-1], MM["cols"], 112)
    return [sum(1 for x in range(112) if c.getpixel((x, y))[3]) for y in range(100, 112)]


HIT, REACH = 0.9, 34
CX = X(77.9)                                                    # (the florist at the contact)


def two(t):
    f = BASE.copy()
    urn(f, FWD, False)
    urn(f, AFT, False)
    u = t - HIT
    fx = CX - SPEED * min(u, 0)
    hx = CX - REACH + RUN * min(u, 0)
    k = int(t * 8)
    florist(f, fx + (3 if u > 0 else 0), "walk" if u < 0 else "front" if u > 0.7 else "stand", k, -1)
    if u < 0:
        carried(f, fx, -1, [0, 0, 1, 1, 0, 1][k % 6])
        her(f, "run", int(t * 14), hx, False)
        return f, hx
    ids = MM["anims"]["cart-bounce"]
    j = min(len(ids) - 1, int(u * 10))
    c = cell(MI, ids[j], MM["cols"], 112)
    gx = round(hx) - 18
    low = 2 if j >= 3 else 0
    f.alpha_composite(c, (gx - 56, FLOOR - 112 + low))
    last = cell(MI, ids[-1], MM["cols"], 112)
    top = last.getbbox()[1]
    xs = [x for x in range(112) for y in range(top, top + 4) if last.getpixel((x, y))[3]]
    head = gx - 56 + sum(xs) / len(xs), FLOOR - 112 + 2 + top
    a, b = (fx - 13, FLOOR - 48), (head[0], head[1] - 6)
    LAND = 0.8
    if u < LAND:
        q = u / LAND
        x = a[0] + (b[0] - a[0]) * q
        y = a[1] + (b[1] - a[1]) * q - 150 * q * (1 - q) * 0.9
        im = BQ.rotate(-90 * int(q * 2.999), expand=True)
        f.alpha_composite(im, (round(x - im.width / 2), max(0, round(y - im.height / 2))))
    else:
        f.alpha_composite(HAT, (round(b[0] - 15), round(head[1] - 10)))
    for i in range(7):                                          # (petals)
        v = u - LAND - 0.06 * i
        if v > 0:
            px = head[0] - 24 + i * 8 + 3 * (i % 2)
            py = min(head[1] - 12 + 26 * v + 4 * (i % 3), FLOOR - 1)
            ImageDraw.Draw(f).rectangle([px, py, px + 1, py + 1], fill=[(232, 110, 150), (250, 170, 80), (240, 80, 100)][i % 3])
    return f, hx


def main():
    print("rows 100-111 of her sat frame:", seat_drop())
    c = cell(HI, HM["anims"]["stand"][0], 48, 84)
    print("stand bbox", c.getbbox())
    frames, keep = [], []
    for fn, secs, marks in ((one, 8.2, (1.0, 3.0, 5.0, 5.4, 7.6)), (two, HIT + 2.9, (0.75, HIT + 0.4, HIT + 2.2))):
        cam = None
        for i in range(int(secs * FPS)):
            t = i / FPS
            f, x = fn(t)
            c = min(max(x - 240, 0), BASE.width - W)
            cam = c if cam is None else cam + (c - cam) * 0.3
            g = f.crop((round(cam), 0, round(cam) + W, 144)).convert("RGB")
            frames.append(g.resize((W * 2, 288), Image.NEAREST))
            if any(abs(t - m) < 0.024 for m in marks):
                keep.append(g)
        frames += [frames[-1]] * 8
    both = Image.new("RGB", (W * 2, 288 * 2))
    both.paste(frames[30], (0, 0))
    both.paste(frames[-10], (0, 288))
    pal = both.quantize(220)
    out = [f.quantize(palette=pal, dither=Image.Dither.NONE) for f in frames]
    out[0].save(HERE / "pt3b-rough.gif", save_all=True, append_images=out[1:], duration=50, loop=0)
    sh = Image.new("RGB", (W * 2 + 8, 148 * ((len(keep) + 1) // 2)), (255, 255, 255))
    for i, g in enumerate(keep):
        sh.paste(g, (i % 2 * (W + 8), i // 2 * 148))
    sh.resize((sh.width * 2, sh.height * 2), Image.NEAREST).save(HERE / "pt3b-rough.png")
    print(len(frames), len(keep), sh.size)


if __name__ == "__main__":
    main()
