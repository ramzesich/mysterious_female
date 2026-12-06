"""The jackpot machine (deck 7, the casino; the secrets' refinement 16, the user, 2026-12-06): the pair of slot machines at
153.1 m (`slot-pair`), its right machine the one that pays. Built from the map's own picture of the pair
(`assets/ship/ship.png`, `slot-pair`; its 12% twin `slot-pair-lt` made the same way, `MUTE_LIGHT` in
tools/build_ship_art.py), by rule:

- the pair with its right machine's lever taken off (the game draws it, `lever`);
- the lever at each px of its pull (`lever-<d>`: its knob `d` px under its rest), a chrome shaft and a red knob that read
  on the casino's dark red wall (the old one, dark on dark, could hardly be seen), on its own pivot where every machine's
  lever is; pulled toward us: seen from the front the knob comes straight down with her
  fist, the shaft shortening;
- its three reels (`reels-*`): their own symbols at rest, spinning (a strip of symbols scrolled), stopped one by one on
  a tangerine, and all three tangerines for good;
- its lights (`lights-<n>`): the beacon, the marquee and the belly panel lit, in two frames that alternate;
- the chip machine's reels (`slot-reels-*`, the same pair at 166.8 m, the lady's: after refinement 16): a win on three
  green sevens, a loss on one of `SLOT_LOSSES`, each spinning and stopping one by one as the jackpot's.

Each picture twice, `<name>` in full colour and `<name>-lt` washed as the pair is at rest, so the highlight pulses it as a
muted map piece (src/highlight.js). Into `assets/ship/jackpot/`: `pair.png`, `lever.png`, `reels.png`, `lights.png`, each
an atlas with its `.json`, and `jackpot.json` (where each sits on the pair's picture, the lever's pivot, the tray's lip).
"""
import json
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "ship" / "jackpot"
LADY = ROOT / "assets" / "source" / "people" / "slotlady-raw" / "pull"   # (the chip machine's player: her README)
LADY_AT = (-20, -3)          # her frames' canvas (96 x 64) on the pair's picture: the set she was made on

# The pair's picture in the map's atlas (56 x 61) and the wash its twin has.
WASH = 0.12
WALL = (0xE9, 0xDF, 0xCC)    # (the corridor wall muted pieces fade toward: tools/build_ship_art.py's `WALL`)

# Where things are on the pair's picture (px from its top left).
PIVOT = (54, 30)             # the lever's pivot, on the right machine's right side: its own housing, where every
                             # machine's lever is (the user, 2026-12-06: "the exact same spot where the other levers are")
LEVER = 10                   # px from the pivot to the knob's middle
KNOB_REST = PIVOT[1] - LEVER # the knob's middle at rest (row 20: 40 px over the floor)
PULL = 14                    # px the knob comes down with her fist at the bottom of the pull (past the pivot, toward us)
OLD_LEVER = (53, 19, 55, 28) # the old lever's knob and shaft (x0, y0, x1, y1), taken off; its housing kept
REELS = [(35, 3), (39, 4), (44, 3)]   # each reel's first column and width
REEL_TOP, REEL_H = 20, 5
TRAY = (34, 44, 50)          # the tray's lip: first column, row, end column
WIDTH = 58                   # the pair's canvas, two columns wider for the knob

OUTLINE = (46, 34, 47)
CHROME = [(199, 220, 208), (155, 171, 178), (127, 112, 138)]   # light, mid, dark
KNOB = [(252, 167, 144), (232, 59, 59), (174, 35, 52)]        # highlight, red, shade


def pair_pictures():
    sheet = Image.open(ROOT / "assets" / "ship" / "ship.png").convert("RGBA")
    meta = json.load(open(ROOT / "assets" / "ship" / "ship.json"))["frames"]
    def crop(name):
        f = meta[name]["frame"]
        return sheet.crop((f["x"], f["y"], f["x"] + f["w"], f["y"] + f["h"]))
    return crop("slot-pair"), crop("slot-pair-lt")


def wash(img):
    """The -lt twin of a full picture, as the ship's art washes its pieces."""
    out = img.convert("RGBA").copy()
    px = out.load()
    for y in range(out.height):
        for x in range(out.width):
            r, g, b, a = px[x, y]
            if a:
                px[x, y] = (*(round(c + (w - c) * WASH) for c, w in zip((r, g, b), WALL)), a)
    return out


