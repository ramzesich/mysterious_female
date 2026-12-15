"""Her clips cleaned: tries/* -> clips/<name>/<n>.png (96 px, her middle at x 48, the floor under row 85).
The column of mugs taken out of every frame and drawn again from the one whole mug (stills.py), each of the four where the frame has it; the whistle she was
drawn with taken out, her nose and her lips from the stills; the ball the generator drew taken out (the game's own tangerine is there instead), its place printed.
    python assets/source/people/barwaitress-raw/stills.py, then python assets/source/people/barwaitress-raw/clean.py"""
import runpy
from pathlib import Path

from PIL import Image

D = Path(__file__).resolve().parent
T = D / "tries"
W = runpy.run_path(str(D / "stills.py"))
MUG, G, COLUMN, FACE = W["MUG"], W["G"], W["COLUMN"], {"load": W["load"], "free": W["free"]}
NONE = (0, 0, 0, 0)


def frame(n, k):
    im = Image.open(T / n / f"{k}.png").convert("RGBA")
    im.putalpha(im.getchannel("A").point(lambda v: 255 * (v > 127)))
    return im


def grey(p):
    return p[3] and abs(p[0] - p[2]) < 34 and max(p[:3]) > 34


def mug_at(im, k, guess):
    """Where the k-th mug is in a frame: its glass laid over the picture, the best match near the mug over it."""
    best = None
    for dy in (range(-2, 7) if k == 3 else range(guess[1] - 1, guess[1] + 2)):
        for dx in range(guess[0] - 2, guess[0] + 3):
            err = 0
            for j, row in enumerate(MUG):
                for i in range(5):
                    c = G[row[i]] if row[i] in G else None
                    if c is None:
                        continue
                    x, y = COLUMN[0] + i + dx, COLUMN[1] + 6 * k + j + dy
                    p = im.getpixel((x, y)) if 0 <= x < 96 and 0 <= y < 96 else NONE
                    err += sum(abs(p[c_] - c[c_]) for c_ in range(3)) if p[3] else 500
            # (The bottom one stands on her hand: nothing of glass under it.)
            if k == 3:
                err += sum(1200 for x in (54, 55, 56) if grey(im.getpixel((x + dx, 61 + dy))))
            err += 25 * (abs(dx - guess[0]) + abs(dy - guess[1]))
            if best is None or err < best[0]:
                best = (err, dx, dy)
    return best[1], best[2]


def column(im, start, sway=(0, 0, 0, 0)):
    places, g = [None] * 4, start
    for k in (3, 2, 1, 0):          # (from her hands up)
        g = places[k] = mug_at(im, k, g)
    # (Straight where the generator had them one px either way of straight.)
    if max(p[0] for p in places) - min(p[0] for p in places) <= 1:
        places = [(places[3][0], places[3][1])] * 4
    for k, (dx, dy) in enumerate(places):
        x0, y0 = COLUMN[0] + dx, COLUMN[1] + 6 * k + dy
        for y in range(y0 - 1, y0 + 7):
            for x in range(x0, x0 + 9):
                if grey(im.getpixel((x, y))) or (x > x0 + 4 and im.getpixel((x, y))[3] and max(im.getpixel((x, y))[:3]) < 60 and y < y0 + 5):
                    im.putpixel((x, y), NONE)
    if any(sway):                   # (leaned off her shirt: what is beside it there)
        for k, (dx, dy) in enumerate(places):
            for y in range(COLUMN[1] + 6 * k + dy, COLUMN[1] + 6 * k + dy + 6):
                for x in (COLUMN[0] + dx, COLUMN[0] + dx + 1):
                    if not im.getpixel((x, y))[3]:
                        im.putpixel((x, y), im.getpixel((x - 1, y)))
    for k, (dx, dy) in enumerate(places):
        for j, row in enumerate(MUG):
            for i, c in enumerate(row):
                if c != ".":
                    im.putpixel((COLUMN[0] + i + dx + sway[k], COLUMN[1] + 6 * k + j + dy), G[c])
    return places


