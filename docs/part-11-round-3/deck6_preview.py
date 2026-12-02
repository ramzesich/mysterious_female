"""Deck 6's walk, the art previewed (step 5; docs/fill-method.md part 5): every new thing and person laid on the deck's
own picture at the game's pixels, and each clip moving in its place as a GIF, before anything is built. Offline, at the
game's offsets (feet on the floor row of the raw strips; walkers 1 px lower, as `docs/people-rules.md` has it); the
layering is the strip's (what the game draws over them, a railing, is not redrawn: the build is checked in the game).

Needs the raw strips (walk/deck6-inside-strip.png from 117 m, walk/prom6-strip.png from 98 m; see deck6_roughs.py) and
the tries in assets/source/people/tries-deck6/ and assets/source/things/tries/deck6/.
Run from the repo's root:   python docs/part-11-round-3/deck6_preview.py
Into docs/part-11-round-3/deck6/: art.png (each piece beside her), preview-inside.png, preview-promenade.png and a GIF per
clip in its place (p-*.gif).
"""
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image, ImageDraw  # noqa: E402

import walk  # noqa: E402

OUT = Path(__file__).resolve().parent / "deck6"
PEOPLE = ROOT / "assets/source/people"
TRIES = PEOPLE / "tries-deck6"
CLIPS = TRIES / "clips-clean"
THINGS = ROOT / "assets/source/things/tries/deck6"
FLOOR = walk.TOP          # the floor row in a raw strip


def load(p):
    return Image.open(p).convert("RGBA")


def trim(im):
    return im.crop(im.getbbox())


def clip(name, keep_end=False):
    fr = sorted((CLIPS / name).glob("*.png"), key=lambda p: int(p.stem))
    fr = [load(p) for p in fr]
    return fr if keep_end else fr[:-1]          # (the last is the pinned end, the first again)


def walk_frames(who):
    return [load(p) for p in sorted((PEOPLE / who / "walk").glob("*.png"), key=lambda p: int(p.stem))]


HER = load(ROOT / "assets/sprites/her.png")
META = json.load(open(ROOT / "assets/sprites/her.json"))


