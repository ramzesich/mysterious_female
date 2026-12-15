"""The wrong colour on one clock, from the cut clips (the user, 2026-12-15: idea 1, mirrored, 11DR, her phone). steps(): [(the lady's picture, his, hair, bottle, ms)];
compose(step, thumb): the two on 128 x 96, the floor under row 87, in their own colours. Her thumb runs on a clock of its own (THUMB) but as she looks up."""
import colorsys
from collections import deque
from functools import lru_cache
from pathlib import Path
from PIL import Image
HERE = Path(__file__).resolve().parent
W, H = 128, 96
# what the hair's browns and the bottle's blues become: hue, saturation, value (times)
HAIR = {"red": None, "green": (112, .78, 1.14), "blue": (208, .74, 1.18), "pink": (322, .55, 1.5)}
DYE = {"green": (84, 190, 70), "blue": (52, 140, 226), "pink": (240, 120, 196), "red": (206, 74, 26)}
# Her finger and what it scrolls (the user: "the woman's thumb and the pictures on her phone go in the opposite directions": the clip's finger drew down the glass
# while its pictures went up): the clip backwards, so that the finger flicks up and lifts off, the pictures drawn by rule, up with it and on a little after it,
# a round of ten rows. (the clip's frame, how many rows up from the step before)
FLICKS = ((12, 0), (11, 1), (10, 1), (9, 1), (8, 1), (7, 1), (6, 0), (5, 0), (4, 1), (3, 1), (2, 1), (1, 1), (16, 1), (15, 0), (14, 0), (13, 0))
THUMB_MS = 90
O, P, W0, T, K = (222, 110, 40), (214, 240, 246), (244, 248, 248), (64, 160, 172), (236, 112, 150)
FEED = (O, O, W0, P, K, K, W0, P, T, T)                   # (the posts going by: a picture, its words, a gap)


@lru_cache(None)
def raw(clip, i):
    """A frame off the green, its loose specks out."""
    im = Image.open(HERE / f"gen/{clip}/{i:02d}.png").convert("RGBA"); px = im.load(); w, h = im.size
    keep = {(x, y) for x in range(w) for y in range(h) if not (px[x, y][1] - px[x, y][0] > 45 and px[x, y][1] - px[x, y][2] > 40 and px[x, y][1] > 90)}
    out, left = Image.new("RGBA", im.size), set(keep)
    while left:
        q = deque([left.pop()]); s = set(q)
        while q:
            x, y = q.popleft()
            for n in ((x + a, y + b) for a in (-1, 0, 1) for b in (-1, 0, 1)):
                if n in left:
                    left.remove(n); s.add(n); q.append(n)
        if len(s) >= 14:
            for p in s:
                c = px[p]; out.putpixel(p, ((46, 34, 47) if sum(c[:3]) < 127 and max(c[:3]) < 58 else c[:3]) + (255,))
    return out


def at128(clip, i):
    """(`no-1` is the lady alone on 72 x 72.)"""
    im = raw(clip, i)
    if im.width == 72:
        o = Image.new("RGBA", (W, H)); o.paste(im, (12, 20)); return o
    return im


@lru_cache(None)
def glass():
    """The screen's pixels, as the clip has them with the finger off it."""
    im = raw("scroll-1", 1)
    return tuple((x, y) for x in range(40, 46) for y in range(48, 55) if im.getpixel((x, y))[3] and min(im.getpixel((x, y))[:3]) > 180)


def screen(im, step):
    """The feed at this step of her scrolling on the screen of `im`, her finger left as it is there."""
    im = im.copy(); up = sum(r for _, r in FLICKS[:step + 1]); top = min(y for _, y in glass())
    for x, y in glass():
        r, g, b, a = im.getpixel((x, y)); lo, hi = min(r, g, b), max(r, g, b)
        if a and r > b + 35 and lo > .28 * hi and not (r > 225 and g < 120):          # (her finger: the clip's own pictures are all far stronger colours)
            continue
        im.putpixel((x, y), FEED[(y - top + up) % len(FEED)] + (255,))
    for x in range(40, 46):                                   # (what the clip's own pictures left on the phone's edge)
        for y in range(47, 56):
            c = im.getpixel((x, y))
            if (x, y) not in glass() and c[3] and max(c[:3]) > 95 and min(c[:3]) < .28 * max(c[:3]):
                im.putpixel((x, y), (46, 34, 47, 255))
    return im


PHONE = lambda x, y: x <= 50 and y >= 46 or y >= 61 and x <= 69      # (her phone, her arms, her lap and the chair: always her own clip's)


def dyed(c, hair):
    t = HAIR[hair]
    if not t:
        return c
    h, s, v = colorsys.rgb_to_hsv(*(k / 255 for k in c[:3]))
    if not (4 < h * 360 < 30 and s > .78 and v < .8):
        return c
    return tuple(round(255 * k) for k in colorsys.hsv_to_rgb(t[0] / 360, s * t[1], min(1, v * t[2]))) + (255,)


