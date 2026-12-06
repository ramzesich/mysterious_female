"""The one pair theatre_overlaps.py lists (2026-12-06): deck 6, 245.8 m, the stage's back and its hanging lamp.
From the renderer, she out of sight, the pair's box marked. Into docs/part-11-round-3/deck7/theatre-overlap.png.

    python docs/part-11-round-3/deck7/theatre_overlap_shot.py"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image, ImageDraw  # noqa: E402

import check_overlaps as C  # noqa: E402
import playtest as P  # noqa: E402
import walk  # noqa: E402
from playtest import D6, exact_x as X  # noqa: E402

OUT = Path(__file__).resolve().parent
S = "window.__ship"


def main():
    b = P.Browser(stepped=True)
    try:
        b.open("?reset&play", start=None)
        b.wait(1.0)
        b.eval(f"{S}.spawnAt({{x: {X(238.0)}, y: {D6}, route: 'inside'}})")
        b.wait(1.0)
        objs = json.loads(b.eval(C.DUMP))
        pair = [o for o in objs if C.name_of(o) in ("stage-back", "stage-lamp")]
        b.eval(f"{S}.player.setAlpha(0)")
        cx = X(245.8)
        b.eval(f"(() => {{ const s = {S}; s.cameras.main.stopFollow(); s.cameras.main.centerOn({cx}, {D6 - 72}); }})()")
        b.advance(0.5, draw=False)
        img = walk.snap(b)
        v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
    finally:
        b.close()
    box = (int(cx - 160), D6 - 150, int(cx + 160), D6 + 4)
    shot = img.crop((int(box[0] - v[0]), int(box[1] - v[1]), int(box[2] - v[0]), int(box[3] - v[1])))
    Z = 3
    big = shot.resize((shot.width * Z, shot.height * Z), Image.NEAREST)
    d = ImageDraw.Draw(big)
    for o, col in zip(pair, ((255, 220, 0), (0, 255, 255))):
        x0, y0 = (o["x"] - box[0]) * Z, (o["y"] - box[1]) * Z
        d.rectangle([x0, y0, x0 + o["w"] * Z, y0 + o["h"] * Z], outline=col, width=2)
        d.text((x0 + 4, y0 + 4), C.name_of(o), fill=col)
    big.save(OUT / "theatre-overlap.png")
    print([(C.name_of(o), o["x"], o["y"], o["w"], o["h"], o["d"]) for o in pair])


if __name__ == "__main__":
    main()
