"""The promenade, the boat walkway over it and the ship's boats (deck 6 outside; the user's overhaul, 2026-12-17:
"What bothers me the most are the ladders, railings, the boat walkway as a whole, the boats, the background windows").

From the approved sources (`assets/source/ship/promenade/`, `assets/source/ship/lifeboats/gen/`, their READMEs have the
PixelLab jobs) and the places in `tools/ship_layout.py` (`PROMENADE`) to the pictures the game lays over the recess:

- `assets/ship/lifeboat-<n>.png` (1, 3, 7, 9, their roof hatch shut), `lifeboat-round.png` (5, the one she climbs into: its
  open hatch is the game's, recoloured here into `assets/source/things/lifeboat-hatch-*.png`), `tender.png`,
  `rescue-boat.png`: washed 12% toward the ship's white;
- `assets/ship/promenade/back.png`: behind her, the tall windows, the ovals, the pipe, the hose boxes and vents, the davits,
  the stations' signs, the life rafts, the boats' cables (generated pieces washed 12% toward the wall);
- `walk.png`: the walkway's edge, its brackets and the crew's railing, over her; `front.png`: the promenade's railing and
  its walled ends in the hull's own weathered plating (`tools/shell_paint.py`), their openings' steel edges and sills;
  `column.png`, `opening.png` (the wall's thickness seen in an opening), `ladder.png`, `ladder-low.png` (its sliding part);
- `promenade.json`: where each lies, the life rings' places, and the boxes of what stands there for the `promenade`
  playtest, which checks them against everything the game puts beside them.

**The places are rules:** a davit's leg stands under each hook of the big boats along the open part; over the walled ends
it ends on their top, and the rescue boats hang from the deck over them. No ring before a leg, no bracket, post or clip on
a leg, a ladder, a column or a sign. An overlap of its own pieces stops the build.

Run after a change of the layout or of the hull's paint, then `tools/build_things.py` (the hatch) and
`tools/build_ship_map.py`:
    python tools/build_promenade.py
"""
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

import build_ship_map as B
import shell_paint
from draw_lifeboat import HOOKS, SIZES

ROOT = Path(__file__).resolve().parent.parent
SRC, GEN = ROOT / "assets" / "source" / "ship" / "promenade", ROOT / "assets" / "source" / "ship" / "lifeboats" / "gen"
OUT, SHIP = ROOT / "assets" / "ship" / "promenade", ROOT / "assets" / "ship"
THINGS = ROOT / "assets" / "source" / "things"

PR = B.PROMENADE
FLOOR = B.floor_y(PR["deck"])                    # the promenade's; the y's below are px up from it
X0, X1 = (B.x_of(m) for m in PR["span"])
Y0 = FLOOR - 280                                 # the strips' top: 8 px over the underside of deck 8's floor
OPEN = (B.x_of(PR["enclosed"][0][1]), B.x_of(PR["enclosed"][-1][0]))
SINK = 1                                         # `PLAYER.sink`: what stands before her feet reaches this much lower
WHITE, WALL = (0xE8, 0xEA, 0xEC), (0xC9, 0xCE, 0xD3)
WASH = 0.12
NUMBERS = [1, 3, 5, 7, 9]                        # the lifeboats, from the bow


def h(c, a=255):
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) + (a,)


LIT, WHT, S1, S2, S3, S4 = map(h, ("#ffffff", "#eff1f2", "#dbe0e4", "#bcc5cd", "#97a2ae", "#6d7886"))
RED = h("#c8585c")


# --- The places ------------------------------------------------------------------------------------------------
def big(kind):
    return kind != "rescue-boat"


