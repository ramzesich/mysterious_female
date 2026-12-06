"""Row 93's stage tech on his ladder in place (2026-12-06): the balcony from the renderer (the two seats cleared, AK), she
out of sight; over it the composed still (assets/source/people/stagetech-raw/ladder/compose.py: the ladder, the lamp, the
man, washed as nothing yet), the ladder and the man centred as one on the middle seat's drawn middle (11373), the lamp's
plate flush under the ceiling (D7 - 128); her standing frame beside them for scale (her sheet's first cell) at 225.5 m.
Into docs/part-11-round-3/deck7/r93-still.png.

    python docs/part-11-round-3/deck7/r93_still.py"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image, ImageDraw  # noqa: E402

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import D7, exact_x as X  # noqa: E402

OUT = Path(__file__).resolve().parent
SRC = ROOT / "assets/source/people/stagetech-raw/ladder"
S = "window.__ship"
SEAT_MID = 11373
BOX = (SEAT_MID - 120, D7 - 150, SEAT_MID + 120, D7 + 4)


def main():
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play", start=None)
        b.wait(1.0)
        b.eval(f"{S}.spawnAt({{x: {X(222.0)}, y: {D7}, route: 'inside'}})")
        b.wait(1.0)
        b.eval(f"{S}.player.setAlpha(0)")
        b.eval(f"(() => {{ const s = {S}; s.cameras.main.stopFollow(); s.cameras.main.centerOn({SEAT_MID}, {D7 - 72}); }})()")
        b.advance(0.3, draw=False)
        img = walk.snap(b)
        v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
        print("errors:", b.eval("window.__errors || []"))
    finally:
        b.close()
    shot = img.crop((int(BOX[0] - v[0]), int(BOX[1] - v[1]), int(BOX[2] - v[0]), int(BOX[3] - v[1]))).convert("RGBA")
    parts = [Image.open(SRC / f"{n}.png").convert("RGBA") for n in ("ladder", "lamp", "man")]
    union = parts[0].getbbox()
    mb = parts[2].getbbox()
    mid = (min(union[0], mb[0]) + max(union[2], mb[2])) // 2
    ox, oy = SEAT_MID - mid - BOX[0], (D7 - 136) - BOX[1]    # the still's row 135 is the floor's row D7 - 1
    for p in parts:
        shot.alpha_composite(p, (ox, oy))
    her = Image.open(ROOT / "assets/sprites/her.png").convert("RGBA").crop((0, 0, 84, 84))
    shot.alpha_composite(her, (int(X(225.5)) - 42 - BOX[0], D7 - 84 + 1 - BOX[1]))
    print("lamp middle", ox + BOX[0] + (parts[1].getbbox()[0] + parts[1].getbbox()[2]) // 2)
    Z = 3
    shot.convert("RGB").resize((shot.width * Z, shot.height * Z), Image.NEAREST).save(OUT / "r93-still.png")


if __name__ == "__main__":
    main()
