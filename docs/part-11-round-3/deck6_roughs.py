"""Deck 6's walk proposed (step 5; docs/fill-method.md parts 2 and 3): each new thing as a flat shape of its size at its
place on the deck's own picture, before any art; and each new person and the new gag moving as flat shapes on the
game's own screen, a few seconds as a GIF (the method's rule of 2026-11-30: "first shown moving, before any art").

Needs the raw strips (in the test folder's walk/):
    python tools/walk.py strip 6 117 250 --query "?reset&play&did=bb1,lunch,bb_lift" --name deck6-inside
    python docs/part-11-round-3/deck6_prom_strip.py
Run from the repo's root:   python docs/part-11-round-3/deck6_roughs.py
Into docs/part-11-round-3/deck6/: roughs-inside.png, roughs-promenade.png and one GIF per moving rough.
"""
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image, ImageDraw  # noqa: E402

import walk  # noqa: E402

OUT = Path(__file__).resolve().parent / "deck6"
FLOOR = walk.TOP
BOX, SPAN, NOTE, WET, LAMP, HER, DUST = (255, 0, 200), (255, 150, 0), (255, 255, 0), (60, 150, 255), (60, 220, 90), (0, 230, 255), (235, 225, 200)


def plate(d, at, text, col=NOTE):
    box = d.textbbox(at, text)
    d.rectangle((box[0] - 2, box[1] - 1, box[2] + 2, box[3] + 1), fill=(20, 20, 28))
    d.text(at, text, fill=col)


def figure(d, x, tall=59, wide=16, col=BOX, back=False, arm=None, sit=False):
    """A person as a flat shape: body, head; `back` a bar across the head (her back to us); `arm` (dx, dy) a raised hand."""
    if sit:
        d.rectangle((x - 8, FLOOR - 44, x + 4, FLOOR - 16), outline=col, width=2)
        d.ellipse((x - 9, FLOOR - 58, x + 5, FLOOR - 44), outline=col, width=2)
        d.rectangle((x + 4, FLOOR - 18, x + 22, FLOOR - 10), outline=col, width=2)
        return
    d.rectangle((x - wide / 2, FLOOR - tall + 14, x + wide / 2, FLOOR - 1), outline=col, width=2)
    d.ellipse((x - 7, FLOOR - tall, x + 7, FLOOR - tall + 16), outline=col, width=2)
    if back:
        d.line((x - 6, FLOOR - tall + 8, x + 6, FLOOR - tall + 8), fill=col, width=3)
    if arm:
        d.line((x, FLOOR - tall + 20, x + arm[0], FLOOR - tall + 20 + arm[1]), fill=col, width=2)


def span(d, a, b, col=SPAN, y=6):
    d.line((a, FLOOR + y, b, FLOOR + y), fill=col, width=2)
    for q in (a, b):
        d.line((q, FLOOR + y - 4, q, FLOOR + y + 4), fill=col, width=2)


# --- The static sheets -------------------------------------------------------------------------------------------
def rough(d, m0, kind, m, label="", sp=None, w=0, h=0, up=84, lx=0, **k):
    x = (m - m0) * 48
    px = lambda v: (v - m0) * 48
    if sp:
        span(d, px(sp[0]), px(sp[1]), k.get("spcol", SPAN))
    top = h or 59
    if kind == "box":
        d.rectangle((x - w / 2, FLOOR - h, x + w / 2, FLOOR - 1), outline=BOX, width=2)
    elif kind == "disc":
        d.ellipse((x - w / 2, FLOOR - w, x + w / 2, FLOOR - 1), outline=BOX, width=2)
        top = w
    elif kind == "person":
        figure(d, x, back=k.get("back"), arm=k.get("arm"), sit=k.get("sit"))
        for s in k.get("stops", ()):
            d.line((px(s), FLOOR + 1, px(s), FLOOR + 12), fill=NOTE, width=2)
    elif kind == "mark":                             # someone already there, ringed
        d.rectangle((x - 11, FLOOR - 62, x + 11, FLOOR + 1), outline=NOTE, width=2)
        top = 62
    elif kind == "lamp":
        d.ellipse((x - 5, FLOOR - up - 5, x + 5, FLOOR - up + 5), fill=LAMP, outline=(20, 20, 28))
        top = up + 6
    elif kind == "rope":
        d.line((x - 1, FLOOR - 30, x - 1, FLOOR - 1), fill=BOX, width=3)
        d.line((x + 23, FLOOR - 30, x + 23, FLOOR - 1), fill=BOX, width=3)
        d.arc((x - 1, FLOOR - 36, x + 23, FLOOR - 18), 20, 160, fill=BOX, width=2)
        top = 34
    elif kind == "cloud":
        for i in range(6):
            cx = px(sp[0]) + (px(sp[1]) - px(sp[0])) * (i + 0.5) / 6
            d.ellipse((cx - 9, FLOOR - 52 + (i % 2) * 6, cx + 9, FLOOR - 34 + (i % 2) * 6), outline=DUST, width=2)
        top = 54
    elif kind == "wet":
        d.rectangle((px(sp[0]), FLOOR - 2, px(sp[1]), FLOOR + 1), fill=WET)
        top = 4
    elif kind == "chair":                            # a deck chair by the wall, its reader in it
        d.line((x - 14, FLOOR - 1, x + 6, FLOOR - 24), fill=BOX, width=2)
        d.line((x - 4, FLOOR - 1, x + 16, FLOOR - 12), fill=BOX, width=2)
        figure(d, x + 2, sit=True)
        d.rectangle((x + 6, FLOOR - 46, x + 20, FLOOR - 30), outline=DUST, width=2)
        top = 58
    if label:
        plate(d, (x - 6 + lx, FLOOR - top - 16), label)