def lever(d):
    """The lever with its knob `d` px under its rest, on the pair's canvas (only the lever's own pixels)."""
    img = Image.new("RGBA", (WIDTH, 61))
    px = img.load()
    cx, py = PIVOT
    ky = KNOB_REST + d                       # the knob's middle
    # The shaft: from the pivot to the knob, a light core between dark edges (toward us past level, over the housing).
    lo, hi = sorted((py - 1, ky))
    for y in range(lo, hi + 1):
        px[cx - 1, y] = OUTLINE + (255,)
        px[cx, y] = CHROME[0] + (255,)
        px[cx + 1, y] = CHROME[2] + (255,)
    # The knob: a ball of 4 x 4 round its middle, outlined, lit from the top left.
    ball = [".aa.",
            "ahrb",
            "arrs",
            ".aa."]
    col = {"a": OUTLINE, "h": KNOB[0], "r": KNOB[1], "s": KNOB[2], "b": KNOB[1]}
    for j, row in enumerate(ball):
        for i, ch in enumerate(row):
            if ch != ".":
                px[cx - 1 + i, ky - 2 + j] = col[ch] + (255,)
    return img


def bare_pair(full):
    """The pair with the old lever taken off (its pivot's housing kept), on the wider canvas."""
    img = Image.new("RGBA", (WIDTH, 61))
    img.alpha_composite(full)
    a = np.asarray(img).copy()
    x0, y0, x1, y1 = OLD_LEVER
    a[y0:y1 + 1, x0:x1 + 1] = 0
    return Image.fromarray(a)


# --- The reels ---------------------------------------------------------------------------------------------
# A strip of symbols per reel, PITCH rows each (a symbol 4 rows tall on the reel's white, a row of white over it), the
# window showing one whole symbol. A reel spins by its strip scrolled down `STEP` rows a frame.
PITCH, STEP, PHASES = 5, 2, 10           # (a strip of 4 symbols is 20 rows: 10 phases of 2 rows; a symbol on rows 1 to 4)
WHITE = (255, 255, 255)
SYM = {
    # (each 4 columns, 4 rows; a 3-wide reel has its own where the 4 do not fit)
    "tangerine": [".l..", ".oo.", "oooO", ".OO."],
    "tangerine3": [".l.", ".o.", "ooO", ".O."],
    "cherry": ["..l.", ".l.l", "r..r", "r..r"],
    "seven": ["yyyy", "...y", "..y.", ".y.."],
    "sevengreen": ["gggg", "...g", "..g.", ".g.."],     # (the chip machine's: the user, 2026-12-06, "the 7's should be green")
    "sevengreen3": ["ggg", "..g", ".g.", ".g."],        # (its own on the 3-wide reel: cut from the 4-wide it lost its stroke)
    "cherrylow": ["...b", "..b.", "hrhr", "rRrR"],      # (the chip machine's cherry, the user's 5 of five: "The cherry looks
    "cherrylow3": ["..b", ".b.", "hrh", "rRr"],         #  very close to the 7's": two lit balls low, a brown stem)
    "bar": ["....", "kkkk", "kwwk", "kkkk"],
}
SCOL = {"l": (35, 144, 99), "o": (251, 107, 29), "O": (234, 79, 54), "r": (232, 59, 59), "y": (249, 194, 43),
        "k": (46, 34, 47), "w": (251, 255, 134), "g": (30, 188, 115), "b": (113, 65, 59), "h": (252, 167, 144),
        "R": (174, 35, 52)}
STRIPS = [["tangerine", "cherry", "seven", "bar"], ["seven", "bar", "tangerine", "cherry"],
          ["bar", "tangerine", "cherry", "seven"]]


def strip(order, w):
    """A reel's whole strip, a picture `w` wide and len(order) * PITCH tall."""
    img = Image.new("RGBA", (w, len(order) * PITCH), WHITE + (255,))
    px = img.load()
    for n, name in enumerate(order):
        rows = SYM.get(f"{name}{w}", SYM[name])
        for j, row in enumerate(rows):
            for i, ch in enumerate(row[:w]):
                if ch != ".":
                    px[i, n * PITCH + 1 + j] = SCOL[ch] + (255,)
    return img


