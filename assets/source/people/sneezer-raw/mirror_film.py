"""The sneeze as a moving rough over the salon at 12% (nothing built, no clip made: his head moved by hand, her built fall and dazed sit):
Mirrored (the user, 2026-12-15: "Let's mirror this scene"): he sits by the doorway, his back to it, the manicure table forward of him.
sz-mirror-1-in.gif, sz-mirror-2-hit.gif, sz-mirror.png, sz-salon5.png."""
import json
from pathlib import Path
import salon3 as S
from PIL import Image, ImageDraw, ImageFont
P, HERE, SHIP = S.P, S.HERE, S.SHIP
K = .12
VX, VY = [float(t) for t in (HERE / "salon-view2.txt").read_text().split()]
px = lambda m: S.X(m) - VX
C = round(px(63.31)) - 8                               # the axis: the dryer's foot to the far stool, 61.76 to 64.87 m; then all of it a wallpaper stripe (16 px) forward (the user)
FY = round(S.F - VY)                                   # (the floor's row in the view)
meta = json.load(open(P.ROOT / "assets/sprites/her.json")); sheet = Image.open(P.ROOT / "assets/sprites/her.png").convert("RGBA")
heads = json.load(open(P.ROOT / "assets/sprites/heads.json"))["her"]


def room():
    a, b = (Image.open(HERE / f"salon-bare{n}.png").convert("RGBA") for n in ("", "2"))
    x0, x1 = round(px(60.6)), round(px(61.6)); b.paste(a.crop((x0, 60, x1, 200)), (x0, 60))      # (she is at another place in each)
    full = b.copy(); fy = FY - 88
    put = lambda im, p, m, col, up=0: im.alpha_composite(p, (round(S.X(m) - col - VX), fy + up))
    for m, who in ((57.0, "chair"), (59.9, "client")):
        put(b, S.wash(S.STILL("table"), K), m, 60); put(b, S.wash(S.STILL(who), K), m, 60)
    t = S.wash(S.table(1), K).transpose(Image.FLIP_LEFT_RIGHT); b.alpha_composite(t, (2 * C - (round(S.X(64.0) - 47 - VX) + 96), fy + 32))
    x0, x1 = round(px(58.55)), round(px(59.5))
    for x in range(x0, x1):
        for y in range(fy + 10, fy + 88):
            c = full.getpixel((x, y))[:3]
            if min(sum(abs(c[k] - w[k]) for k in range(3)) for w in (S.WALL, (212, 221, 203), full.getpixel((x0 - 1, y))[:3])) > 34:
                # (he stands there at 20%, the game's: to 12%)
                b.putpixel((x, y), tuple(max(0, min(255, round((c[k] - .2 * SHIP[k]) / .8 * (1 - K) + K * SHIP[k]))) for k in range(3)) + (255,))
    return b


MAN = S.man()


def man(dx=0, dy=0, bare=False):
    """His head (rows 33 to 48, hood apart) moved; `bare`: the slice off, a shut eye."""
    im = MAN.copy(); box = (36, 33, 58, 49); h = im.crop(box)
    if bare:
        for x in range(45, 52):
            for y in range(37, 43):
                r, g, b, a = MAN.getpixel((x, y))
                if a and (g > r or (g - b > 25 and r + g + b > 560)) and x < 51:
                    h.putpixel((x - 36, y - 33), (237, 174, 135, 255))
        for x in range(46, 50):
            h.putpixel((x - 36, 41 - 33), (92, 54, 44, 255))
    if dx or dy:
        for x in range(box[0], box[2]):
            for y in range(box[1], box[3] - 1):
                im.putpixel((x, y), (0, 0, 0, 0))
        im.alpha_composite(h, (box[0] + dx, box[1] + dy))
        hood = MAN.crop((0, 0, 96, 33)); im.paste(hood, (0, 0), hood)
    elif bare:
        im.paste(h, box[:2])
    return S.wash(im, K).transpose(Image.FLIP_LEFT_RIGHT)


def slice_(turn=0):
    """A slice, 7 px across: turned in its flight it thins to its edge."""
    h = (7, 5, 2, 5)[turn % 4]; im = Image.new("RGBA", (7, 7)); d = ImageDraw.Draw(im); y = (7 - h) // 2
    if h == 2:
        d.line((0, 3, 6, 3), fill=(47, 110, 60, 255)); d.line((0, 4, 6, 4), fill=(30, 74, 44, 255)); return im
    d.ellipse((0, y, 6, y + h - 1), fill=(228, 242, 170, 255), outline=(47, 120, 62, 255))
    for p in ((2, 3), (4, 3), (3, 2 if h == 7 else 3), (3, 4 if h == 7 else 3)):
        im.putpixel(p, (160, 200, 100, 255))
    return im


def her(clip, i, x, west, on=False):
    f = meta["anims"][clip][0 if False else 0] if isinstance(meta["anims"][clip][0], int) and False else meta["anims"][clip][i % len(meta["anims"][clip])]
    r, c = divmod(f, meta["cols"]); im = sheet.crop((c * 84, r * 84, c * 84 + 84, r * 84 + 84))
    if on:
        hs = heads[clip]; hx, hy, _ = hs[i % len(hs)]; im.alpha_composite(slice_(), (round(hx) - 1, round(hy) - 4))
    return (im.transpose(Image.FLIP_LEFT_RIGHT) if west else im), round(x) - 42


