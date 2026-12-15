"""Deck 11's salon made again (the user, 2026-12-15: 11DJ, 11DM, 11DO, all of it at 12%, mirrored; docs/part-11-round-3-log.md, "6, the salon"), from
assets/source/people/sneezer-raw/:
- the ship's pieces, each on its own canvas in its own colours, the near blacks the ship's ink: `salon-station` (a dressing table with its lit mirror),
  `salon-chair`, `hood-dryer` (with its chair) and `manicure-table` into assets/source/ship/<piece>-2/ (run
  tools/build_ship_art.py after);
- the man under the dryer, every frame of his, washed 12% as they are, turned to face forward: assets/ship/salon/sneezer.png and .json; the cucumber
  slice in its flight and on the eyes in full colour: slice.png. Played by src/world/sneezer.js.
- the stylist and his client at the forward mirror, the wrong colour (the user, 2026-12-15: 11DR, assets/source/people/wrongcolour-raw/scene.py), washed the same: the two
  without her phone, colour.png, her phone and what it rests on, colour-phone.png, the round, colour.json. Played by src/world/wrongcolour.js.
(`salon-client-2` is the client as she sat there at first, the source of their rough.)
    python tools/build_salon.py"""
import json
import sys
from pathlib import Path
from PIL import Image
ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "assets/source/people/sneezer-raw"
sys.dont_write_bytecode = True
sys.path.insert(0, str(RAW))
import frames as FR                                                                      # noqa: E402
WALL, WASH, INK = (0xE9, 0xDF, 0xCC), 0.12, (46, 34, 47)     # (as tools/build_ship_art.py's -lt)
TOP, W, H, COLS = 24, 96, 64, 12                             # his cell: rows 24 to 87 of the clips' 96, the floor under its last row
OUT = ROOT / "assets/ship/salon"


def inked(im):
    im = im.copy(); px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            if a and r + g + b < 127 and max(r, g, b) < 58:
                px[x, y] = INK + (255,)
    return im


def washed(im):
    im = inked(im); px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            px[x, y] = tuple(round(c * (1 - WASH) + w * WASH) for c, w in zip((r, g, b), WALL)) + (255,) if a else (0, 0, 0, 0)
    return im


def nails():
    """The manicure table (11DO) off the green, the ground's tint on its edges taken to grey, turned."""
    im = Image.open(RAW / "gen/nails-1.png").convert("RGBA"); px = im.load()
    for y in range(64):
        for x in range(96):
            r, g, b, _ = px[x, y]
            if g > 120 and g - r > 110 and g - b > 70:
                px[x, y] = (0, 0, 0, 0)
            elif g - r > 55 or (g - max(r, b) > 14 and not (47 <= x <= 67 and y >= 33)):
                k = (r + b) // 2; px[x, y] = (k, k, k, 255)
    return im.transpose(Image.FLIP_LEFT_RIGHT)


still = lambda n: Image.open(RAW / f"still/{n}.png").convert("RGBA")
for name, im in (("salon-station", still("table")), ("salon-chair", still("chair")), ("salon-client", still("client")),        # (no piece of the ship's any more: wrongcolour-raw/pair.py reads it)
                 ("hood-dryer", still("furniture").transpose(Image.FLIP_LEFT_RIGHT)), ("manicure-table", nails())):
    d = ROOT / f"assets/source/ship/{name}-2"; d.mkdir(parents=True, exist_ok=True)
    im = inked(im); im.save(d / "frame_0.png"); print(name, im.getbbox())

F = FR.frames(); cells, clips = [], {}
for n in ("calm", "bare", "sneeze", "fresh"):
    clips[n] = [len(cells), len(F[n])]
    for f in F[n]:
        assert not f.crop((0, 0, 96, TOP)).getbbox(), n
        cells.append(washed(f.transpose(Image.FLIP_LEFT_RIGHT).crop((0, TOP, W, TOP + H))))
sheet = Image.new("RGBA", (COLS * W, -(-len(cells) // COLS) * H))
for i, c in enumerate(cells):
    sheet.paste(c, (i % COLS * W, i // COLS * H))
OUT.mkdir(parents=True, exist_ok=True); sheet.save(OUT / "sneezer.png")
s = Image.new("RGBA", (24, 6))                               # (6 x 6 each: full, three quarters, its edge)
for k, n in enumerate(("full", "half", "edge")):
    a = FR.art(n); s.paste(a, (k * 6, (6 - a.height) // 2))
s.crop((0, 0, 18, 6)).save(OUT / "slice.png")
json.dump({"w": W, "h": H, "clips": clips}, open(OUT / "sneezer.json", "w"), separators=(",", ":"))
print(len(cells), "cells", sheet.size, clips)

# The wrong colour: each picture of the round once, her phone's sixteen apart.
sys.path.insert(0, str(ROOT / "assets/source/people/wrongcolour-raw"))
import scene as C                                                                        # noqa: E402


def packed(ims, name, cols):
    """The cells cut to what any of them has; saved; their place in the 128 x 96."""
    b = [im.getbbox() for im in ims]; x0, y0, x1, y1 = min(q[0] for q in b), min(q[1] for q in b), max(q[2] for q in b), max(q[3] for q in b)
    w, h = x1 - x0, y1 - y0; sh = Image.new("RGBA", (cols * w, -(-len(ims) // cols) * h))
    for i, im in enumerate(ims):
        sh.paste(im.crop((x0, y0, x1, y1)), (i % cols * w, i // cols * h))
    sh.save(OUT / name); print(name, len(ims), "cells of", (w, h), sh.size)
    return [x0, y0], [w, h]


S, seen, ims, steps = C.steps(), {}, [], []
for step, ms in S:
    if step not in seen:
        seen[step] = len(ims); ims.append(washed(C.compose(step, only="pair")))
    steps.append([seen[step], ms])
up = [i for i, (step, _) in enumerate(S) if step[0][0] == "no-1"]
pair, pw = packed(ims, "colour.png", 14)
phone, hw = packed([washed(C.compose(S[0][0], i, "phone")) for i in range(len(C.FLICKS))], "colour-phone.png", 8)
json.dump({"floor": 88, "pair": pair, "pairCell": pw, "phone": phone, "phoneCell": hw, "steps": steps, "hair": [step[2] for step, _ in S], "up": [up[0], up[-1] + 1],
           "flicks": len(C.FLICKS), "thumbMs": C.THUMB_MS, "rest": 13}, open(OUT / "colour.json", "w"), separators=(",", ":"))
print(len(steps), "steps", sum(m for _, m in steps) / 1000, "s")