def brass(p):
    return p[3] and p[0] > 205 and p[1] > 145 and p[2] < 112


def blow_at(im, box):
    """The whistle's own pixels in a frame: its left end and its middle row; everything of the drawn one out."""
    P = [(x, y) for y in range(box[1], box[3]) for x in range(box[0], box[2]) if brass(im.getpixel((x, y)))]
    # (Not a light spot on her chin: the furthest forward of them, and what is with it.)
    P = [q for q in P if q[0] >= max(x for x, _ in P) - 5]
    return (min(x for x, _ in P), round(sum(y for _, y in P) / len(P)), max(x for x, _ in P)) if P else None


def one_whistle(im, guess):
    at = blow_at(im, (guess[0] - 5, guess[1] - 5, guess[0] + 14, guess[1] + 6))
    x, y = (at[0], at[1]) if at else guess
    # (Past her lips there is nothing but it: the drawn one's outline and its tail go.)
    for yy in range(y - 2, y + 3):
        for xx in range(x + 1, x + 10):
            p = im.getpixel((xx, yy))
            if p[3] and (brass(p) or max(p[:3]) < 60):
                im.putpixel((xx, yy), NONE)
    for yy in range(y - 3, y + 2):
        for xx in range(x + 2, x + 11):
            im.putpixel((xx, yy), NONE)
    return x, y


def nose(im, wh, load):
    """The front of her face, her nose and her lips, from the still, where the drawn whistle covered it."""
    (ax, ay), box = ((51, 35), (50, 33, 53, 38)) if load else ((52, 36), (51, 34, 54, 40))
    still = FACE["load" if load else "free"]
    for y in range(box[1], box[3]):
        for x in range(box[0], box[2]):
            im.putpixel((x + wh[0] - ax, y + wh[1] - ay), still.getpixel((x, y)))


def tidy(im, wh):
    """What the whistle left: its dark end as a dot in her cheek, and loose specks in the air."""
    for y in range(wh[1] - 1, wh[1] + 3):
        for x in range(wh[0] - 4, wh[0] + 1):
            around = [im.getpixel((x + i, y + j)) for i in (-1, 0, 1) for j in (-1, 0, 1) if i or j]
            skin = [q for q in around if q[3] and q[0] > 200 and q[1] > 120 and q[2] > 90]
            if max(im.getpixel((x, y))[:3]) < 60 and len(skin) >= 5:
                im.putpixel((x, y), max(set(skin), key=skin.count))
    seen = set()
    for y in range(96):
        for x in range(96):
            if (x, y) in seen or not im.getpixel((x, y))[3]:
                continue
            todo, part = [(x, y)], []
            seen.add((x, y))
            while todo:
                a, b = todo.pop()
                part.append((a, b))
                for q in ((a + i, b + j) for i in (-1, 0, 1) for j in (-1, 0, 1)):
                    if q not in seen and 0 <= q[0] < 96 and 0 <= q[1] < 96 and im.getpixel(q)[3]:
                        seen.add(q); todo.append(q)
            if len(part) < 8:
                for q in part:
                    im.putpixel(q, NONE)


def ball_out(im):
    P = [(x, y) for y in range(66, 86) for x in range(50, 96) if (p := im.getpixel((x, y)))[3] and p[0] > 200 and 90 < p[1] < 190 and p[2] < 90 and p[1] < p[0] - 40]
    P = [(x, y) for x, y in P if y >= 71 or x >= 80]
    if len(P) < 8:
        return None
    cx, top = round((min(x for x, _ in P) + max(x for x, _ in P)) / 2), min(y for _, y in P)
    if top < 71:                    # (flying off: all of it, up past the foot)
        for y in range(60, 80):
            for x in range(min(x for x, _ in P) - 1, 96):
                im.putpixel((x, y), NONE)
        return None
    for y in range(top - 1, 96):
        for x in range(cx - 6, min(96, cx + 8)):
            if y >= top or max(im.getpixel((x, y))[:3]) < 60 and not im.getpixel((x, y - 1))[3]:
                im.putpixel((x, y), NONE)
    return cx, top