EYE = (2 * C - (round(S.X(62.3) - 48 - VX) + 49), 48)             # his eye: column in the view, px over the floor
V = ((150, 70), (105, 95)); G = 300
DT = .06
SNEEZE = 2.1


def flight(k, t):
    vx, vy = V[k]; y = EYE[1] + vy * t - G * t * t / 2
    if y <= 1:
        t = (vy + (vy * vy + 2 * G * (EYE[1] - 1)) ** .5) / G; return EYE[0] - vx * t, 1, True
    return EYE[0] - vx * t, y, False


def film(kind):
    base, out, hit = room(), [], None
    T = 0
    while T < (6.4 if kind == "miss" else 6.0):
        im = base.copy(); t = T - SNEEZE
        # him
        if t < -1.1: m = man()
        elif t < -.6: m = man(-1, 0)
        elif t < -.25: m = man(-1, 0) if int(T / .12) % 2 else man(-2, 0)
        elif t < 0: m = man(-3, 0)
        elif t < .12: m = man(3, 3, True)
        elif t < .5: m = man(2, 2, True)
        elif t < 2.6: m = man(0, 0, True)
        else: m = man()
        im.alpha_composite(m, (EYE[0] - 47, FY - 88))
        # her
        if kind == "hit":
            x = px(61.55) + 140 * (t + .2) - 30
            if hit is None and t > -.75:
                if t > 0 and x + 9 >= flight(0, t)[0]:
                    hit = (T, x)
                else:
                    p, at = her("run", int((t + .2) / .07), x, False); im.alpha_composite(p, (at, FY - 83))
            if hit:
                u = T - hit[0]; i = int(u / .11)
                p, at = her("slipfall", i, hit[1] - min(u, .4) * 40, False, True) if i < 4 else her("dazed-sit-plain", 1 + int(u / .17) % 5, hit[1] - 16, False, True)
                im.alpha_composite(p, (at, FY - 83 + (2 if i >= 2 else 0)))
        else:
            # (she comes in behind him, stops at his "Ah...", and goes on once the slices are down)
            x0, stop = px(65.62) + 14, px(65.15); run1 = min(1, max(0, (T - .5) * 140 / (x0 - stop))); go = max(0, t - 1.15)
            x = x0 + (stop - x0) * run1 - 140 * go
            if T > .5 and x > 150:
                p, at = her("run", int((T if not go else go) / .07), x, True) if run1 < 1 or go else her("stand", 0, x, True)
                if at + 84 > 480:
                    p = p.crop((0, 0, 480 - at, 84))
                im.alpha_composite(p, (at, FY - 83))
        # the slices
        for k in (0, 1):
            if t >= 0 and not (hit and k == 0):
                x, y, down = flight(k, t)
                if t < 3.4:
                    s = slice_(int(t / .09) if not down else 1); im.alpha_composite(s, (round(x) - 3, FY - round(y) - (3 if not down else 5)))
        for a, z, n in ((-1.1, -.6, "ah1"), (-.6, 0, "ah2"), (0, .8, "achoo")):
            if a <= t < z:
                q = Image.open(HERE / f"pops/{n}.png").convert("RGBA"); im.alpha_composite(q, (EYE[0] + 4 - q.width // 2, FY - 76 - q.height))
        out.append((T, im.convert("RGB"))); T += DT
    return out


if __name__ == "__main__":
    f = ImageFont.truetype("arialbd.ttf", 20)
    room_ = room(); room_.alpha_composite(man(), (EYE[0] - 47, FY - 88)); p, at = her("stand", 0, px(61.15), False); room_.alpha_composite(p, (at, FY - 83))
    room_.convert("RGB").resize((960, 540), 0).save(P.OUT / "sz-salon5.png")
    cells = []
    for kind, n in (("miss", 1), ("hit", 2)):
        fr = film(kind); big = [i.crop((200, 70, 480, 200)).resize((1120, 520), 0) for _, i in fr]
        big[0].save(P.OUT / f"sz-mirror-{n}-{"in" if n == 1 else "hit"}.gif", save_all=True, append_images=big[1:], duration=60, loop=0)
        for at in ((0.5, 1.8, 2.16, 2.4, 2.64, 4.0) if n == 1 else (1.8, 2.16, 2.34, 2.52, 2.82, 4.2)):
            t, i = min(fr, key=lambda q: abs(q[0] - at)); c = i.crop((240, 70, 480, 200)).resize((720, 390), 0); d = ImageDraw.Draw(c)
            d.text((8, 6), f"{'coming in' if n == 1 else 'hit'}  {t - SNEEZE:+.1f} s", font=f, fill="#8a1f1f"); cells.append(c)
    o = Image.new("RGB", (720 * 2 + 4, 394 * 6)); [o.paste(c, ((k // 6) * 724, k % 6 * 394)) for k, c in enumerate(cells)]; o.save(P.OUT / "sz-mirror.png")
