"""The ship's carpenter on the midship stairs, deck 11 up to deck 12, and the wall panel that will not stay in (the user, 2026-12-14: 11AI,
one step down; assets/source/people/carpenter-raw/, its README has the jobs) to assets/ship/carpenter/carpenter.png + .json and opening.png; played
by src/world/carpenter.js.

(Since 2026-12-17 the panel is the redecorated hall's own cloth, cut from its wall where it hangs, and he and it a step higher, in the
middle of one of the wall's panels (the user's K1): run tools/build_halls.py first. All of it 4 px lower the same day, his feet on the new steps.)

A cell is 80 x 96 px, its top left at (5532, 436) in the world, one for each picture of the round: the man's frames (`man/`, cut off the
generated ones), and the one panel, drawn here at each place and angle it takes so that its wood never changes. `LOOP`: his clip and
its frame, the panel (its top left corner in the cell, clockwise degrees), how long (ms).
    python tools/build_carpenter.py"""
import json
import math
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SRC, OUT = ROOT / "assets" / "source" / "people" / "carpenter-raw", ROOT / "assets" / "ship" / "carpenter"
CELL, COLS = 96, 8
WIDE = 80                               # (the sheet's cells: nothing of them past it, and the lift's button clear of it)
X0, Y0 = 5532, 436
DOWN = (10, 8)                          # one step down from where his clips were made (the user: "He kinda looks up past the panel right now")
HOLE = (5574, 454)                      # the opening behind the panel, in the middle of the hall's last panel of cloth
HALL = (5376, 560)                      # the hall: its forward edge, deck 11's floor
REST, LOW, UP = (42, 18, 0), (42, 18, 19), (44, 10, 18)
LOOP = [("nod", i, REST, 130) for i in range(13)] + [("nod", 0, REST, 500)]
LOOP += [("slip", 2, (42, 18, 2), 220), ("slip", 2, (42, 18, 7), 60), ("slip", 3, (42, 18, 14), 60), ("slip", 4, (42, 18, 20), 60),
         ("slip", 5, (42, 18, 17), 70), ("slip", 6, LOW, 90), ("slip", 7, LOW, 90), ("slip", 8, LOW, 110), ("slip", 9, (42, 17, 19), 90),
         ("slip", 10, (43, 14, 19), 100), ("slip", 11, (44, 11, 18), 110), ("slip", 12, UP, 160), ("slip", 11, (44, 11, 19), 120),
         ("slip", 12, UP, 160), ("slip", 11, (44, 11, 19), 120), ("slip", 12, UP, 180)]
LOOP += [("push", 1, (44, 10, 17), 110), ("push", 2, (43, 12, 14), 110), ("push", 3, (43, 14, 10), 110), ("push", 4, (42, 16, 6), 110),
         ("push", 6, (42, 17, 3), 110), ("push", 7, (42, 18, 1), 110), ("push", 9, REST, 260), ("push", 10, REST, 120), ("push", 12, REST, 320)]
LOOP += [("proud", 3, REST, 120), ("proud", 4, REST, 130), ("proud", 5, REST, 140), ("proud", 8, REST, 500)]


def cloth():
    """The panel: the hall's own wall where it hangs, washed as it is, a dark seam round it, a brass screw in each corner."""
    hall = Image.open(OUT.parent / "halls" / "hall.png").convert("RGBA")
    x, y = HOLE[0] - HALL[0], HOLE[1] - (HALL[1] - hall.height)
    p = hall.crop((x, y, x + 32, y + 48))
    w, h = p.size
    px = p.load()
    shade = lambda c, k: tuple(round(v * k) for v in c[:3]) + (255,)
    for i in range(w):
        for j in range(h):
            if i in (0, w - 1) or j in (0, h - 1):
                px[i, j] = shade(px[i, j], .48)
            elif i == 1 or j == 1:
                px[i, j] = tuple(min(255, v + 22) for v in px[i, j][:3]) + (255,)
            elif i == w - 2 or j == h - 2:
                px[i, j] = shade(px[i, j], .84)
    for i in (3, w - 4):
        for j in (3, h - 4):
            px[i, j] = (233, 196, 118, 255)
            px[i, j + 1] = shade(px[i, j + 1], .62)
    return p


def panel(x, y, deg, src=[]):
    """The panel with its top left corner at (x, y), turned `deg` clockwise: each pixel asked back into its own picture."""
    if not src:
        src.append(cloth())
    src, im = src[0], Image.new("RGBA", (CELL, CELL))
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    for v in range(CELL):
        for u in range(CELL):
            dx, dy = u + .5 - x, v + .5 - y
            a, b = c * dx + s * dy, -s * dx + c * dy
            if 0 <= a < src.width and 0 <= b < src.height:
                im.putpixel((u, v), src.getpixel((int(a), int(b))))
    return im


def figure(clip, i):
    m = Image.open(SRC / "man" / clip / f"{i:02d}.png").convert("RGBA")
    if clip == "push" and i >= 6:
        # His far hand, edge on, stood up like one raised finger: shorter. And his near hand ran into the panel's edge when the clip was
        # made: its outline, now that it lies on the panel.
        for y in range(35):
            for x in range(36, 60):
                m.putpixel((x, y), (0, 0, 0, 0))
        skin = [(x, y) for x in range(37, 60) for y in range(35, 47) if m.getpixel((x, y))[3] and sum(m.getpixel((x, y))[:3]) > 330]
        for x, y in skin:
            for n in ((x + 1, y), (x, y - 1), (x, y + 1)):
                if not m.getpixel(n)[3]:
                    m.putpixel(n, (47, 29, 21, 255))
    return m


def man(clip, i):
    m = Image.new("RGBA", (CELL, CELL))
    m.paste(figure(clip, i), DOWN)
    return m


def main():
    keys, cells, steps = {}, [], []
    for clip, i, at, ms in LOOP:
        # (He and the panel each their own cell: he is washed as a figure in the background, the panel keeps the wall's colours.)
        for key, draw in (((clip, i), man), (at, panel)):
            if key not in keys:
                keys[key] = len(cells)
                cells.append(draw(*key))
        steps.append([keys[clip, i], keys[at], ms])
    sheet = Image.new("RGBA", (COLS * WIDE, -(-len(cells) // COLS) * CELL))
    for n, c in enumerate(cells):
        assert c.getchannel("A").getbbox()[2] <= WIDE, n
        sheet.paste(c.crop((0, 0, WIDE, CELL)), (n % COLS * WIDE, n // COLS * CELL))
    knock = max(range(len(LOOP)), key=lambda n: LOOP[n][2][2])          # (the panel at the end of its drop: its knock)
    OUT.mkdir(parents=True, exist_ok=True)
    sheet.save(OUT / "carpenter.png")
    Image.open(SRC / "opening.png").convert("RGB").crop((16, 8, 48, 56)).save(OUT / "opening.png")
    (OUT / "carpenter.json").write_text(json.dumps({"at": [X0, Y0], "hole": list(HOLE), "steps": steps, "knock": knock}) + "\n", encoding="utf8")
    print(f"{len(cells)} pictures, {len(steps)} steps, {sum(s[2] for s in steps)} ms: {sheet.size}")


if __name__ == "__main__":
    main()
