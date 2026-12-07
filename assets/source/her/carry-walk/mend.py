"""The far hand's few pinkish pixels over her near one, out of her walk and her stand with a load (the user, 2026-12-07, as in
her crouch: `../carry-crouch/mend.py`): the frames here (as generated) to `mended/`, which `tools/build_sprites.py` builds
from. Her forearm's own outline is closed where they were."""
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
# Each frame's row of the far hand's top; px (column, rows down): None is empty, "ink" her outline.
TOPS = [44, 44, 43, 43, 44, 44, 43, 43]
FIX = {(58, 0): None, (59, 0): None, (56, 1): "ink", (57, 1): None, (58, 1): None, (59, 1): None, (60, 1): None,
       (57, 2): "ink", (58, 2): "ink"}

(HERE / "mended").mkdir(exist_ok=True)
for k, top in enumerate(TOPS):
    im = Image.open(HERE / f"{k}.png").convert("RGBA")
    for (x, d), v in FIX.items(): im.putpixel((x, top + d), (2, 1, 5, 255) if v else (0, 0, 0, 0))
    im.save(HERE / f"mended/{k}.png")