def sheet(raw, m0, crop, things, out, label):
    img = Image.open(walk.OUT / raw).convert("RGB")
    d = ImageDraw.Draw(img)
    for t in things:
        rough(d, m0, t[0], t[1], **t[2])
    a, b = [int((v - m0) * 48) for v in crop]
    rows = walk.rows_of(img.crop((a, 0, b, img.height)), crop[0], label=label)
    rows = rows.resize((rows.width * 2, rows.height * 2), Image.NEAREST)
    rows.save(OUT / out)
    print(OUT / out, rows.size)


INSIDE = [
    ("lamp", 125.2, dict(label="L3 a lamp")),
    ("box", 129.6, dict(w=22, h=16, label="28 towels", sp=(128.5, 130.7))),
    ("mark", 135.46, dict(label="1 an obstacle", lx=-30)),
    ("person", 143.5, dict(label="N2 glasses round", sp=(139.6, 147.4), stops=(139.6, 147.4), lx=-30, arm=(9, -10))),
    ("mark", 148.29, dict(label="2", lx=0)),
    ("mark", 154.5, dict(label="33 stop at a photo, back to us", sp=(150.3, 158.8), lx=-60)),
    ("person", 164.2, dict(label="60 duster", arm=(6, -18), lx=-20)),
    ("cloud", 164.2, dict(sp=(163.0, 165.4))),
    ("box", 171.4, dict(w=16, h=14, label="22 step stool", sp=(170.1, 172.8))),
    ("box", 178.0, dict(w=22, h=16, label="29 books", lx=-10)),
    ("person", 180.0, dict(label="59 shelving", sp=(176.5, 181.5), stops=(177.2, 178.6), lx=-10)),
    ("person", 215.0, dict(label="N3 usher, a torch", sp=(208.0, 220.0), stops=(212.5, 218.0), lx=-30)),
    ("disc", 222.6, dict(w=14, label="61 cymbal", sp=(221.0, 224.5))),
    ("box", 233.5, dict(w=26, h=25, label="30 flight case", sp=(232.4, 234.6))),
]
PROMENADE = [
    ("rope", 109.6, dict(label="A rope forward of the door?", lx=-60)),
    ("wet", 150.5, dict(sp=(149.0, 152.0))),
    ("person", 152.6, dict(label="75 hosing the planks", lx=-50, arm=(-12, 4))),
    ("chair", 170.6, dict(label="76 a reader", sp=(171.0, 177.0))),
    ("person", 196.0, dict(label="77 two walking", sp=(194.0, 204.0), lx=-10)),
    ("person", 196.5, dict()),
]


# --- The moving roughs -------------------------------------------------------------------------------------------
def gif(name, raw, m0, centre, frames, draw, ms=100, title=""):
    """`frames` frames of a screen (480 px) round `centre` m of a raw strip, each drawn by draw(d, t, px) with t in s."""
    img = Image.open(walk.OUT / raw).convert("RGB")
    a = int((centre - m0) * 48) - 240
    base = img.crop((a, 0, a + 480, img.height))
    px = lambda m: (m - m0) * 48 - a
    out = []
    for i in range(frames):
        f = base.copy()
        d = ImageDraw.Draw(f)
        draw(d, i * ms / 1000, px)
        if title:
            plate(d, (4, 4), title)
        out.append(f.resize((f.width * 2, f.height * 2), Image.NEAREST))
    out[0].save(OUT / f"{name}.gif", save_all=True, append_images=out[1:], duration=ms, loop=0)
    print(OUT / f"{name}.gif")