def her(name, i):
    c, cols = META["cell"], META["cols"]
    n = META["anims"][name][i % len(META["anims"][name])]
    return HER.crop(((n % cols) * c, (n // cols) * c, (n % cols) * c + c, (n // cols) * c + c))


def put(base, im, x, flip=False, low=0, dy=0):
    """`im` stood with its lowest drawn row on the floor (+`low` px lower), its middle at x (strip px)."""
    if flip:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    bb = im.getbbox()
    if not bb:
        return
    # (By the canvas's middle, as the game places a frame: by the drawn outline's middle a figure slid back and forth as
    # its arms reached out, the user, 2026-12-02: "She moves left to right with the whole body". A trimmed picture's
    # canvas is its outline.)
    cx = im.width / 2
    base.alpha_composite(im, (int(round(x - cx)), FLOOR - bb[3] + low - dy))


def strip(raw):
    return load(walk.OUT / raw)


def px(m, m0):
    return (m - m0) * 48


# --- The things, as generated (cut to their drawn part) ----------------------------------------------------------
BASKET, STOOL, BOOKS = trim(load(THINGS / "basket2.png")), trim(load(THINGS / "stool2.png")), trim(load(THINGS / "books.png"))
CYMBAL, CASE, BINOC = trim(load(THINGS / "cymbal.png")), trim(load(THINGS / "case.png")), trim(load(THINGS / "binoculars.png"))
# (11, the user, 2026-12-02: "Keep the cymbal for some other location. Roll a Coke cup with a straw in it (a look from the top of
# the cup, it rolls on its side) here. Make it the tripping gag": try 2 of two, the lid end-on, 16 px; 14: the deckhand's
# hose "mounted to some water outlet": the brass tap, try 1 of two.)
CUP, TAP = trim(load(THINGS / "cup2.png")), trim(load(THINGS / "tap1.png"))
# (11, rolling: the round lid generated at its size, the straw's end drawn by rule as it turns: `cup_at`.)
# (11, again: "The previous idea looked better, it just had two issues": the chosen cup made even, its straw taken out,
# `cup_base.py`; the straw drawn back by rule, its own reds, from the lid's middle hole toward the rim, at each angle.)
LID = load(THINGS / "cup-base.png")
LID_MID = (7.5, 8.0)          # (the hole, in the base's px)
# (The straw, as the user circled it, whole (2026-12-02: "Just take that white strip, add dotting, and rotate it in its
# entirety"): the chosen cup's 2 px strip from its outlined tip over the rim (row 0) through its white length (rows 1 to 6,
# dotted red, one each step, left and right in turn) to its red end in the hole (rows 7, 8); turned whole round the hole.)
STRAW_RED, STRAW_WHITE, STRAW_TIP, STRAW_END = (198, 39, 30, 255), (250, 248, 244, 255), (65, 48, 35, 255), (167, 36, 26, 255)
PAD = 2                        # (room round the lid for the tip at any angle)


def straw_px(row, side):
    if row == 0:
        return STRAW_TIP
    if row >= 7:
        return STRAW_END
    return STRAW_RED if row % 2 == side else STRAW_WHITE


def _straw_up():
    """The cup at rest, its whole straw pointing up (the user's chosen picture's straw, dotted), on the padded canvas."""
    im = Image.new("RGBA", (LID.width + 2 * PAD, LID.height + 2 * PAD))
    im.alpha_composite(LID, (PAD, PAD))
    cx = LID_MID[0] + PAD
    for row in range(0, 9):
        for side, x in ((0, int(cx - 0.5)), (1, int(cx + 0.5))):
            im.putpixel((x, row + PAD), straw_px(row, side))
    return im


def _keep(c):
    """What stays when the lid turns: the cup's red side and the dark outline."""
    return c[3] and ((c[0] > 120 and c[1] < 110) or max(c[:3]) < 90)


LID_R = 6.6                    # (the lid's disc inside the outline, px from the hole)
_REST = _straw_up()
_BASE = Image.new("RGBA", _REST.size)
_BASE.alpha_composite(LID, (PAD, PAD))      # (what stays is read from the lid without its straw: the straw's red end turns)


def cup_at(ang):
    """The cup with its lid (and the straw on it) turned by `ang` (radians, clockwise) round the hole, as one picture: each
    px's middle turned back round the hole's middle (a px corner) to where it was at rest; from the lid without its straw,
    so nothing of the straw at rest is left behind."""
    src, im = _REST, _BASE.copy()
    C = (LID_MID[0] + 0.5 + PAD, LID_MID[1] + PAD)            # (the hole's middle, a px corner)
    ca, sa = math.cos(-ang), math.sin(-ang)
    tip_cols = (int(LID_MID[0] - 0.5) + PAD, int(LID_MID[0] + 0.5) + PAD)
    for y in range(im.height):
        for x in range(im.width):
            dx, dy = x + 0.5 - C[0], y + 0.5 - C[1]
            sx, sy = math.floor(C[0] + dx * ca - dy * sa), math.floor(C[1] + dx * sa + dy * ca)
            if not (0 <= sx < src.width and 0 <= sy < src.height):
                continue
            inside = dx * dx + dy * dy <= LID_R ** 2 and not _keep(_BASE.getpixel((x, y)))
            sdx, sdy = sx + 0.5 - C[0], sy + 0.5 - C[1]
            from_lid = sdx * sdx + sdy * sdy <= LID_R ** 2 and not _keep(_BASE.getpixel((sx, sy)))
            tip = sx in tip_cols and sy - PAD <= 1
            if (inside and from_lid) or (tip and not inside):
                im.putpixel((x, y), src.getpixel((sx, sy)))
    return im
# (1 and 3: the basket between the dress stand and the counter, the pile between the moved armchairs and the bookcases, even gaps.)
BASKET_AT, BOOKS_AT = 128.30, 175.64
# (13: "Place the binoculars on the windowsill at roughly 101m": the sill of the enclosed end's first window bay, 30 px up.)
BINOC_AT, BINOC_UP = 101.2, 29        # (the user, 2026-12-02: "Shift the binoculars 1 px down")
# (2: the stool rolls as the suitcases do, `Roller`: x = middle - half cos(phase), 1.85 m/s at its fastest, tilted up to 4 degrees;
# its stretch 169.95 to 172.05 m, 1.5 m from the moved armchairs. 11: the cup the same, over the cymbal's stretch.)
ROLL_V = 1.85
STOOL_AB, CUP_AB = (169.95, 172.05), (221.0, 224.5)
CHAIR = trim(load(THINGS / "deckchair.png"))
READER, GUEST = load(TRIES / "reader.png"), load(TRIES / "wjguest.png")
# 76 as one picture of him reclining in the deck chair (an upright sitter beside a reclined chair sat on nothing)
# (15: his whole canvas, as his gust clip is placed: trimmed, his chair jumped 1 px as the clip began.)
READER_IN_CHAIR = load(TRIES / "reader-chair.png")
READER_AT = 170.8
# The Windjammer's guitarist (the user, 2026-12-01: "In the Windjammer bar, let's add a guitar player"): on his own stool
# between the bar's last stool (144.2 m) and the sofa (146 m), out of her way; his strumming clip if it is made.
GUITAR_AT = 145.15
GUITAR = [load(p) for p in sorted((TRIES / "clips-clean/guitar-play").glob("*.png"), key=lambda p: int(p.stem))][:-1] \
    if (TRIES / "clips-clean/guitar-play").exists() else ([load(TRIES / "guitarist.png")] if (TRIES / "guitarist.png").exists() else [])


def statics_inside(img, m0=117):
    put(img, BASKET, px(BASKET_AT, m0))
    put(img, STOOL, px(sum(STOOL_AB) / 2, m0))
    put(img, BOOKS, px(BOOKS_AT, m0))
    put(img, cup_at(0), px(222.6, m0))
    # (12, the flight case: "Maybe replace with the spilling popcorn. Keep it for some other location": not shown.)
    # (The Windjammer, its guest, the guitarist and his audience are built and approved, 2026-12-01: in the strip itself.)


def statics_prom(img, m0=98):
    putw(img, READER_IN_CHAIR, px(READER_AT, m0), 20)
    put(img, BINOC, px(BINOC_AT, m0), dy=BINOC_UP)


def sheet_art():
    """Each new piece beside her standing frame, at the game's size, enlarged three times."""
    me = trim(her("stand", 0))
    items = [me, BASKET, STOOL, BOOKS, cup_at(0), TAP, BINOC, CHAIR,
             trim(load(TRIES / "chars/cleaner/Idle/rotations/east.png")) if (TRIES / "chars/cleaner/Idle/rotations/east.png").exists() else me,
             trim(load(TRIES / "chars/assistant/Idle/rotations/east.png")),
             trim(load(TRIES / "chars/deckhand/Idle/rotations/east.png")),
             trim(load(TRIES / "chars/usher/Idle/rotations/east.png")),
             trim(load(TRIES / "chars/walkher/Idle/rotations/east.png")),
             trim(load(TRIES / "chars/walkhim/Idle/rotations/east.png")),
             trim(READER_IN_CHAIR)]
    names = ["her", "28", "22", "29", "cup", "tap", "binoc.", "76 chair", "60", "59", "75", "N3", "77", "77", "76"]
    W = sum(i.width for i in items) + 6 * len(items) + 6
    out = Image.new("RGBA", (W, 84), (64, 68, 84, 255))
    d = ImageDraw.Draw(out)
    x = 6
    for im, n in zip(items, names):
        out.alpha_composite(im, (x, 72 - im.height))
        d.line((x - 3, 72, x + im.width + 2, 72), fill=(120, 120, 140))
        d.text((x, 73), n, fill=(255, 255, 0))
        x += im.width + 6
    out.resize((out.width * 3, out.height * 3), Image.NEAREST).save(OUT / "art.png")
    print(OUT / "art.png")


def rows_sheet(img, m0, crop, name, label):
    a, b = [int(px(v, m0)) for v in crop]
    rows = walk.rows_of(img.convert("RGB").crop((a, 0, b, img.height)), crop[0], label=label)
    rows.resize((rows.width * 2, rows.height * 2), Image.NEAREST).save(OUT / name)
    print(OUT / name)


# --- The clips in place ---------------------------------------------------------------------------------------
def gif(name, base, m0, centre, n, draw, ms=100):
    a = int(px(centre, m0)) - 240
    frames = []
    for i in range(n):
        f = base.copy()
        draw(f, i * ms / 1000, lambda m: px(m, m0))
        f = f.crop((a, 0, a + 480, f.height)).convert("RGB")
        frames.append(f.resize((960, f.height * 2), Image.NEAREST))
    frames[0].save(OUT / f"p-{name}.gif", save_all=True, append_images=frames[1:], duration=ms, loop=0)
    print(OUT / f"p-{name}.gif")


def leg(t, a, b, v, hold):
    """To and fro between a and b (m) at v m/s, `hold` s at each end: (m, held, facing +1 aft / -1 forward)."""
    L = abs(b - a) / v
    q = t % (2 * (L + hold))
    if q < hold:
        return a, True, 1
    if q < hold + L:
        return a + (q - hold) * v, False, 1
    if q < 2 * hold + L:
        return b, True, -1
    return b - (q - 2 * hold - L) * v, False, -1


def wall_colour(base, x):
    """The wall's commonest colour round x (strip px), above the furniture."""
    from collections import Counter
    c = Counter(base.getpixel((int(min(base.width - 1, max(0, x + dx))), y))[:3]
                for dx in range(-40, 41, 4) for y in range(FLOOR - 110, FLOOR - 70, 4))
    return c.most_common(1)[0][0]


def washed(im, col, lv):
    """The game's wash: a copy of the picture filled with the wall's colour over it, at lv %."""
    if not lv:
        return im
    fill = Image.new("RGBA", im.size, col + (0,))
    fill.putalpha(im.split()[3].point(lambda v: int(v * lv / 100)))
    out = im.copy()
    out.alpha_composite(fill)
    return out


def putw(base, im, x, lv, **k):
    put(base, washed(im, wall_colour(base, x), lv), x, **k)


def rail_front():
    """What the game draws in front of her on the promenade (its rail, the rings on it): the marker strip's pixels that are
    not the magenta box at her depth (deck6_prom_marker.py; the user, 2026-12-02: "all of those have to be behind the rails")."""
    mk = strip("prom6-marker-strip.png").convert("RGB")
    m = Image.new("L", mk.size, 0)
    mp, a = m.load(), mk.load()
    for y in range(FLOOR - 80, FLOOR + 1):
        for x in range(mk.width):
            r, g, b = a[x, y]
            if not (r > 240 and g < 20 and b > 240):
                mp[x, y] = 255
    return m


def front(f, bare, mask):
    f.paste(bare, (0, 0), mask)


def deck_row(f, bare):
    """On the promenade a figure is drawn as she is (16, the user, 2026-12-02: "the bottom line of their feet should be
    obscured, look at the jogger and at Bumbusik"): lowered by her 1 px sink, its lowest row left off (the floor's row put
    back)."""
    f.paste(bare.crop((0, FLOOR, bare.width, FLOOR + 1)), (0, FLOOR))


EATING = 0.6       # src/highlight.js EATING_WASH: an eater and the fruit at 0.6 of the place's wash
USHER_PACE = 0.5


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    sheet_art()
    inside, prom = strip("deck6-inside-strip.png"), strip("prom6-strip.png")
    prom_bare, rail = prom.copy(), rail_front()
    statics_inside(inside)
    statics_prom(prom)
    front(prom, prom_bare, rail)
    rows_sheet(inside, 117, (118, 237), "preview-inside.png",
               "deck 6 inside: the new things at the game's px (28, 22, 29, 61, 30); the Windjammer as built")
    rows_sheet(prom, 98, (98, 215), "preview-promenade.png",
               "deck 6's promenade: the binoculars on the first window bay's sill (101.2 m), 76's reader washed 20%, behind the rail")

    # (N2, the barmaid's round, dropped: the user, 2026-12-01, "Drop her round".)

    gw = {k: walk_frames(k) for k in ("gallery_a", "gallery_b", "gallery_e")}
    gb = {k: trim(load(TRIES / f"back-{k}.png")) for k in gw}

    def g33(f, t, P):                   # 0.3 m/s at 7 a second, as built; each stops at the photos (151.3 to 158.7 m)
        for k, (a, b, ph) in zip(gw, ((151.3, 152.6, 0.0), (154.0, 156.0, 2.3), (157.4, 158.7, 4.1))):
            m, held, way = leg(t + ph, a, b, 0.3, 3.0)
            if held:
                putw(f, gb[k], P(m), 20, low=2)              # (6: 1 px lower, every state)
            else:
                put(f, gw[k][int(t * 7) % len(gw[k])], P(m), flip=way < 0, low=2)
    gif("33-gallery", strip("deck6-noeaters-strip.png"), 117, 154.9, 160, g33)    # (6: "I see duplicates": the built three hidden)

    dust, shake = clip("cleaner-dust"), clip("cleaner-shake")
    run, sneeze, sit = [her("run", i) for i in range(8)], clip("sneeze", True), clip("sneeze-sit", True)

    def c60(f, t, P):                   # she is never in her way: washed 12% as the Library's props
        x = P(164.2)
        q = t % 6.0
        if q < 3.6:
            putw(f, dust[int(q * 8) % len(dust)], x, 12)
        else:
            putw(f, shake[min(len(shake) - 1, int((q - 3.6) * 6))], x, 12)
        if q >= 4.4 or t >= 6 and q < 1.4:
            k = ((q - 4.4) if q >= 4.4 else q + 1.6) / 3.0
            d = ImageDraw.Draw(f, "RGBA")
            for i in range(9):
                cx = x - 14 - k * 70 + (i % 5) * 9
                cy = FLOOR - 50 + (i // 5) * 10 + int(4 * math.sin(i + t * 3))
                r = 6 + (i % 3)
                d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(226, 214, 190, int(150 * (1 - k * 0.6))))
        # (She runs into the cloud and starts sneezing where she meets it, the user, 2026-12-02: "why is she coughing when the
        # dust is not there anymore?": she came after it was gone. Standing, her 1 px sink; sat (the sit's last two frames),
        # her seat row (the lowest row 10 px wide, 2 px above her feet) on the floor's row, as her built sit: "the sitting
        # ground level is not met".)
        # (She comes from forward, head-on into the cloud drifting toward her: it passes over her as she sneezes.)
        T0, V = 10.08, 2.4 * 48

        def hx_at(u):
            return P(160.2) + (u - T0) * V

        def cloud_edge(u):              # the cloud's forward edge, px, while it is drifting (its second round, 10.4 to 13.4 s)
            if not 10.4 <= u < 13.4:
                return None
            return x - 22 - (u - 10.4) / 3.0 * 70

        if t < T0:
            return
        tc = T0
        while tc < 15 and not (cloud_edge(tc) is not None and hx_at(tc) + 8 >= cloud_edge(tc)):
            tc += 0.01
        if t < tc:
            put(f, run[int(t * 12) % 8], hx_at(t), low=1)
        else:
            # (The user, 2026-12-02: "Maybe she shouldn't sit after coughing. More sense would make her just violently
            # coughing and then respawning": her clip's standing fits only, then she is gone to her checkpoint.)
            seq = sneeze[:14]
            u = (t - tc) * 9
            if u < len(seq):
                put(f, seq[int(u)], hx_at(tc), low=1)                 # (her clip faces aft, the way she ran)
            elif u < len(seq) + 4:
                im = seq[-1].copy()
                im.putalpha(im.split()[3].point(lambda a, k=1 - (u - len(seq)) / 4: int(a * k)))
                put(f, im, hx_at(tc), low=1)
    gif("60-dust-sneeze", inside, 117, 164.0, 150, c60)

    aw, shelve = clip("walk-assistant"), clip("assistant-shelve")

    def a59(f, t, P):                   # 0.5 m/s at 8 a second (3.0 px a frame); at the shelf washed 12%
        m, held, way = leg(t, 176.95, 178.8, 0.5, 2.4)     # (4: "start and end at a bookshelf": the two halves of the bookcase)
        if held:
            putw(f, shelve[int(((t % 2.4) / 2.4) * len(shelve)) % len(shelve)], P(m), 12)
        else:
            put(f, aw[int(t * 8) % len(aw)], P(m), flip=way < 0, low=1)
    gif("59-assistant", inside, 117, 177.6, 180, a59)

    uw, torch = clip("walk-usher2"), clip("usher-torch")

    def find_face(m):
        """A seated person's face in the strip: the middle of their skin's pixels between 40 and 60 px over the floor."""
        xs, ys = [], []
        for y in range(FLOOR - 60, FLOOR - 38):
            for x in range(int(px(m, 117)) - 18, int(px(m, 117)) + 18):
                r, g, b = inside.getpixel((x, y))[:3]
                if r > 170 and r > g + 25 and g > b and g > 100:
                    xs.append(x)
                    ys.append(y)
        return (sum(xs) / len(xs), sum(ys) / len(ys)) if xs else None

    FACES = {m: find_face(m) for m in (212.29, 218.96)}

    def light_face(f, face, k):
        if not face:
            return
        cx, cy = face
        for y in range(int(cy) - 7, int(cy) + 8):
            for x in range(int(cx) - 7, int(cx) + 8):
                dd = ((x - cx) ** 2 + (y - cy) ** 2) ** 0.5
                if dd > 7:
                    continue
                w = k * 0.45 * (1 - dd / 7)
                r, g, b, a = f.getpixel((x, y))
                f.putpixel((x, y), (int(r + (255 - r) * w), int(g + (236 - g) * w), int(b + (190 - b) * w), a))

    def n3(f, t, P):                    # stops between the sitters (212.3 and 213.25 m; 218.96 and 219.9 m)
        m, held, way = leg(t, 212.8, 219.4, USHER_PACE, 2.6)
        if held:
            fi = int(((t % 2.4) / 2.4) * len(torch)) % len(torch)
            putw(f, torch[fi], P(m), 20)     # (10: no beam drawn)
            # (10, the user: "Maybe the face of the sitting person there should be lit up a bit from the light": the
            # sitter forward of her, her torch raised in that hand, warmer and brighter round the face while it is up.)
            k = {2: 0.5, 3: 1.0, 4: 1.0, 5: 1.0, 6: 1.0, 7: 0.5}.get(fi, 0.0)
            if k:
                face = FACES[212.29 if m < 216 else 218.96]
                light_face(f, face, k)
        else:
            put(f, uw[int(t * 8) % len(uw)], P(m), flip=way < 0, low=1)
    gif("n3-usher", inside, 117, 216.1, 200, n3)

    hose = clip("deckhand-hose")

    def nozzle(fr):
        """The hose nozzle's tip in his frame (unflipped, he faces aft): the frontmost grey pixel of the metal at his hands."""
        best = None
        for y in range(28, 50):
            for x in range(fr.width - 1, 30, -1):
                c = fr.getpixel((x, y))
                if c[3] and abs(c[0] - c[1]) < 18 and abs(c[1] - c[2]) < 22 and c[0] > 90:
                    if best is None or x > best[0]:
                        best = (x, y)
                    break
        return best

    hose_col = (54, 128, 60, 255), (31, 84, 40, 255)
    TAP_AT = 154.1

    def d75(f, t, P):                   # he faces forward, the planks he hoses; out of her way, washed 20%; behind the rail
        d = ImageDraw.Draw(f, "RGBA")
        # (14: "the water surface has to be higher in order for us to see it between the rail poles": the wet planks on the
        # floor's face, 1 to 7 px up, seen a little from above, under the rail's lowest bar.)
        # (14: 2 px lower; its darker bottom line taken out: "hide or remove the bottom line of the puddle".)
        for y in range(FLOOR - 5, FLOOR + 1):
            d.line((P(149.0) + (FLOOR + 2 - y), y, P(152.0) - (FLOOR + 2 - y) // 2, y), fill=(96, 158, 214, 150))
        # (Its flow outward both ways from where the spray hits it: "two directions out of that point".)
        land = P(150.4)
        for i in range(10):
            way = 1 if i % 2 else -1
            reach = (P(152.0) - 4 - land) if way > 0 else (land - P(149.0) - 4)
            gx = land + way * ((i * 23 + t * 24) % reach)
            gy = FLOOR - 1 - (i * 3) % 4
            d.point((int(gx), gy), fill=(232, 246, 255, 255))
            d.point((int(gx) + way, gy), fill=(232, 246, 255, 170))
        # (His hose "mounted to some water outlet": the tap low on the wall aft of him, the hose from its end along the floor
        # to where his clip's hose ends.)
        tx = P(TAP_AT)
        put(f, TAP, tx, dy=6)
        # (14: "at least twice as slower", then "even slower, and reduce the moving amplitude": 3 a second, and only his
        # frames whose nozzle stays within 2 px, 1, 0, 7, 0: its tip at 49, 50, 51, 50 of his canvas, was 48 to 52.)
        fr = hose[(1, 0, 7, 0)[int(t * 3) % 4]]
        end = P(152.9) + 32 - 1                         # (his canvas's right edge, flipped: the hose's end on the floor)
        cx = tx - TAP.width // 2 + 12                    # (the tap's coupling, its columns 11 to 15, its foot 7 px up)
        for x in range(int(end), int(cx) + 1):
            d.point((x, FLOOR - 2), fill=hose_col[0])
            d.point((x, FLOOR - 1), fill=hose_col[1])
        for y in range(FLOOR - 6, FLOOR - 1):
            d.point((cx, y), fill=hose_col[0])
            d.point((cx + 1, y), fill=hose_col[1])
        # (14: "I hope there will be actual water spraying out of the hose": a fan of drops by rule from his nozzle's tip,
        # measured in each frame of his clip, onto the planks ahead of him; 2 px lower, and drawn before him so that his
        # hose covers where it starts: "the hose should obscure where the water starts".)
        tip = nozzle(fr)
        if tip:
            bb = fr.getbbox()
            tx0 = P(152.9) - fr.width // 2 + (fr.width - 1 - tip[0])
            ty0 = FLOOR - bb[3] + tip[1] + 2
            for j in range(30):
                u = ((t * 2.2 + j / 30) % 1.0)
                sx = tx0 - u * (tx0 - land) + (j % 3 - 1) * u * 7
                sy = ty0 - 4 * u + (FLOOR - 1 - ty0 + 4) * u * u
                a = int(255 * (1 - 0.35 * u))
                d.point((int(sx), int(sy)), fill=(84, 148, 214, a))       # (a darker blue body: on the pale wall)
                d.point((int(sx) + 1, int(sy)), fill=(84, 148, 214, a))
                if j % 3 == 0:
                    d.point((int(sx), int(sy) - 1), fill=(232, 246, 255, a))
        putw(f, fr, P(152.9), 20, flip=True)
        front(f, prom_bare, rail)
    gif("75-deckhand", prom_bare, 98, 151.5, 40, d75)

    # (15, again: "It still gets cut, it changes shapes, filling": made again, only the top of the same grey sheet
    # fluttering, his still but the newspaper, `flutter_fix.py`; played straight through, pinned at both ends.)
    gust = clip("reader-flutter")
    paper = trim(load(ROOT / "assets/source/things/newspaper.png"))

    # (15, the user, 2026-12-02: "the moment he folds his newspaper, it looks cut": the pages went from blown upright back to
    # his open spread in one frame, 5 to 6. Up through his clip's frames and back down the same way; the sheet leaves his
    # paper at the gust's peak, from the paper's top, not from beside his chair.)
    G = list(range(len(gust)))
    PEAK = 4 / 8

    def paper_top(fr):
        xs = [(x, y) for y in range(10, 50) for x in range(40, fr.width)
              if fr.getpixel((x, y))[3] and min(fr.getpixel((x, y))[:3]) > 200]
        x, y = min(xs, key=lambda q: q[1])
        return x, fr.getbbox()[3] - y

    top = paper_top(gust[4])

    def r76(f, t, P):
        q = t % 6
        g = int(q * 8)
        if g < len(G):
            putw(f, gust[G[g]], P(READER_AT), 20)
        else:
            putw(f, READER_IN_CHAIR, P(READER_AT), 20)
        if q >= PEAK:
            k = (q - PEAK) / (6 - PEAK)
            x0 = P(READER_AT) - gust[4].width // 2 + top[0]
            sx = x0 + k * (P(177.0) - x0)
            sy = int(top[1] * (1 - min(1, k * 2.5)) - 3 * math.sin(k * 16))
            put(f, paper, sx, dy=max(0, sy))
        front(f, prom_bare, rail)
    gif("76-newspaper", prom_bare, 98, 173.5, 120, r76)     # (15: "a weird duplication": the static reader was under the clip)

    ww, wm = clip("walk-walkher"), clip("walk-walkhim")

    def w77(f, t, P):                   # 0.9 m/s at 10 a second (4.3 px a frame)
        m, held, way = leg(t, 194.5, 203.5, 0.9, 0.8)
        put(f, wm[int(t * 10) % len(wm)], P(m), flip=way < 0, low=1)
        put(f, ww[int(t * 10 + 3) % len(ww)], P(m) - 24 * way, flip=way < 0, low=1)
        deck_row(f, prom_bare)
        front(f, prom_bare, rail)
    gif("77-walkers", prom, 98, 199.0, 200, w77)

    def roll(name, base, m0, a, b, v, pic, mark=False, tilt=0):
        half, mid = (b - a) / 2, (a + b) / 2
        period = 2 * math.pi * half / v               # (src/world/movers.js `Roller`: v its fastest, m/s)

        def draw(f, t, P):
            ph = 2 * math.pi * t / period
            m = mid - half * math.cos(ph)
            im = pic
            if tilt:
                im = pic.rotate(-math.sin(ph) * tilt, resample=Image.NEAREST, expand=True)
            if mark:                    # (the cup: its straw's end turned by the distance rolled; the lid's light still)
                im = cup_at((m - a) * 48 / (LID.width / 2))     # (rolled distance over the radius: one turn a circumference)
            put(f, im, P(m))
        gif(name, base, m0, (a + b) / 2, 120, draw)

    bare = strip("deck6-inside-strip.png")
    roll("22-stool", bare, 117, *STOOL_AB, ROLL_V, STOOL, tilt=4)
    roll("11-cup", bare, 117, *CUP_AB, ROLL_V, LID, mark=True)

    # (12, the user, 2026-12-02: "Maybe replace with the spilling popcorn", "a" (a second guest who spills her tub), "A
    # woman": the second popcorn guest, in the aisle seat at 233.2 m (the seat's sitter now hers), her tip as the man's,
    # her clip (assets/source/people/aud_popcorn2-raw/tip/), 10 a second, the popcorn left lying 4 s as
    # his (`POPCORN.lie`); washed 12% as the audience; first the seat's own sitter covered by the empty seat at 227.5 m.)
    # (Made again, the user: "There are 'running' pixels all over her", then of a steadied version "No, it doesn't look
    # good. Let's regenerate properly": one clip from her mended picture pinned at both ends (her still; her still with the
    # man's approved heap lying), seed 23, as cut, nothing laid over it: `tip/cut-pa23/`.)
    PC2 = ROOT / "assets/source/people/aud_popcorn2-raw/tip/cut-pa23"
    tip2 = [(load(PC2 / f"{i}.png"), load(PC2 / f"floor-{i}.png")) for i in range(0, 17)]
    seat_at, empty_at = 233.2, 227.5
    theatre = strip("deck6-noeaters-strip.png")
    a = int(round(px(empty_at, 117))) - 26
    theatre.paste(theatre.crop((a, FLOOR - 64, a + 52, FLOOR + 3)), (int(round(px(seat_at, 117))) - 26, FLOOR - 64))

    def pc2(f, t, P):
        x = int(round(P(seat_at)))
        k = int(t * 10)
        if k < 10:                                   # (sat with her tub, as her stand: tip2's first frame)
            im, fl = tip2[0]
        elif k < 10 + len(tip2):
            im, fl = tip2[k - 10]
        else:
            im, fl = tip2[-1]
        f.alpha_composite(washed(im, wall_colour(f, x), 12), (x - 44, FLOOR - 88))
        f.alpha_composite(fl, (x - 44, FLOOR - 88))
    gif("12-popcorn2", theatre, 117, 234.5, 10 + len(tip2) + 40, pc2)

    sys.path.insert(0, str(TRIES))
    import eat as E
    fists = json.load(open(TRIES / "fists.json"))

    def eating(who):
        fr = E.frames(who)[:8]
        return [E.with_fruit(fr[i], fists[who][i], E.bite_state(i, r)) for r in range(3) for i in range(8)]

    EATS = {w: eating(w) for w in fists}

    # (Shot with the eaters themselves hidden: deck6_eater_strip.py; each eater on a screen of their own.)
    noeat = strip("deck6-noeaters-strip.png")

    def eater(who, m, flip=False):
        def draw(f, t, P):              # eating: out of her way, washed 0.6 of the place's 20% with the fruit
            putw(f, EATS[who][int(t * 7) % 24], P(m), 20 * EATING, flip=flip, low=1)     # (8, 9: 1 px lower)
        return draw
    gif("1-studio-eats", noeat, 117, 135.46, 24, eater("studio", 135.46, True), ms=140)
    gif("2-modelguest-eats", noeat, 117, 148.29, 24, eater("modelguest", 148.29), ms=140)

    def eaters33(f, t, P):
        for k, m in zip(("gallery_a", "gallery_b", "gallery_e"), (151.3, 154.0, 157.4)):
            putw(f, EATS[k][int(t * 7) % 24], P(m), 20 * EATING, low=1)     # (7: 1 px lower)
    gif("33-eaters", noeat, 117, 154.6, 24, eaters33, ms=140)

    def eaters77(f, t, P):
        for k, m in (("walkher", 198.5), ("walkhim", 200.0)):
            putw(f, EATS[k][int(t * 7) % 24], P(m), 20 * EATING, low=1)
        deck_row(f, prom_bare)
        front(f, prom_bare, rail)
    gif("77-eaters", prom, 98, 199.0, 24, eaters77, ms=140)


if __name__ == "__main__":
    main()