def lower_foot(im, by=3, y0=60, box=(53, 71)):
    """Her raised foot down by `by` px onto the game's tangerine, which is that much lower than the ball drawn: her shin that much longer."""
    src = im.copy()
    for x in range(*box):
        for y in range(y0, 80):
            im.putpixel((x, y), src.getpixel((x, max(y0, y - by))) if y - by < 74 else NONE)


# In her kick: a little as her foot comes down on the tangerine, more as she swings at it, settling after (the user: "The cups should wobble when she kicks").
KICK_SWAY = {3: (1, 0, 0, 0), 4: (1, 1, 0, 0), 5: (-1, 0, 0, 0), 6: (1, 0, 0, 0), 9: (-1, 0, 0, 0), 10: (-1, -1, 0, 0), 11: (-1, -1, 0, 0), 12: (2, 1, 1, 0), 13: (2, 1, 1, 0),
             14: (-1, -1, 0, 0), 15: (1, 0, 0, 0)}
# The wobble, a picture each: how far each mug, the top one first, leans along (px); the one in her hands stays.
SWAY = ((0, 0, 0, 0), (1, 0, 0, 0), (2, 1, 1, 0), (2, 1, 1, 0), (1, 1, 0, 0), (-1, 0, 0, 0), (-1, -1, 0, 0), (-1, 0, 0, 0), (1, 1, 0, 0), (1, 0, 0, 0), (0, 0, 0, 0), (0, 0, 0, 0))


def wobbled(im, sway):
    """The column of a picture that has it at the still's own place, its mugs leaned by `sway`; what is seen behind it where one has moved off is
    what is beside it (her swinging hair)."""
    for k in range(4):
        for j, row in enumerate(MUG):
            for i, c in enumerate(row):
                if c != ".":
                    im.putpixel((COLUMN[0] + i, COLUMN[1] + 6 * k + j), NONE)
    for y in range(COLUMN[1], COLUMN[1] + 24):
        for x in range(COLUMN[0], COLUMN[0] + 2):
            if not im.getpixel((x, y))[3]:
                im.putpixel((x, y), im.getpixel((x - 1, y)))
    for k in range(4):
        for j, row in enumerate(MUG):
            for i, c in enumerate(row):
                if c != ".":
                    im.putpixel((COLUMN[0] + i + sway[k], COLUMN[1] + 6 * k + j), G[c])
    return im


def save(name, ims):
    out = D / "clips" / name
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob("*.png"):
        old.unlink()
    for i, im in enumerate(ims):
        im.save(out / f"{i}.png")


if __name__ == "__main__":
    for name, src, ks, load in (("walk-mugs", "walk-load1", range(1, 13), True), ("walk", "walk-free1", range(1, 13), False),
                                ("kick-mugs", "kick-load2", range(16), True), ("kick", "kick-free2", range(16), False)):
        ims, log, at, wh = [], [], (0, 0), (51, 35) if load else (52, 36)
        for k in ks:
            im = frame(src, k)
            ball = ball_out(im) if "kick" in name else None
            if name == "kick" and 4 <= k <= 8:
                lower_foot(im)
            wh = one_whistle(im, wh)
            nose(im, wh, load)
            if load:
                places = column(im, at, KICK_SWAY.get(k, (0, 0, 0, 0)) if name == "kick-mugs" else (0, 0, 0, 0)); at = places[3]
            tidy(im, wh)
            log.append((wh, places[0] if load else "", places[3] if load else "", ball or ""))
            ims.append(im)
        save(name, ims)
        print(name, *log, sep="\n   ")
    # Looking back after Bumbusik, the mugs wobbling; the wobble alone; and with her hands empty the look alone.
    save("look-mugs", [wobbled(frame("look-load1", k), SWAY[k]) for k in range(12)])
    save("wobble", [wobbled(FACE["load"].copy(), SWAY[k]) for k in range(1, 12)])
    save("look", [frame("look-free2", k) for k in range(12)])
    save("counter", [frame("bar1", k) for k in range(16)])
