"""The carpet fitter of deck 7's atrium walk and the bulge under his carpet (deck 7's play-test, 4, GT; the user, 2026-12-07;
src/world/fitter.js), from assets/source/people/fitter-raw/ (its README has the jobs):

  assets/source/people/fitter/    his clips for the people's sheet, in his own colours: `walk`, `stomp` (each frame on its
                                  lowest row: the game lifts him by fitter.json's `lift`), `scratch`, `bite`
  assets/ship/fitter/             bulge.png, 64 x 32 cells, the floor's line at row 28: the bulge at every height, 0 to 14 px (11 at rest: the user, of 19, "too big, make it smaller")
                                  (rows taken out of the generated one's, or laid twice); ripple.png, the same cells, the
                                  low wave that runs under the carpet, 1 to 5 px; fitter.json

    python tools/build_fitter.py       then tools/build_people.py, tools/build_heads.py"""
import json
import shutil
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SRC, PEOPLE, OUT = ROOT / "assets/source/people/fitter-raw", ROOT / "assets/source/people/fitter", ROOT / "assets/ship/fitter"
INK = (46, 34, 47, 255)
CARPET, RIM, LIGHT, FOLD, DASH = (72, 74, 119), (95, 107, 160), (87, 91, 140), (50, 52, 81), (143, 211, 255)
FLOOR, MID, HIGH, WIDE = 48, 48, 19, 29         # the generated picture's floor row, the bulge's middle column, its height, half its width
CELL, LINE = (64, 32), 28


def hard(im):
    """No soft edges; the black outlines the game's ink."""
    im = im.convert("RGBA")
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            px[x, y] = (0, 0, 0, 0) if a <= 127 else INK if r + g + b < 60 else (r, g, b, 255)
    return im


def clip(name, out, ids, size, at=(0, 0)):
    d = PEOPLE / out
    if d.exists():
        shutil.rmtree(d)
    d.mkdir(parents=True)
    for k, i in enumerate(ids):
        im = hard(Image.open(SRC / "clips" / name / f"{i}.png"))
        o = Image.new("RGBA", (size, size))
        o.paste(im, at, im)
        o.save(d / f"{k}.png")


def columns():
    """The generated bulge by columns, from its middle: each its px from its top down through the carpet's three rows."""
    im = Image.open(SRC / "bulge.png").convert("RGB")
    cols = {}
    for i in range(-WIDE, WIDE + 1):
        x = MID + i
        top = next(y for y in range(64) if sum(abs(a - b) for a, b in zip(im.getpixel((x, y)), (0xF1, 0xE8, 0xCF))) > 90)
        col = []
        for y in range(top, FLOOR + 3):
            c = im.getpixel((x, y))
            if sum(abs(a - b) for a, b in zip(c, CARPET)) < 16:
                c = CARPET
            # (Its own dashes and its top's glint left out: `hump` lays the dashes along the curve.)
            if c[2] > 180:
                c = CARPET
            col.append(c)
        cols[i] = col
    return cols


COLS = columns()


def hump(h, half):
    """The bulge h px high and `half` px to each side: the generated one's outline and colours; its folds at the foot of each
    side; the carpet's dashes, 2 px in every 6 as on the floor, in even rows along the curve, every other row half a step off
    (the user, of the generated ones cut down: "much less even"). The floor's own rows under it are the floor's."""
    o = Image.new("RGBA", CELL)
    mid = CELL[0] // 2
    tall = {}
    for i in range(-half, half + 1):
        col = COLS[max(-WIDE, min(WIDE, round(i * WIDE / half)))]
        u = tall[i] = round((len(col) - 3) * h / HIGH)
        for y in range(1, u + 1):
            c = RIM if y == u else LIGHT if h > 5 and y >= u - 2 and -half * 0.4 < i < half * 0.15 else CARPET
            o.putpixel((mid + i, LINE - y), c + (255,))
    if h >= 4:
        foot = max(i for i, u in tall.items() if u)
        for side in (-1, 1):
            for n, k in ((2, 3), (5, 4)):
                for j in range(min(k, h // 2)):
                    i = side * (foot - n - j)
                    y = j + 1
                    if tall[i] > y:
                        o.putpixel((mid + i, LINE - y), FOLD + (255,))
    rows = max(1, round(h / 3.5))
    for r in range(rows):
        for i in range(-half, half + 1):
            u = tall[i]
            y = max(1, round(u * (r + 0.45) / rows))
            if h >= 3 and u > y and (i + 60 + 3 * (r % 2)) % 6 < 2:
                o.putpixel((mid + i, LINE - y), DASH + (255,))
    return o


def main():
    still = hard(Image.open(SRC / "inputs/stand64.png"))
    still.save(PEOPLE / "stand.png")
    clip("walk-a", "walk", range(1, 9), 80, (-1, 0))
    clip("jump-b", "stomp", range(17), 96, (-1, 0))
    clip("scratch-a", "scratch", range(13), 80, (-1, 0))
    clip("bite-a", "bite", range(8), 64)
    OUT.mkdir(parents=True, exist_ok=True)
    for name, heights, half in (("bulge", range(0, 15), 19), ("ripple", range(0, 6), 13)):
        o = Image.new("RGBA", (CELL[0] * len(heights), CELL[1]))
        for k, h in enumerate(heights):
            if h:
                o.paste(hump(h, half), (k * CELL[0], 0))
        o.save(OUT / f"{name}.png")
    lift = []
    for i in range(17):
        box = Image.open(SRC / "clips/jump-b" / f"{i}.png").convert("RGBA").getbbox()
        lift.append(92 - box[3])
    (OUT / "fitter.json").write_text(json.dumps({"cell": CELL, "line": LINE, "lift": lift}), encoding="utf8")
    print("lift", lift)


if __name__ == "__main__":
    main()