def reel_window(k, at, strips=STRIPS):
    """Reel `k`'s window (its width x REEL_H) with its strip `at` rows down (its first symbol in the middle at 0)."""
    x, w = REELS[k]
    s = strip(strips[k], w)
    n = s.height
    img = Image.new("RGBA", (w, REEL_H))
    for y in range(REEL_H):
        # (row y shows the strip's row y + at: at a multiple of PITCH a whole symbol sits in the window's middle rows)
        img.paste(s.crop((0, (y + at) % n, w, (y + at) % n + 1)), (0, y))
    return img


def tangerine_at(k):
    """The strip's offset that shows reel `k`'s tangerine in the window's middle."""
    n = STRIPS[k].index("tangerine")
    return n * PITCH


def symbol_at(k, name, strips=STRIPS):
    """The strip's offset that shows reel `k`'s `name` in the window's middle."""
    return strips[k].index(name) * PITCH


# The chip machine's outcomes (`haz_chips_3`, 166.8 m, the same pair; the user, 2026-12-06): a win is three sevens
# ("Three sevens": tangerines stay the jackpot's); a loss is one of these mixes, never three alike, never a tangerine.
# Its sevens are green (the user: "the 7's should be green") and its cherry its own (`cherrylow`), on the jackpot's
# strips otherwise.
SLOT_OWN = {"seven": "sevengreen", "cherry": "cherrylow"}
SLOT_STRIPS = [[SLOT_OWN.get(n, n) for n in s] for s in STRIPS]
SLOT_WIN = ["sevengreen"] * 3
SLOT_LOSSES = [["cherrylow", "sevengreen", "bar"], ["sevengreen", "sevengreen", "cherrylow"],
               ["bar", "cherrylow", "sevengreen"], ["cherrylow", "cherrylow", "bar"], ["bar", "sevengreen", "sevengreen"]]


def reels(full, state, strips=STRIPS):
    """The three reels' window (12 x REEL_H, from REELS[0]'s column): `state` a reel's offset each, or None for its own
    picture (the machine's own symbols)."""
    x0 = REELS[0][0]
    img = Image.new("RGBA", (REELS[-1][0] + REELS[-1][1] - x0, REEL_H))
    own = full.crop((x0, REEL_TOP, x0 + img.width, REEL_TOP + REEL_H))
    img.alpha_composite(own)
    for k, at in enumerate(state):
        if at is not None:
            img.paste(reel_window(k, at, strips), (REELS[k][0] - x0, 0))
    return img


# --- The lights ------------------------------------------------------------------------------------------------------
# Lit, each colour of the beacon, the marquee, the small lamps and the belly panel one step up its ladder; the marquee's
# letters lit by alternate columns in the two frames, so its light runs.
LADDER = [(46, 34, 47), (131, 28, 93), (174, 35, 52), (179, 56, 49), (232, 59, 59), (205, 104, 61), (230, 144, 78),
          (247, 150, 23), (249, 194, 43), (251, 185, 84), (213, 224, 75), (251, 255, 134), (255, 255, 255)]
BRIGHT = {(107, 62, 117): (162, 75, 111), (162, 75, 111): (232, 59, 59), (117, 60, 84): (205, 104, 61),
          (144, 94, 169): (251, 185, 84), (199, 220, 208): (255, 255, 255), (145, 219, 105): (213, 224, 75),
          (30, 188, 115): (145, 219, 105), (122, 48, 69): (230, 144, 78), (158, 69, 57): (247, 150, 23)}
BEACON = {(179, 56, 49): (252, 167, 144), (174, 35, 52): (232, 59, 59)}
AREAS = {"beacon": (39, 0, 42, 3), "marquee": (33, 7, 47, 11), "lamps": (31, 29, 50, 30), "belly": (32, 33, 50, 39)}


def up(c):
    if c in BRIGHT:
        return BRIGHT[c]
    if c in LADDER and c != LADDER[0]:
        return LADDER[min(len(LADDER) - 1, LADDER.index(c) + 1)]
    return None


