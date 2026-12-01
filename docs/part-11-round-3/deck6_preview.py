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
    cx = (bb[0] + bb[2]) / 2
    base.alpha_composite(im, (int(round(x - cx)), FLOOR - bb[3] + low - dy))


def strip(raw):
    return load(walk.OUT / raw)


def px(m, m0):
    return (m - m0) * 48


# --- The things, as generated (cut to their drawn part) ----------------------------------------------------------
BASKET, STOOL, BOOKS = trim(load(THINGS / "basket2.png")), trim(load(THINGS / "stool2.png")), trim(load(THINGS / "books.png"))
CYMBAL, CASE, BINOC = trim(load(THINGS / "cymbal.png")), trim(load(THINGS / "case.png")), trim(load(THINGS / "binoculars.png"))
CHAIR = trim(load(THINGS / "deckchair.png"))
READER, GUEST = load(TRIES / "reader.png"), load(TRIES / "wjguest.png")


def statics_inside(img, m0=117):
    put(img, BASKET, px(129.6, m0))
    put(img, STOOL, px(171.4, m0))
    put(img, BOOKS, px(178.0, m0))
    put(img, CASE, px(233.5, m0))
    put(img, CYMBAL, px(222.6, m0))
    # the Windjammer's guest in the armchair forward of the table, facing it (aft)
    put(img, GUEST, px(139.15, m0), low=-3)


def statics_prom(img, m0=98):
    put(img, CHAIR, px(170.6, m0))
    put(img, READER, px(170.9, m0), low=-6)
    put(img, BINOC, px(117.2, m0), dy=31)       # (on the rail's top, where the open deck ends: the covered end is behind its wall)