def tri(t, period):
    """0 to 1 and back, by time."""
    q = (t / period) % 2
    return q if q < 1 else 2 - q


def walker(t, a, b, v, hold):
    """Where someone walking to and fro between a and b (m) at v m/s, holding `hold` s at each end, is; and whether held."""
    leg = (b - a) / v
    q = t % (2 * (leg + hold))
    if q < hold:
        return a, True, 1
    if q < hold + leg:
        return a + (q - hold) * v, False, 1
    if q < 2 * hold + leg:
        return b, True, -1
    return b - (q - 2 * hold - leg) * v, False, -1


def her(d, x, col=HER, down=False, sneeze=0.0):
    if down:
        d.rectangle((x - 14, FLOOR - 22, x + 10, FLOOR - 1), outline=col, width=2)
        d.ellipse((x - 20, FLOOR - 36, x - 6, FLOOR - 22), outline=col, width=2)
        return
    dy = int(4 * math.sin(sneeze * 30)) if sneeze else 0
    figure(d, x, col=col)
    if sneeze:
        plate(d, (x - 20, FLOOR - 82 + dy), "A-choo!", col)


def n2(d, t, px):
    x, held, way = walker(t, 139.6, 147.4, 0.7, 1.6)
    figure(d, px(x), back=held, arm=(9 * way, -10))
    if held:
        plate(d, (px(x) - 30, FLOOR - 88), "sets a glass, back to us")
    else:
        plate(d, (px(x) - 30, FLOOR - 88), "walking: bounces her")


def g33(d, t, px):
    for i, (a, b, ph) in enumerate(((150.6, 153.4, 0.0), (153.6, 156.0, 2.3), (156.2, 158.6, 4.1))):
        x, held, _ = walker(t + ph, a, b, 0.5, 3.0)
        figure(d, px(x), back=held, col=BOX if not held else NOTE)
    plate(d, (px(150.6), FLOOR + 10), "yellow: at a photo, back to us, out of her way   pink: walking, bounces her")


def c60(d, t, px):
    # her round of 5 s: dusting (arm low), the tell (arm up, 0.8 s), the shake-out, the cloud drifts across 2 s.
    q = t % 5.0
    x = px(164.2)
    up = 3.2 <= q < 4.0
    figure(d, x, back=True, arm=(6, -22) if up else (8, -8))
    if up:
        plate(d, (x - 20, FLOOR - 92), "the tell: duster up")
    if q >= 4.0 or q < 1.2:
        k = ((q - 4.0) if q >= 4.0 else q + 1.0) / 2.2
        for i in range(6):
            cx = x - 10 - k * 60 + i * 12
            d.ellipse((cx - 8, FLOOR - 50 + (i % 2) * 6, cx + 8, FLOOR - 34 + (i % 2) * 6), outline=DUST, width=2)
    # she walks forward through it on the second round
    hx = px(166.4) - max(0, t - 5.0) * 1.5 * 48
    if 4.0 <= t < 5.0 + 4.0:
        if 9.0 > t >= 9.0 - 1.3 and abs(hx - (x - 30)) < 40:
            pass
    if t >= 5.0:
        if t < 9.2:
            caught = 9.0 <= t
            her(d, max(hx, x - 46), sneeze=(t - 9.0) if caught else 0)
        elif t < 10.6:
            her(d, x - 46, sneeze=t - 9.0)
        else:
            her(d, x - 46, down=True)
            plate(d, (x - 80, FLOOR - 50), "the sneeze: she sits", HER)


def a59(d, t, px):
    x, held, way = walker(t, 177.2, 181.0, 0.6, 2.4)
    figure(d, px(x), back=held, arm=(8 * way, -4))
    d.rectangle((px(178.0) - 11, FLOOR - 16, px(178.0) + 11, FLOOR - 1), outline=NOTE, width=2)
    plate(d, (px(176.4), FLOOR + 10), "back to us at the shelf; walking, bounces her; the pile 29 a hop")