BOATS = [(B.exact_x(m), kind) for m, kind in PR["boats"]]
HANGS = [(x + round(f * SIZES[k][0]), k) for x, k in BOATS for f in HOOKS[k][0]]      # every hook's column
LEGS = [x for x, k in HANGS if big(k) and OPEN[0] < x < OPEN[1]]
COLUMNS = [B.exact_x(m) for m in PR["columns"]]
LADDERS = [B.x_of(125), B.x_of(208.7)]           # (tools/build_world.py's two)
OVALS = [B.exact_x(m) for m in PR["portholes"]]
STATIONS = [(B.exact_x(m), letter) for m, letter in PR["stations"]]
HOSES, VENTS, RAFTS = ([B.exact_x(m) for m in PR[k]] for k in ("hoses", "vents", "rafts"))
GLASS = [(B.exact_x(a), B.exact_x(b)) for a, b in PR["glazed"]]
DOORS = [B.x_of(m) for m in PR["doors"]]


def near(x, xs, d):
    return any(abs(x - v) < d for v in xs)


BRACKETS = [x for x in range(X0 + 24, X1, 96) if not near(x, LEGS, 24) and not near(x, LADDERS, 28)
            and not near(x, COLUMNS, 16) and not near(x, [s for s, _ in STATIONS], 24)]
WALK_POSTS = [x for x in range(X0 + 24, X1, 48) if not near(x, COLUMNS, 9)]
RAIL_POSTS = [x for x in range(OPEN[0], OPEN[1] + 1, 48) if not near(x, COLUMNS, 9)]
CLIPS = [x for x in range(OPEN[0] + 56, OPEN[1] - 16, 64) if not near(x, LEGS, 16) and not near(x, LADDERS, 20)
         and not near(x, COLUMNS, 10) and not any(a - 13 < x < b + 22 for a, b in GLASS)]


def rings():
    """The life rings on the handrail between two posts, about every 12 m, clear of the doors and the davits' feet."""
    out = []
    for rx in range(OPEN[0] + 24 + 4 * 48, OPEN[1] - 48, 12 * 48):
        while near(rx, DOORS, 60) or near(rx, LEGS, 40):
            rx += 48
        out.append(rx)
    return out


RINGS = rings()


def boxes():
    """What of this stands where something else could meet it: [name, x0, y0, x1, y1], world px."""
    f = lambda n, x0, up0, x1, up1: [n, x0, FLOOR - up0, x1, FLOOR - up1]
    out = []
    for x in LEGS:
        out += [f("davit-leg", x - 9, 124, x + 9, 68), f("davit-foot", x - 15, 68, x + 15, 33), f("davit-plinth", x - 19, 33, x + 19, 0)]
    out += [f("porthole", x - 21, 107, x + 21, 52) for x in OVALS]
    out += [f("station", x - 16, 138, x + 16, 104) for x, _ in STATIONS]
    out += [f("hose-box", x, 48, x + 24, 18) for x in HOSES] + [f("vent", x, 104, x + 34, 82) for x in VENTS]
    out += [f("rafts", x - 6, 206, x + 122, 149) for x in RAFTS] + [f("ladder", x - 12, 138, x + 12, 0) for x in LADDERS]
    out += [f("column", x - 9, 272, x + 9, 0) for x in COLUMNS] + [f("bracket", x - 5, 139, x + 5, 126) for x in BRACKETS]
    out += [f("ring", x - 13, 28, x + 13, 2) for x in RINGS]
    out += [f("door", x - 20, 74, x + 20, 0) for x in DOORS]
    return out


def check():
    """None of these on another of them."""
    all_ = boxes()
    for i, a in enumerate(all_):
        for b in all_[i + 1:]:
            if a[0].startswith("davit") and b[0].startswith("davit"):
                continue
            assert not (a[1] - 4 < b[3] and b[1] - 4 < a[3] and a[2] < b[4] and b[2] < a[4]), ("on each other", a, b)


