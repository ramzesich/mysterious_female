"""BW's rough (2026-12-06): the boat walkway's empty bay between its columns (131.5 to 142.2 m), from the walkway's
shot (r78_walkway.py's strip), with a tarpaulin lashed over a stack of deck chairs at the bay's aft end, one corner
loose; drawn flat by rule, three moments: the lull (the corner hangs), the tell (it lifts and flutters), the gust (it
whips out forward at her head's height). She is her own sheet's frames: standing in its way, crawling under it.
Into docs/part-11-round-3/deck7/r78-bw-rough.png (3x).

    python docs/part-11-round-3/deck7/r78_bw_rough.py"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image, ImageDraw  # noqa: E402

from playtest import exact_x as X  # noqa: E402

OUT = Path(__file__).resolve().parent
STRIP = Image.open(OUT / "r78-walkway-strip.png").convert("RGBA")
L0 = int(X(98.0))
A, B = 128.5, 143.5
FLOOR = 170                      # the walkway's floor row in the strip (TOP = D7 - 170)
base = STRIP.crop((int(X(A)) - L0, 0, int(X(B)) - L0, FLOOR + 12))
px = lambda m: int(X(m)) - int(X(A))       # noqa: E731

meta = json.load(open(ROOT / "assets/sprites/her.json"))
sheet = Image.open(ROOT / "assets/sprites/her.png").convert("RGBA")
CELL, COLS = meta["cell"], meta["cols"]


def her(n, flip=False):
    f = sheet.crop(((n % COLS) * CELL, (n // COLS) * CELL, (n % COLS + 1) * CELL, (n // COLS + 1) * CELL))
    return f.transpose(Image.FLIP_LEFT_RIGHT) if flip else f


CANVAS, DARK, LIGHT, ROPE = (138, 140, 104), (98, 102, 74), (170, 170, 132), (92, 64, 44)
P0, P1, PH = px(138.6), px(141.6), 38          # the stack under its tarp: from, to, height


def stack(d):
    top = FLOOR - PH
    d.rounded_rectangle([P0, top, P1, FLOOR], radius=6, fill=CANVAS, outline=DARK, width=1)
    for x in range(P0 + 14, P1 - 6, 22):
        d.line([(x, top + 3), (x - 4, FLOOR - 2)], fill=DARK, width=1)            # folds
    d.line([(P0 + 4, top + 2), (P1 - 6, top + 2)], fill=LIGHT, width=1)            # lit top
    for x in (P0 + 30, P1 - 30):                                                  # lashings
        d.line([(x, top), (x, FLOOR)], fill=ROPE, width=1)


def corner(d, state):
    top = FLOOR - PH
    x, y = P0 + 2, top + 4                     # where the loose corner leaves the stack
    if state == "lull":
        pts = [(x, y), (x - 10, y + 6), (x - 12, y + 22), (x, y + 18)]
    elif state == "tell":
        pts = [(x, y), (x - 18, y - 10), (x - 30, y - 6), (x - 24, y + 2), (x - 10, y + 8), (x, y + 12)]
    else:
        pts = [(x, y), (x - 40, y - 16), (x - 80, y - 14), (x - 96, y - 6), (x - 74, y - 2), (x - 40, y + 2), (x, y + 10)]
    d.polygon(pts, fill=CANVAS, outline=DARK)
    if state != "lull":
        d.line([pts[1], pts[-2]], fill=LIGHT, width=1)
        tail = pts[len(pts) // 2]
        d.line([tail, (tail[0] - 10, tail[1] + 6)], fill=ROPE, width=1)          # the lashing's loose end


def frame(state, who):
    im = base.copy()
    d = ImageDraw.Draw(im)
    stack(d)
    if who == "stand":
        im.alpha_composite(her(0, flip=False), (px(135.6) - CELL // 2, FLOOR - CELL + 1))
    elif who == "crawl":
        im.alpha_composite(her(428), (px(135.9) - CELL // 2, FLOOR - CELL + 1))
    d = ImageDraw.Draw(im)
    corner(d, state)
    return im


TILES = [("lull: the corner hangs", frame("lull", None)), ("tell: it lifts, flutters", frame("tell", None)),
         ("gust: out at her head (she stands: hit)", frame("gust", "stand")),
         ("gust: she crawls under it", frame("gust", "crawl"))]

Z = 3
w, h = base.width * Z, base.height * Z
out = Image.new("RGB", (w * 2 + 10, (h + 16) * 2), (255, 255, 255))
dd = ImageDraw.Draw(out)
for k, (tag, t) in enumerate(TILES):
    x, y = (k % 2) * (w + 10), (k // 2) * (h + 16)
    out.paste(t.convert("RGB").resize((w, h), Image.NEAREST), (x, y))
    dd.text((x + 3, y + h + 2), tag, fill=(0, 0, 0))
    for m in range(129, 144):
        xx = x + px(m) * Z
        dd.line([(xx, y + h - 8), (xx, y + h)], fill=(255, 0, 0), width=2)
        dd.text((xx + 2, y + h - 20), str(m), fill=(0, 0, 0))
out.save(OUT / "r78-bw-rough.png")
print(out.size, "crawl bbox:", her(428).getbbox(), "stand bbox:", her(0).getbbox())
