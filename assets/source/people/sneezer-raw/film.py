"""The sneeze with his own clips over the salon (12%, mirrored, a stripe forward), on the clock the game is to run: sz-film-1-in.gif, sz-film-2-hit.gif, sz-film.png."""
import mirror_film as M
import frames as FR
from PIL import Image, ImageDraw, ImageFont
S, P, K, FY = M.S, M.P, M.K, M.FY
F, FURN = FR.frames(), Image.open(FR.HERE / "still/furniture.png").convert("RGBA")
LEFT = M.EYE[0] - 47                                    # (the turned canvas's left edge in the view)
FACE, UP = LEFT + 95 - 67, 51                           # (his eye as his head is flung forward: the slices' start)
V, G, SNEEZE, DT = ((129, 70), (87, 95)), 300, 2.6, .05
# her eye in each frame of the fall and the sit, as the slice's middle
HER = {("slipfall", 0): (41, 37), ("slipfall", 1): (35, 43), ("slipfall", 2): (33, 48), ("slipfall", 3): (39, 55), **{("dazed-sit-plain", i): (40, 54) for i in range(1, 6)}}


def him(t):
    """His frame `t` s from the sneeze."""
    if t < -1.1: return F["calm"][int((t + 60) / .16) % 16]
    if t < -.6: return F["sneeze"][min(4, 1 + int((t + 1.1) / .08))]
    if t < -.06: return F["sneeze"][(5, 6, 7, 8, 9, 10, 11, 12, 13, 14)[min(9, int((t + .6) / .06))]]
    if t < 0: return F["sneeze"][16]
    for end, i in ((.06, 17), (.2, 18), (.42, 19), (.52, 20), (.62, 21), (.74, 22), (.86, 23)):
        if t < end: return F["sneeze"][i]
    if t < 2.4: return F["bare"][int((t - .86) / .16) % 16]
    if t < 4.8: return F["fresh"][min(24, int((t - 2.4) / .1))]
    return F["calm"][int((t - 4.8) / .16) % 16]


def flight(k, t):
    vx, vy = V[k]; y = UP + vy * t - G * t * t / 2
    if y <= 2:
        t = (vy + (vy * vy + 2 * G * (UP - 2)) ** .5) / G; return FACE - vx * t, 0, True
    return FACE - vx * t, y, False


def her(clip, i, x, west, on=False):
    im, at = M.her(clip, i, x, False)
    if on:
        e = HER[(clip, i)]; FR.lay(im, "full", e)
    return (im.transpose(Image.FLIP_LEFT_RIGHT) if west else im), at


def put(im, p, at, y):
    if at + p.width > 480:
        p = p.crop((0, 0, 480 - at, p.height))
    if at < 480:
        im.alpha_composite(p, (max(at, 0), y))


def film(kind, T1):
    base, out, hit, T = M.room(), [], None, 0
    px = M.px
    while T < T1:
        im, t = base.copy(), T - SNEEZE
        for p in (FURN, him(t)):
            im.alpha_composite(S.wash(p, K).transpose(Image.FLIP_LEFT_RIGHT), (LEFT, FY - 88))
        if kind == "hit":
            x = px(61.1) - 46 + 140 * (t + .5)
            if hit is None and t > -.6:
                if t > 0 and x + 8 >= flight(0, t)[0] - 3: hit = (T, x)
                else: put(im, her("run", int((t + .6) / .07), x, False)[0], round(x) - 42, FY - 83)
            if hit:
                u = T - hit[0]; i = int(u / .1); clip, n = ("slipfall", i) if i < 4 else ("dazed-sit-plain", 1 + int(u / .17) % 5)
                p, at = her(clip, n, hit[1] - min(u, .4) * 40, False, True); put(im, p, at, FY - 83 + (2 if i >= 2 else 0))
        else:
            x0, stop = px(65.62) + 16, px(64.95); run1 = min(1, max(0, (T - .6) * 140 / (x0 - stop))); go = max(0, t - 1.2); x = x0 + (stop - x0) * run1 - 140 * go
            if T > .6 and x > 60:
                p, at = her("run", int((T if not go else go) / .07), x, True) if run1 < 1 or go else her("stand", 0, x, True); put(im, p, at, FY - 83)
        for k in (0, 1):
            if t >= 0 and not (hit and k == 0):
                x, y, down = flight(k, t); a = max(0, min(1, (3.2 - t) / .4))
                if a > 0:
                    s = FR.art("half" if down else ("full", "half", "edge", "half")[int(t / .08) % 4])
                    if a < 1: s.putalpha(s.getchannel("A").point(lambda v: round(v * a)))
                    im.alpha_composite(s, (round(x) - 3, FY - round(y) - s.height // 2 - (1 if down else 0)))
        for a, z, n in ((-1.1, -.6, "ah1"), (-.6, 0, "ah2"), (0, .8, "achoo")):
            if a <= t < z:
                q = Image.open(FR.HERE / f"pops/{n}.png").convert("RGBA"); im.alpha_composite(q, (LEFT + 46 - q.width // 2, FY - 76 - q.height))
        out.append((T, im.convert("RGB"))); T += DT
    return out


if __name__ == "__main__":
    f, cells = ImageFont.truetype("arialbd.ttf", 20), []
    for n, kind, T1, at in ((1, "in", 8.2, (.5, 1.75, 2.5, 2.6, 2.75, 3.0, 4.2, 6.2)), (2, "hit", 6.2, (2.3, 2.6, 2.8, 2.95, 3.05, 3.2, 3.5, 4.6))):
        fr = film(kind, T1); big = [i.crop((170, 70, 480, 200)).resize((1240, 520), 0) for _, i in fr]
        big[0].save(P.OUT / f"sz-film-{n}-{kind}.gif", save_all=True, append_images=big[1:], duration=50, loop=0)
        for a in at:
            t, i = min(fr, key=lambda q: abs(q[0] - a)); c = i.crop((225, 70, 480, 200)).resize((765, 390), 0)
            ImageDraw.Draw(c).text((8, 6), f"{'coming in' if n == 1 else 'hit'}  {t - SNEEZE:+.2f} s", font=f, fill="#8a1f1f"); cells.append(c)
    o = Image.new("RGB", (765 * 2 + 4, 394 * 8)); [o.paste(c, (k // 8 * 769, k % 8 * 394)) for k, c in enumerate(cells)]; o.save(P.OUT / "sz-film.png")
