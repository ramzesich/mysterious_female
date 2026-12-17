"""The sofa stuck on the midship stairs, deck 10 up to the pool deck, and its two men (the user, 2026-12-13, 10X to 10AD;
assets/source/sofa/, its README has the jobs) to assets/ship/sofa/sofa.png + sofa.json; played by src/world/sofa.js.

Each clip's frames are 96 px cells as cut: the newcomer's `heave` and `wipe`, the old hand's `raise` (his hand from his lap to
the back of his head), `scratch` and `point`, and the sofa tilted to the stairs (`sofa`). The old hand is drawn behind the sofa
(the user: "Make the old guy's foot obscured by the sofa"), and only the hand he points with over it: `arm`, his pointing frames
above and forward of ARM, again in front. Set on the halls' open steps (tools/build_halls.py; 2026-12-17): the newcomer's feet on
the first and the second, the sofa's castors on the fifth and the eighth, the old hand sitting on the tenth. (On the closed steps
before them what of the newcomer's feet lay under a step's top was cut off.)
"""
import json
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SRC, OUT = ROOT / "assets" / "source" / "sofa", ROOT / "assets" / "ship" / "sofa"
CELL, COLS = 96, 10
X0, Y0 = 5437, 576                      # the window the art was made in, its top left in the world
YOUNG, OLD, SOFA = (-18, 31), (54, -36), (34, 29)       # each one's cell's top left in that window (the sofa's own picture's)
ARM = (41, 72)                          # in his cell: the hand he points with is forward of and above this


def frames(name):
    return [Image.open(p).convert("RGBA") for p in sorted((SRC / name).glob("*.png"))]


def arm_only(img):
    out = img.copy()
    px = out.load()
    for x in range(CELL):
        for y in range(CELL):
            if x >= ARM[0] or y >= ARM[1]:
                px[x, y] = (0, 0, 0, 0)
    return out


def main():
    point = frames("point")
    sofa = Image.new("RGBA", (CELL, CELL))
    sofa.alpha_composite(Image.open(SRC / "sofa.png").convert("RGBA"), (0, 0))
    clips = {"heave": frames("heave"), "wipe": frames("wipe"),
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
