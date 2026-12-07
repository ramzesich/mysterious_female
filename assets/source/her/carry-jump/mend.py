"""The far hand's few pinkish pixels over her near one, out of her hop with a load (the user, 2026-12-07, as in her crouch and
her walk: `../carry-crouch/mend.py`): `raw3/` to `mended/`, which `tools/build_sprites.py` builds from. Her forearm's own
outline is closed where they were; a pink pixel on her tie is the tie's."""
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
EMPTY, INK = (0, 0, 0, 0), (2, 1, 5, 255)
# Per frame: px by what each becomes (a place: the colour there).
FIX = {
    0: {EMPTY: [(50, 39), (51, 39), (52, 39), (51, 40), (52, 40), (53, 40)], INK: [(50, 41), (51, 41)], "tie": [(48, 38), (47, 37)]},
    1: {EMPTY: [(52, 30), (53, 30), (52, 31), (53, 31), (54, 31)], INK: [(51, 32), (52, 32)]},
    2: {EMPTY: [(52, 32), (53, 32), (54, 32), (52, 33), (53, 33), (54, 33), (55, 33)], INK: [(51, 33), (52, 34), (53, 34)]},
}

(HERE / "mended").mkdir(exist_ok=True)
for k, fix in FIX.items():
    im = Image.open(HERE / f"raw3/{k}.png").convert("RGBA")
    for to, px in fix.items():
        if to == "tie": im.putpixel(px[0], im.getpixel(px[1]))
        else:
            for p in px: im.putpixel(p, to)
    im.save(HERE / f"mended/{k}.png")