# --- Drawing ---------------------------------------------------------------------------------------------------
class Strip:
    """A picture over the whole promenade, drawn into by world px."""

    def __init__(self, height):
        self.im = Image.new("RGBA", (X1 - X0, height), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.im)

    def r(self, x, y, w, hh, c):
        self.d.rectangle((x - X0, y - Y0, x - X0 + w - 1, y - Y0 + hh - 1), fill=c)

    def put(self, im, x, y):
        self.im.alpha_composite(im, (x - X0, y - Y0))

    def save(self, name):
        """Trimmed to its rows; returns its top in the world."""
        a, b = self.im.getbbox()[1], self.im.getbbox()[3]
        self.im.crop((0, a, self.im.width, b)).save(OUT / f"{name}.png", optimize=True)
        return Y0 + a


def washed(im, to, k=WASH):
    a = np.asarray(im.convert("RGBA")).astype(float)
    a[..., :3] = np.round(a[..., :3] + (np.array(to) - a[..., :3]) * k)
    return Image.fromarray(a.astype(np.uint8))


def piece(name):
    return washed(Image.open(SRC / f"{name}.png"), WALL)


# --- The boats -------------------------------------------------------------------------------------------------
DIGITS = {1: ("01", "11", "01", "01", "01"), 3: ("111", "001", "011", "001", "111"), 5: ("111", "100", "110", "001", "110"),
          7: ("111", "001", "010", "010", "010"), 9: ("111", "101", "111", "001", "110")}
HATCH = {(234, 118, 100): (0xEE, 0x74, 0x58), (232, 103, 103): (0xD9, 0x50, 0x45), (188, 85, 98): (0x96, 0x32, 0x36)}
HATCH_SHUT_AT = (90, 27)


def hatch(part):
    """A roof hatch's piece (cut from the old boat) in the new canopy's reds."""
    im = Image.open(GEN / f"hatch-{part}-old.png").convert("RGBA")
    px = im.load()
    for x in range(im.width):
        for y in range(im.height):
            if px[x, y][3] and px[x, y][:3] in HATCH:
                px[x, y] = HATCH[px[x, y][:3]] + (255,)
    return im


def boats():
    joined = Image.open(GEN / "lifeboat-joined.png").convert("RGBA")
    kinds = [k for _, k in PR["boats"] if k.startswith("lifeboat")]
    assert len(kinds) == len(NUMBERS) and kinds.index("lifeboat-round") == NUMBERS.index(5), kinds
    for n, kind in zip(NUMBERS, kinds):
        im = joined.copy()
        d = ImageDraw.Draw(im)
        for j, row in enumerate(DIGITS[n]):
            for i, c in enumerate(row):
                if c == "1":
                    d.rectangle((46 + i * 3, 90 + j * 3, 48 + i * 3, 92 + j * 3), fill=h("#39466f"))
        if kind == "lifeboat":
            im.alpha_composite(hatch("closed"), HATCH_SHUT_AT)
        washed(im, WHITE).save(SHIP / f"{'lifeboat-round' if kind == 'lifeboat-round' else f'lifeboat-{n}'}.png", optimize=True)
    for part in ("back", "front"):
        washed(hatch(part), WHITE).save(THINGS / f"lifeboat-hatch-{part}.png")
    for kind, name in (("tender", "tender-joined"), ("rescue-boat", "rescue-joined")):
        im = washed(Image.open(GEN / f"{name}.png"), WHITE)
        assert im.size == SIZES[kind], (kind, im.size)
        im.save(SHIP / f"{kind}.png", optimize=True)


# --- Behind her ------------------------------------------------------------------------------------------------
LETTERS = {"B": ("110", "101", "110", "101", "110"), "C": ("011", "100", "100", "100", "011"),
           "D": ("110", "101", "101", "101", "110"), "E": ("111", "100", "110", "100", "111")}