def bottled(c, col):
    r, g, b = c[:3]
    if not (b > r + 45 and b > 90 and b >= g):
        return c
    k = DYE[col]; lum = (r * .3 + g * .59 + b * .11) / 138
    return tuple(min(255, round(v * lum if lum <= 1 else v + (255 - v) * min(1, (lum - 1) * 1.3))) for v in k) + (255,)


def compose(step, thumb=None, only=None):
    """`only`: "pair", all but her phone's part (PHONE); "phone", that alone."""
    (lc, li), (mc, mi), hair, col, foam = step
    if lc == mc and (mc.startswith("gape") and mi >= 11 or mc.startswith("proud") and mi >= 8):
        lc, li = "scroll-1", 1                            # (the towel off and her hair at rest: she is her own clip's, one shade throughout)
    out = Image.new("RGBA", (W, H)); lady, man = at128(lc, li), at128(mc, mi); own = screen(at128("scroll-1", FLICKS[thumb or 0][0]), thumb or 0)
    joint = lc == mc
    # (where her hair can be: under the towel only its ends down her back; flying free a moment; else behind her. His fingers' and sleeves' browns are his.)
    under = joint and (mc.startswith("pour") and mi >= 20 or mi <= (5 if mc.startswith("gape") else 2) and not mc.startswith("pour"))
    free = joint and not mc.startswith("pour") and not under
    HAIRY = lambda x, y: (60 <= x < 70 and y >= 45) if under else x < (80 if free else 70)
    for x in range(W):
        for y in range(H):
            if only and PHONE(x, y) != (only == "phone"):
                continue
            if PHONE(x, y):
                c = own.getpixel((x, y))
            elif joint or x >= 70:
                c = man.getpixel((x, y))
            else:
                c = lady.getpixel((x, y))
            if not c[3]:
                continue
            b0 = bottled(c, col) if x > 50 else c
            if b0 != c:                                       # (the bottle first: her blue hair is not his blue bottle)
                c = b0
            elif HAIRY(x, y) and y < 62 and not PHONE(x, y):
                if foam and x < 63 and y < 46 and min(c[:3]) > 170 and max(c[:3]) - min(c[:3]) < 40:
                    k = .42 if min(c[:3]) > 225 else .25
                    c = tuple(round(250 * k + v * (1 - k)) for v in DYE[foam]) + (255,)
                else:
                    c = dyed(c, hair)
            out.putpixel((x, y), c)
    return out


def steps():
    S = []
    def j(clip, frames, ms, hair, col, foam=None):
        S.extend([(((clip, i), (clip, i), hair, col, foam), ms) for i in frames])
    prev = "red"
    for n, (c, rubs, gape, look) in enumerate((("green", 20, 10, 10), ("blue", 14, 8, 7), ("pink", 10, 6, 5), ("red", 14, 0, 0))):
        j("pour-3", (1, 2, 3), 80, prev, c); j("pour-3", (4, 5, 6, 7, 8), 120, prev, c, c); j("pour-3", range(9, 17), 80, prev, c, c); j("pour-3", (18, 19, 20), 80, prev, c)
        rub = (21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32); j("pour-3", [rub[k % 12] for k in range(rubs)], 70, prev, c)
        if c != "red":
            nxt = ("green", "blue", "pink", "red")[n + 1]
            j("gape-2", (4, 5), 60, prev, c); j("gape-2", (6, 7, 8, 9, 10), 70, c, c); j("gape-2", [11 + k % 7 for k in range(gape)], 100, c, c)
            j("gape-2", range(18, 28), 80, c, nxt); j("gape-2", [28 + k % 4 for k in range(look)], 100, c, nxt)
        else:
            j("proud-2", (1, 2), 60, prev, c); j("proud-2", (3, 4, 5, 6, 7), 70, c, c); j("proud-2", (8, 9, 10, 11, 12, 13, 12, 11, 12, 13), 100, c, c); j("proud-2", (14, 15, 16, 17, 18), 90, c, c)
            # she looks up and says no; he sees it
            no = [(1, 90), (2, 90)] + [(i, 130) for i in (3, 4, 5, 6, 7, 8)] + [(i, m) for _ in range(2) for i, m in ((9, 70), (12, 80), (13, 190), (12, 80), (9, 70), (8, 130))] + [(23, 120)]
            his = [18 + k % 8 for k in range(12)] + [26, 27] + [28 + k % 8 for k in range(40)]
            for (i, ms), m in zip(no, his):
                S.append(((("no-1", i), ("proud-2", m), "red", "green", None), ms))
            j("proud-2", [28 + k % 8 for k in range(8)], 110, "red", "green"); j("proud-2", (36, 37, 38, 39), 100, "red", "green"); j("gape-2", (28, 29, 30), 100, "red", "green")
        prev = c
    return S


def scrolled():
    """Which step of her scrolling each step of the round shows, [index, ...]: as she looks up the flick runs out and her finger rests (its last steps) till she looks down."""
    out, t = [], 0
    for step, ms in steps():
        i = int(t // THUMB_MS) % len(FLICKS)
        out.append(i)
        if step[0][0] != "no-1" or i < 13:
            t += ms
    return out