def n3(d, t, px):
    q = t % 16
    path = [(0, 208.0), (2.6, 212.5), (5.0, 212.5), (8.3, 218.0), (10.7, 218.0), (16.0, 208.0)]
    for (t0, a), (t1, b) in zip(path, path[1:]):
        if t0 <= q < t1:
            x = a + (b - a) * (q - t0) / (t1 - t0)
            held = a == b
            break
    figure(d, px(x), back=held, arm=(10, 6) if held else (8, 2))
    if held:
        d.polygon([(px(x) + 10, FLOOR - 33), (px(x) + 30, FLOOR - 20), (px(x) + 30, FLOOR - 40)], outline=NOTE)
        plate(d, (px(x) - 40, FLOOR - 88), "her torch on a row, back to us")


def d75(d, t, px):
    d.rectangle((px(149.0), FLOOR - 2, px(152.0), FLOOR + 1), fill=WET)
    x = px(152.6)
    sw = math.sin(t * 2.2)
    figure(d, x, arm=(-14, 6 + int(4 * sw)))
    for i in range(5):
        d.point((x - 16 - i * 4, FLOOR - 32 + i * 5 + int(3 * sw)), fill=WET)
    hx = px(145.0) + t * 2.2 * 48
    if hx < px(150.2):
        her(d, hx)
    else:
        her(d, px(150.2), down=True)
        plate(d, (px(148.0), FLOOR - 50), "run onto: she slips (1)", HER)
    plate(d, (px(147.0), FLOOR + 10), "he stands at the rail, out of her way; walked over: nothing")


def r76(d, t, px):
    x = px(170.6)
    d.line((x - 14, FLOOR - 1, x + 6, FLOOR - 24), fill=BOX, width=2)
    figure(d, x + 2, sit=True)
    d.rectangle((x + 6, FLOOR - 46, x + 20, FLOOR - 30), outline=DUST, width=2)
    q = t % 6
    if q < 1.0:
        plate(d, (x - 20, FLOOR - 80), "a gust: his paper flaps")
    if q >= 1.0:
        k = (q - 1.0) / 5.0
        sx = x + 22 + k * (px(177.0) - x - 22)
        sy = FLOOR - 30 + 26 * min(1, k * 2.5) - 6 * math.sin(k * 18)
        d.rectangle((sx - 7, sy - 3, sx + 7, sy + 3), outline=DUST, width=2)
    plate(d, (x - 20, FLOOR + 10), "a sheet blows along the deck: stepped on running, the paper's slip")


def w77(d, t, px):
    for off in (0.0, 0.5):
        x, held, way = walker(t, 194.0 + off, 203.5 + off, 1.3, 0.6)
        figure(d, px(x), arm=(10 * way, -6 if int(t * 4) % 2 else 2))
    plate(d, (px(193.0), FLOOR + 10), "in step, to and fro; into her: the bounce (10f); a hop between them?")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    sheet("deck6-inside-strip.png", 117, (118, 237), INSIDE, "roughs-inside.png",
          "deck 6 inside, 118 to 237 m: the new things as flat shapes at their size (L3, 28, N2, 60, 22, 29, 59, N3, 61, 30), "
          "1 and 2 made obstacles, 33 made over")
    sheet("prom6-strip.png", 98, (98, 215), PROMENADE, "roughs-promenade.png",
          "deck 6's promenade, 98 to 215 m: its forward end, 75, 76, 77")
    gif("n2-barmaid", "deck6-inside-strip.png", 117, 143.5, 160, n2, title="N2: the barmaid's round (flat shapes)")
    gif("33-gallery", "deck6-inside-strip.png", 117, 154.6, 120, g33, title="33: the gallery's three")
    gif("60-dust-sneeze", "deck6-inside-strip.png", 117, 164.2, 130, c60, title="60: the duster's cloud, her sneeze")
    gif("59-assistant", "deck6-inside-strip.png", 117, 179.0, 120, a59, title="59: the assistant shelving, 29 her pile")
    gif("n3-usher", "deck6-inside-strip.png", 117, 213.5, 160, n3, title="N3: the usher's round")
    gif("75-deckhand", "prom6-strip.png", 98, 150.0, 60, d75, title="75: the deckhand hosing the planks")
    gif("76-newspaper", "prom6-strip.png", 98, 173.5, 120, r76, title="76: the reader's newspaper")
    gif("77-walkers", "prom6-strip.png", 98, 199.0, 160, w77, title="77: two power walkers")


if __name__ == "__main__":
    main()
