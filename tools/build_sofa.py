"""The sofa stuck on the midship stairs, deck 10 up to the pool deck, and its two men (the user, 2026-12-13, 10X to 10AD;
assets/source/sofa/, its README has the jobs) to assets/ship/sofa/sofa.png + sofa.json; played by src/world/sofa.js.

Each clip's frames are 96 px cells as cut: the newcomer's `heave` and `wipe`, the old hand's `raise` (his hand from his lap to
the back of his head), `scratch` and `point`, and the sofa tilted to the stairs (`sofa`). Two things are by rule here:
  - the newcomer's feet go behind the steps over the ones he stands on (the user: "Make the young guys' foot obscured by the
    stairs"): what of him lies under a step's top, in that step's columns, is taken out (EDGE, the steps' first columns as
    the game draws them, from 5261 px);
  - the old hand is drawn behind the sofa (the user: "Make the old guy's foot obscured by the sofa"), and only the hand he
    points with over it: `arm`, his pointing frames above ARM px, again in front.
"""
import json
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SRC, OUT = ROOT / "assets" / "source" / "sofa", ROOT / "assets" / "ship" / "sofa"
CELL, COLS = 96, 10
X0, Y0 = 5437, 576                      # the window the art was made in, its top left in the world
YOUNG, OLD, SOFA = (-12, 24), (56, -36), (38, 25)       # each one's cell's top left in that window (the sofa's own picture's)
EDGE = [180, 189, 199, 208, 218, 228, 238, 247, 257, 268, 277, 287, 296, 306, 316]      # (from 5261 px)
FOOT, RISE, ARM, ARM_X = 156, 8, 36, 97


def frames(name):
    return [Image.open(p).convert("RGBA") for p in sorted((SRC / name).glob("*.png"))]


def behind_steps(img):
    out, px = img.copy(), None
    px = out.load()
    for x in range(CELL):
        wx = x + YOUNG[0] + X0 - 5261
        n = sum(1 for e in EDGE if e <= wx) - 1
        if n < 2:
            continue
        for y in range(CELL):
            if y + YOUNG[1] + Y0 - 540 >= FOOT - RISE * n:
                px[x, y] = (0, 0, 0, 0)
    return out


def arm_only(img):
    out = img.copy()
    px = out.load()
    for x in range(CELL):
        for y in range(CELL):
            if y + OLD[1] >= ARM or x + OLD[0] >= ARM_X:
                px[x, y] = (0, 0, 0, 0)
    return out


def main():
    point = frames("point")
    sofa = Image.new("RGBA", (CELL, CELL))
    sofa.alpha_composite(Image.open(SRC / "sofa.png").convert("RGBA"), (0, 0))
    clips = {"heave": [behind_steps(f) for f in frames("heave")], "wipe": [behind_steps(f) for f in frames("wipe")],
             "raise": frames("raise"), "scratch": frames("scratch"), "point": point, "arm": [arm_only(f) for f in point], "sofa": [sofa]}
    cells, anims = [], {}
    for name, fs in clips.items():
        anims[name] = list(range(len(cells), len(cells) + len(fs)))
        cells += fs
    sheet = Image.new("RGBA", (CELL * COLS, CELL * -(-len(cells) // COLS)))
    for i, c in enumerate(cells):
        sheet.paste(c, (i % COLS * CELL, i // COLS * CELL))
    OUT.mkdir(parents=True, exist_ok=True)
    sheet.save(OUT / "sofa.png")
    at = lambda q: [X0 + q[0], Y0 + q[1]]
    (OUT / "sofa.json").write_text(json.dumps(dict(cell=CELL, anims=anims, at=dict(young=at(YOUNG), old=at(OLD), sofa=at(SOFA)))), encoding="utf8")
    print(f"wrote {OUT / 'sofa.png'}  ({len(cells)} cells, {sheet.width}x{sheet.height})")


if __name__ == "__main__":
    main()