def sheet_art():
    """Each new piece beside her standing frame, at the game's size, enlarged three times."""
    me = trim(her("stand", 0))
    items = [me, BASKET, STOOL, BOOKS, CYMBAL, CASE, BINOC, CHAIR,
             trim(load(TRIES / "chars/cleaner/Idle/rotations/east.png")) if (TRIES / "chars/cleaner/Idle/rotations/east.png").exists() else me,
             trim(load(TRIES / "chars/assistant/Idle/rotations/east.png")),
             trim(load(TRIES / "chars/deckhand/Idle/rotations/east.png")),
             trim(load(TRIES / "chars/usher/Idle/rotations/east.png")),
             trim(load(TRIES / "chars/walkher/Idle/rotations/east.png")),
             trim(load(TRIES / "chars/walkhim/Idle/rotations/east.png")),
             trim(READER), trim(GUEST), trim(load(TRIES / "tray-barmaid.png")), trim(load(TRIES / "barmaid-back-tray.png"))]
    names = ["her", "28", "22", "29", "61", "30", "binoc.", "76 chair", "60", "59", "75", "N3", "77", "77", "76", "N2 guest",
             "N2 tray", "N2 back"]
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


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    sheet_art()
    inside, prom = strip("deck6-inside-strip.png"), strip("prom6-strip.png")
    statics_inside(inside)
    statics_prom(prom)
    rows_sheet(inside, 117, (118, 237), "preview-inside.png", "deck 6 inside: the new things at the game's px (28, 22, 29, 61, 30, N2's guest)")
    rows_sheet(prom, 98, (98, 215), "preview-promenade.png", "deck 6's promenade: the binoculars on the rail at the open deck's forward end (117.2 m), 76's reader")

    tw, back = clip("barmaid-traywalk"), trim(load(TRIES / "barmaid-back-tray.png"))

    def n2(f, t, P):
        m, held, way = leg(t, 140.5, 147.2, 0.7, 2.0)     # (at the guest's table, aft of it; at the lamp table by the sofa)
        if held:
            put(f, back, P(m) + 6 * way)
        else:
            put(f, tw[int(t * 8) % len(tw)], P(m), flip=way < 0, low=1)
    gif("n2-barmaid", inside, 117, 144.0, 140, n2)

    gw = {k: walk_frames(k) for k in ("gallery_a", "gallery_b", "gallery_e")}
    gb = {k: trim(load(TRIES / f"back-{k}.png")) for k in gw}

    def g33(f, t, P):
        for k, (a, b, ph) in zip(gw, ((150.7, 153.3, 0.0), (153.7, 156.0, 2.3), (156.4, 158.5, 4.1))):
            m, held, way = leg(t + ph, a, b, 0.5, 3.0)
            put(f, gb[k] if held else gw[k][int(t * 7) % len(gw[k])], P(m), flip=(way < 0 and not held), low=1)
    gif("33-gallery", inside, 117, 154.6, 140, g33)

    dust, shake = clip("cleaner-dust"), clip("cleaner-shake")
    run, sneeze, sit = [her("run", i) for i in range(8)], clip("sneeze", True), clip("sneeze-sit", True)

    def c60(f, t, P):
        x = P(164.2)
        q = t % 6.0
        if q < 3.6:
            put(f, dust[int(q * 8) % len(dust)], x)
        else:
            put(f, shake[min(len(shake) - 1, int((q - 3.6) * 6))], x)
        if q >= 4.4 or t >= 6 and q < 1.4:                     # the cloud drifts forward across her lane
            k = ((q - 4.4) if q >= 4.4 else q + 1.6) / 3.0
            d = ImageDraw.Draw(f, "RGBA")
            for i in range(9):
                cx = x - 14 - k * 70 + (i % 5) * 9
                cy = FLOOR - 50 + (i // 5) * 10 + int(4 * math.sin(i + t * 3))
                r = 6 + (i % 3)
                d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(226, 214, 190, int(150 * (1 - k * 0.6))))
        hx = P(168.5) - max(0, t - 6.0) * 2.4 * 48      # she runs forward into it on the cloud's second round
        if t < 6.0:
            return
        stop = x - 44
        if hx > stop:
            put(f, run[int(t * 12) % 8], hx, flip=True)
        else:
            u = t - 6.0 - (P(168.5) - stop) / (2.4 * 48)
            seq = sneeze[:14] + sit
            put(f, seq[min(len(seq) - 1, int(u * 9))], stop, flip=True)
    gif("60-dust-sneeze", inside, 117, 164.0, 150, c60)

    aw, shelve = clip("walk-assistant"), clip("assistant-shelve")

    def a59(f, t, P):
        m, held, way = leg(t, 177.4, 181.2, 0.6, 2.4)
        if held:
            put(f, shelve[int(((t % 2.4) / 2.4) * len(shelve)) % len(shelve)], P(m))
        else:
            put(f, aw[int(t * 8) % len(aw)], P(m), flip=way < 0, low=1)
    gif("59-assistant", inside, 117, 179.2, 140, a59)

    uw, torch = clip("walk-usher"), clip("usher-torch")

    def n3(f, t, P):
        q = t % 16
        path = [(0, 208.0), (2.6, 212.5), (5.0, 212.5), (8.3, 218.0), (10.7, 218.0), (16.0, 208.0)]
        for (t0, a), (t1, b) in zip(path, path[1:]):
            if t0 <= q < t1:
                m = a + (b - a) * (q - t0) / (t1 - t0)
                held, way = a == b, (1 if b > a else -1)
                break
        if held:
            put(f, torch[int(((q % 2.4) / 2.4) * len(torch)) % len(torch)], P(m))
            d = ImageDraw.Draw(f, "RGBA")
            d.polygon([(P(m) + 4, FLOOR - 26), (P(m) + 34, FLOOR - 4), (P(m) - 24, FLOOR - 4)], fill=(255, 240, 170, 60))
        else:
            put(f, uw[int(t * 8) % len(uw)], P(m), flip=way < 0, low=1)
    gif("n3-usher", inside, 117, 213.5, 160, n3)

    hose = clip("deckhand-hose")

    def d75(f, t, P):
        d = ImageDraw.Draw(f, "RGBA")
        d.rectangle((P(149.0), FLOOR - 1, P(152.0), FLOOR + 1), fill=(90, 150, 210, 200))
        for i in range(6):
            gx = P(149.2) + ((i * 37 + int(t * 20)) % int(P(152.0) - P(149.2)))
            d.point((gx, FLOOR), fill=(230, 245, 255, 255))
        put(f, hose[int(t * 8) % len(hose)], P(152.9))
    gif("75-deckhand", prom, 98, 151.0, 40, d75)

    gust = clip("reader-gust")
    paper = trim(load(ROOT / "assets/source/things/newspaper.png"))

    def r76(f, t, P):
        q = t % 6
        f.alpha_composite(f.copy())          # (nothing; the chair and he are in the strip already)
        if q < 1.0:
            g = gust[int(q * 8) % len(gust)]
            put(f, CHAIR, P(170.6))
            put(f, g, P(170.9), low=-6)
        if q >= 1.0:
            k = (q - 1.0) / 5.0
            sx = P(171.3) + k * (P(177.0) - P(171.3))
            sy = int(28 * (1 - min(1, k * 2.5)) - 3 * math.sin(k * 16))
            put(f, paper, sx, dy=max(0, sy))
    gif("76-newspaper", prom, 98, 173.5, 120, r76)

    ww, wm = clip("walk-walkher"), clip("walk-walkhim")

    def w77(f, t, P):
        m, held, way = leg(t, 194.5, 203.5, 1.3, 0.8)
        put(f, wm[int(t * 10) % len(wm)], P(m), flip=way < 0, low=1)
        put(f, ww[int(t * 10 + 3) % len(ww)], P(m) - 24 * way, flip=way < 0, low=1)
    gif("77-walkers", prom, 98, 199.0, 160, w77)

    sys.path.insert(0, str(TRIES))
    import eat as E
    fists = json.load(open(TRIES / "fists.json"))

    def eating(who):
        """Three rounds of the clip, the tangerine on the traced hand, bitten at 3, the bitten picture from 5 on."""
        fr = E.frames(who)[:8]
        return [E.with_fruit(fr[i], fists[who][i], E.bite_state(i, r)) for r in range(3) for i in range(8)]

    EATS = {w: eating(w) for w in fists}

    def eaters(f, t, P):
        for who, m in (("studio", 135.46), ("modelguest", 148.29)):
            b = EATS[who]
            put(f, b[int(t * 7) % len(b)], P(m), flip=who == "studio")
    gif("1-2-eaters", inside, 117, 141.8, 50, eaters, ms=140)

    def eaters33(f, t, P):
        for k, m in zip(("gallery_a", "gallery_b", "gallery_e"), (151.5, 154.5, 157.5)):
            b = EATS[k]
            put(f, b[int(t * 7) % len(b)], P(m))
    gif("33-eaters", inside, 117, 154.6, 50, eaters33, ms=140)

    def eaters77(f, t, P):
        for k, m in (("walkher", 198.5), ("walkhim", 200.0)):
            b = EATS[k]
            put(f, b[int(t * 7) % len(b)], P(m))
    gif("77-eaters", prom, 98, 199.0, 50, eaters77, ms=140)


if __name__ == "__main__":
    main()