def lights(full, n):
    """Frame `n` (0 or 1) of the lights: only the pixels it lights, on the pair's canvas."""
    img = Image.new("RGBA", (WIDTH, 61))
    src, px = full.load(), img.load()
    for area, (x0, y0, x1, y1) in AREAS.items():
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                c = src[x, y]
                if not c[3]:
                    continue
                if area == "beacon" and n == 1:
                    continue                    # (the beacon flashes: lit in one frame of two)
                if area == "marquee" and (x + n) % 2:
                    continue                    # (the marquee's light runs)
                v = up(c[:3])
                if area == "beacon":
                    v = BEACON.get(c[:3])       # (the beacon flashes: its red lit, its middle white-hot)
                if v:
                    px[x, y] = v + (255,)
    return img


# --- The atlases ----------------------------------------------------------------------------------------------------
def atlas(frames, name):
    """`frames`: {name: picture}, all one size; each also washed (`<name>-lt`). Packed in rows of 16."""
    items = []
    for k, im in frames.items():
        items += [(k, im), (f"{k}-lt", wash(im))]
    w, h = items[0][1].size
    cols = min(16, len(items))
    rows = (len(items) + cols - 1) // cols
    sheet = Image.new("RGBA", (cols * w, rows * h))
    meta = {}
    for i, (k, im) in enumerate(items):
        x, y = (i % cols) * w, (i // cols) * h
        sheet.alpha_composite(im, (x, y))
        meta[k] = {"frame": {"x": x, "y": y, "w": w, "h": h}, "rotated": False, "trimmed": False,
                   "spriteSourceSize": {"x": 0, "y": 0, "w": w, "h": h}, "sourceSize": {"w": w, "h": h}}
    sheet.save(OUT / f"{name}.png")
    json.dump({"frames": meta, "meta": {"image": f"{name}.png", "size": {"w": sheet.width, "h": sheet.height}, "scale": "1"}},
              open(OUT / f"{name}.json", "w"), indent=1)
    return sheet


def build():
    OUT.mkdir(parents=True, exist_ok=True)
    full, lt = pair_pictures()
    assert np.array_equal(np.asarray(wash(full)), np.asarray(lt)), "the -lt twin is washed as tools/build_ship_art.py does"
    atlas({"pair": bare_pair(full)}, "pair")
    atlas({str(d): lever(d) for d in range(PULL + 1)}, "lever")
    rf = {"own": reels(full, [None, None, None]), "won": reels(full, [tangerine_at(k) for k in range(3)])}
    for stopped in range(3):
        for p in range(PHASES):
            rf[f"s{stopped}-{p}"] = reels(full, [tangerine_at(k) if k < stopped else (p * STEP + 7 * k) % 20
                                                 for k in range(3)])
    atlas(rf, "reels")
    # (the chip machine's reels: `win`, `lose<n>` at rest and `<outcome>-s<stopped>-<p>` spinning, stopped one by one)
    sf = {"own": rf["own"]}
    for name, syms in [("win", SLOT_WIN)] + [(f"lose{n}", m) for n, m in enumerate(SLOT_LOSSES)]:
        sf[name] = reels(full, [symbol_at(k, syms[k], SLOT_STRIPS) for k in range(3)], SLOT_STRIPS)
        for stopped in range(3):
            for p in range(PHASES):
                sf[f"{name}-s{stopped}-{p}"] = reels(full, [symbol_at(k, syms[k], SLOT_STRIPS) if k < stopped
                                                            else (p * STEP + 7 * k) % 20 for k in range(3)], SLOT_STRIPS)
    atlas(sf, "slot-reels")
    # (the chip machine's player, the casino lady on its stool, her back to us: her reach, pull and letting go, as cut
    # and mended in her folder (`cut.py`, then `mend.py`), in her own colours; `-lt` washed as the pair is, the wash the
    # casino's people have out of her way)
    lady = {}
    for clip, n in (("reach", 9), ("down", 5), ("back", 9)):
        for i in range(n):
            lady[f"{clip}-{i}"] = Image.open(LADY / clip / f"{i}.png").convert("RGBA")
    atlas(lady, "slot-lady")
    atlas({str(n): lights(full, n) for n in range(2)}, "lights")
    json.dump({"width": WIDTH, "height": full.height, "pivot": PIVOT, "knobRest": KNOB_REST, "pull": PULL,
               "reels": [REELS[0][0], REEL_TOP], "phases": PHASES, "tray": TRAY, "losses": len(SLOT_LOSSES),
               "lady": LADY_AT}, open(OUT / "jackpot.json", "w"), indent=1)
    print("wrote", OUT)


if __name__ == "__main__":
    build()
