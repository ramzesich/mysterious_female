"""The far hand's few pinkish pixels over her near one, out of her crouch (the user, 2026-12-07: "Clean up the pinkish pixels
above her hand"): `raw/` (as generated) to `mended/`, which `tools/build_sprites.py` builds from. Her forearm's own outline
is closed where they were."""
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
# Each frame's row of the far hand's top, in the raw picture; px (column, rows down): None is empty, "ink" her outline.
TOPS = {0: 47, 1: 51, 2: 56}
FIX = {(58, 0): None, (59, 0): None, (56, 1): "ink", (57, 1): None, (58, 1): None, (59, 1): None, (60, 1): None,
       (57, 2): "ink", (58, 2): "ink"}

for k, top in TOPS.items():
    im = Image.open(HERE / f"raw/{k}.png").convert("RGBA")
    for (x, d), v in FIX.items(): im.putpixel((x, top + d), (2, 1, 5, 255) if v else (0, 0, 0, 0))
    (HERE / "mended").mkdir(exist_ok=True)
    im.save(HERE / f"mended/{k}.png")