def station(s, x, letter):
    """An assembly station's sign, hung from the walkway by two rods (the user's photos)."""
    y, green = FLOOR - 126, h("#3f8f6d")
    for xx in (x - 10, x + 9):
        s.r(xx, y - 12, 1, 12, S4)
    s.r(x - 16, y, 32, 22, S4)
    s.r(x - 15, y + 1, 30, 20, green)
    s.r(x - 15, y + 1, 30, 1, h("#6fb593"))
    s.r(x - 12, y + 4, 13, 14, WHT)
    for dx, dy in ((-9, 7), (-4, 7), (-9, 13), (-4, 13)):
        s.r(x + dx, y + dy, 2, 2, green)
    s.r(x - 7, y + 10, 3, 2, green)
    for j, row in enumerate(LETTERS[letter]):
        for i, c in enumerate(row):
            if c == "1":
                s.r(x + 5 + i * 2, y + 6 + j * 2, 2, 2, WHT)


def back():
    s = Strip(282)
    # (The pipe under the walkway, in its clips, along the open part's wall.)
    runs = [OPEN[0]] + [v for a, b in GLASS for v in (a - 8, b + 8)] + [OPEN[1]]
    for a, b in zip(runs[::2], runs[1::2]):
        for k, c in enumerate((S1, S2, S3)):
            s.r(a, FLOOR - 128 + k, b - a, 1, c)
    for x in CLIPS:
        s.r(x - 1, FLOOR - 130, 3, 7, S3)
        s.r(x - 1, FLOOR - 130, 1, 7, S1)
    for a, _ in GLASS:
        s.put(piece("windows-joined"), a - 7, FLOOR - 262)
    for x in OVALS:
        s.put(piece("oval-cut"), x - 28, FLOOR - 112)
    for x in HOSES:
        s.put(piece("hose-box-cut"), x - 8, FLOOR - 52)
    for x in VENTS:
        s.put(piece("vent-cut"), x - 4, FLOOR - 108)
    head, leg = piece("davit-head-cut"), piece("davit-leg-cut")
    for x, kind in HANGS:
        if big(kind):                             # the davit's upper part, down behind its boat to the walkway
            for y in range(40, 126):
                s.put(head.crop((0, 38, 48, 39)), x - 24, FLOOR - 274 + y)
            s.put(head.crop((0, 0, 48, 40)), x - 24, FLOOR - 274)
        else:
            s.put(head.crop((0, 0, 48, 15)), x - 24, FLOOR - 274)
    for x in LEGS:
        s.put(leg, x - 28, FLOOR - 140)
    for x in RAFTS:
        s.put(piece("rafts-cut"), x - 10, FLOOR - 210)
    for x, letter in STATIONS:
        station(s, x, letter)
    # The cables, wire ropes as src/wire.js draws them, from the pulley to each ring's eye.
    n = iter(NUMBERS)
    for bx, kind in BOATS:
        name = kind if kind != "lifeboat" else f"lifeboat-{next(n)}"
        if kind == "lifeboat-round":
            next(n)
        pic = Image.open(SHIP / f"{name}.png").convert("RGBA")
        for f in HOOKS[kind][0]:
            hx = round(f * SIZES[kind][0])
            eye = FLOOR - 264 + next(y for y in range(pic.height) if pic.getpixel((hx, y))[3]) + 1
            for y in range(FLOOR - 261, eye):
                s.r(bx + hx - 1, y, 3, 1, h("#1a1f23"))
                s.r(bx + hx, y, 1, 1, h("#6b6b68") if (y // 2) % 2 else h("#41464b"))
    return s.save("back")


# --- Before her ------------------------------------------------------------------------------------------------
def walk():
    """The walkway: its edge, the brackets that hold it, the crew's white railing (as high as the promenade's)."""
    s, top, w = Strip(282), FLOOR - B.DECK_PITCH, X1 - X0
    for k, (n, a) in enumerate(((4, 46), (3, 22))):     # its shade on what is under it
        s.r(X0, top + 5 + k * 4, w, n, (50, 60, 80, a))
    for k, c in enumerate((LIT, WHT, WHT, WHT, S1, S2, S4, S1, S1, S2, S4)):
        s.r(X0, top - 6 + k, w, 1, c)
    for x in WALK_POSTS:
        s.r(x - 1, top - 30, 3, 25, WHT)
        s.r(x + 1, top - 28, 1, 22, S3)
        s.r(x - 3, top - 8, 7, 2, WHT)
        s.r(x - 3, top - 7, 7, 1, S3)
        s.r(x, top - 3, 1, 1, S3)
    for x in BRACKETS:
        for i in range(12):
            e = i // 3
            s.r(x - 5 + e, top + 5 + i, 10 - 2 * e, 1, S1)
            s.r(x + 4 - e, top + 5 + i, 1, 1, S3)
            s.r(x - 5 + e, top + 5 + i, 1, 1, LIT)
        s.r(x - 2, top + 17, 4, 1, S4)
    for y, c in ((31, LIT), (30, WHT), (29, S3), (18, LIT), (17, S3)):
        s.r(X0, top - y, w, 1, c)
    return s.save("walk")


OPENING, ROUND = (80, 70), 7                     # an opening of the walled ends, px, and its corners


def inside(x, y, g=0):
    """Is a px of an opening's own (its corner 0, 0) inside it, `g` px let out all round?"""
    w, hh = OPENING
    r = ROUND + g
    if not (-g <= x < w + g and -g <= y < hh + g):
        return False
    qx = r - g - 0.5 - x if x < r - g else x - (w + g - r - 0.5) if x >= w + g - r else 0
    qy = r - g - 0.5 - y if y < r - g else y - (hh + g - r - 0.5) if y >= hh + g - r else 0
    return not (qx > 0 and qy > 0) or math.hypot(qx, qy) <= r - 0.2


def walled_ends(s):
    """The ends' wall over her: the hull's plating, weathered as the side round it is, its openings cut out."""
    W, H = OPENING
    floor = FLOOR
    for p, q in PR["enclosed"]:
        a, b, top = B.x_of(p), B.x_of(q), floor - 128
        flat = np.zeros((128 + SINK, b - a, 3), np.float32)
        flat[:] = WHITE
        rgb = shell_paint.sill_rust(B, shell_paint.weathered(flat, a, top), a, top)
        rgba = np.dstack([np.round(rgb), np.full(rgb.shape[:2], 255.0)])

        def px(x, y, c):
            if a <= x < b and top <= y < floor + SINK:
                rgba[y - top, x - a] = c
        for ox, oy in shell_paint.openings(B):
            if not a <= ox < b:
                continue
            for k, shade in enumerate((.93, .955, .98)):      # the sill's shade on the plating
                rgba[oy + H + 5 + k - top, ox - 6 - a:ox + W + 6 - a, :3] *= shade
            for y in range(-5, H + 6):
                for x in range(-5, W + 6):
                    if inside(x, y):
                        c = (0, 0, 0, 0)
                    elif inside(x, y, 1):
                        c = h("#8e99a5" if y < H / 2 else "#a9b3bd")
                    elif inside(x, y, 3):
                        c = h("#fafbfb" if y < 0 or x < 0 else "#d3d9de")
                    elif inside(x, y, 4):
                        c = h("#b9c2ca")
                    else:
                        continue
                    px(ox + x, oy + y, c)
            for k, c in enumerate(("#ffffff", "#e4e8eb", "#b4bdc6")):
                for x in range(-6, W + 6):
                    px(ox + x, oy + H + 2 + k, h(c))
        s.put(Image.fromarray(np.clip(np.round(rgba), 0, 255).astype(np.uint8)), a, top)


def opening():
    """The wall's thickness seen in an opening, its upper and forward faces in shade (over the inner wall)."""
    im = Image.new("RGBA", OPENING, (0, 0, 0, 0))
    for x in range(OPENING[0]):
        for y in range(OPENING[1]):
            if inside(x, y):
                c = "#aeb7c0" if not inside(x, y - 4) else "#bcc4cc" if not inside(x - 3, y) else "#c9cfd4" if not inside(x, y - 8) else None
                if c:
                    im.putpixel((x, y), h(c))
    im.save(OUT / "opening.png", optimize=True)


def front():
    s, f, (a, b) = Strip(282), FLOOR, OPEN
    for x in RAIL_POSTS:
        s.r(x - 1, f - 28, 3, 28, WHT)
        s.r(x + 1, f - 28, 1, 27, S3)
        s.r(x - 1, f - 28, 3, 1, S3)
        s.r(x - 3, f - 3, 7, 3 + SINK, WHT)
        s.r(x - 3, f - 3, 7, 1, LIT)
        s.r(x + 2, f - 2, 2, 2 + SINK, S3)
    for y in (23, 16, 9):
        s.r(a, f - y, b - a, 1, LIT)
        s.r(a, f - y + 1, b - a, 1, S3)
    # The handrail, varnished mahogany (the user's photos), its lengths' joints.
    for k, c in enumerate(("#c98a63", "#a35a40", "#8a4636", "#6a322e", "#4a2630")):
        s.r(a, f - 33 + k, b - a, 1, h(c))
    for x in range(a + 92, b - 16, 288):
        s.r(x, f - 33, 1, 4, h("#6a322e"))
    walled_ends(s)
    return s.save("front")


def column():
    """A column from the promenade to the deck over the walkway, its collar where the walkway is bolted to it."""
    im = Image.new("RGBA", (18, 272 + SINK), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    r = lambda x, y, w, hh, c: d.rectangle((x, y, x + w - 1, y + hh - 1), fill=c)
    for i, c in enumerate((S3, WHT, LIT, LIT, WHT, WHT, S1, S1, S2, S4)):
        r(4 + i, 0, 1, 272 + SINK, c)
    for y in (0, 266):
        r(0, y, 18, 5, WHT)
        r(0, y + 4, 18, 1, S3)
        r(0, y, 18, 1, LIT)
    r(2, 121, 14, 13, WHT)
    r(14, 121, 2, 13, S2)
    r(2, 133, 14, 1, S4)
    r(2, 121, 14, 1, LIT)
    for x in (4, 13):
        for y in (125, 129):
            r(x, y, 1, 1, S4)
    im.save(OUT / "column.png", optimize=True)


def ladder():
    """A ladder: what is fixed to the wall (its grips over the walkway), and the part that slides, let down from behind it.
    Both 32 px wide, the ladder's middle at 16; the fixed one's top 190 px over the promenade, the other's foot its last row."""
    im = Image.open(SRC / "ladder-cut.png").convert("RGBA")      # folded up: its foot 72 px over the promenade
    im.crop((0, 0, 32, 116)).save(OUT / "ladder.png", optimize=True)
    low = Image.new("RGBA", (32, 76), (0, 0, 0, 0))
    turn = im.crop((0, 50, 32, 66))              # two rungs, clear of the wall's brackets
    for k in range(5):
        y = 73 - 16 * (k + 1)
        # (The rungs in step with the fixed part's: 8 px apart, the foot bar's top at 116 of the folded picture.)
        low.paste(turn.crop((0, max(0, -y), 32, 16)), (0, max(0, y)))
    low.paste(im.crop((0, 116, 32, 119)), (0, 73))
    low.save(OUT / "ladder-low.png", optimize=True)


def main():
    check()
    OUT.mkdir(parents=True, exist_ok=True)
    boats()
    info = {"x": X0, "back": back(), "walk": walk(), "front": front(), "rings": RINGS,
            "openings": [[x, y] for x, y in shell_paint.openings(B)], "boxes": boxes()}
    opening()
    column()
    ladder()
    (OUT / "promenade.json").write_text(json.dumps(info), encoding="utf-8")
    print("the promenade:", len(LEGS), "davits' legs, rings at", RINGS)


if __name__ == "__main__":
    main()
