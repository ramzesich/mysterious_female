"""10F's gag over the game's own picture of the bedmaker's doorway (deck 10, 163.6 m), for the user: she stands under
the arch (the loop's frames 9 to 11, the sheet in front of her), the sheet starts to fall on her (the loop's frame 12
with her own standing frame), the drape (1 to 7), the gag to its frame `END` (she is still under the sheet), held,
then her checkpoint. A GIF and a sheet of its frames.

    python assets/source/people/bedmaker-raw/sheet/gag/preview.py <snapshot.png> <out dir> [P]
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[5]
LOOP = HERE.parent / "clips" / "shake"
X = lambda m: int(240 + 48 * (m - 162.5))
FLOOR = 195
CELL_LEFT, CELL_TOP = X(163.6) - 40, FLOOR - 80 + 2
LOX, LOY = CELL_LEFT - 120, CELL_TOP - 20
GOX, GOY = LOX - 64, LOY

m = json.loads((ROOT / "assets/sprites/her.json").read_text(encoding="utf8"))
SH = Image.open(ROOT / "assets/sprites/her.png").convert("RGBA")
C, COLS = m["cell"], m["cols"]
cell = lambda n: SH.crop(((n % COLS) * C, (n // COLS) * C, (n % COLS) * C + C, (n // COLS) * C + C))
STAND = m["frames"]["stand"]
STAND = cell(STAND if isinstance(STAND, int) else STAND[0])
from gag_cut import PLACES   # noqa: E402

if __name__ == "__main__":
    bg = Image.open(sys.argv[1]).convert("RGBA")
    out = Path(sys.argv[2])
    P = int(sys.argv[3]) if len(sys.argv) > 3 else 136
    END = PLACES[P][1]
    hx, hy = GOX + P - 42, GOY + 100 - 84
    seq, labels, durs = [], [], []

    def add(im, label, ms):
        seq.append(im); labels.append(label); durs.append(ms)

    for i in (8, 9, 10, 11):
        im = bg.copy(); im.alpha_composite(STAND, (hx, hy)); im.alpha_composite(Image.open(LOOP / f"{i}.png"), (LOX, LOY))
        add(im, f"loop {i}", 120)
    im = bg.copy(); im.alpha_composite(STAND, (hx, hy)); im.alpha_composite(Image.open(LOOP / "12.png"), (LOX, LOY))
    add(im, "loop 12: falls", 120)
    for i in range(1, 8):
        im = bg.copy(); im.alpha_composite(Image.open(HERE / "clips" / f"drape-{P}" / f"{i}.png"), (GOX, GOY)); add(im, f"drape {i}", 90)
    # (The gag ends while she is still under the sheet, the user, 2026-12-12: "why does she sit down after it? Make her
    # respawn at the end of the sheet-wearing phase": its last frame held, then her checkpoint.)
    for i in range(END + 1):
        im = bg.copy(); im.alpha_composite(Image.open(HERE / "clips" / f"gag-{P}" / f"{i}.png"), (GOX, GOY))
        add(im, f"gag {i}", 110 if i < END else 600)
    im = Image.new("RGBA", bg.size, (0, 0, 0, 255)); add(im, "to her lamp", 500)
    crops = [f.crop((X(158.4), 80, X(165.0), 205)).convert("RGB") for f in seq]
    big = [f.resize((f.width * 3, f.height * 3), Image.NEAREST) for f in crops]
    pal = big[20].quantize(colors=255)
    big[0].quantize(palette=pal).save(out / f"10F-gag-{P}.gif", save_all=True, append_images=[b.quantize(palette=pal) for b in big[1:]],
                                      duration=durs, loop=0)
    w, h = crops[0].size
    cols = 8
    sheet = Image.new("RGB", (cols * (w + 2), ((len(crops) + cols - 1) // cols) * (h + 2)))
    dr = ImageDraw.Draw(sheet)
    for i, (f, l) in enumerate(zip(crops, labels)):
        x, y = (i % cols) * (w + 2), (i // cols) * (h + 2)
        sheet.paste(f, (x, y)); dr.text((x + 2, y + 2), l, fill=(200, 0, 0))
    sheet.resize((sheet.width * 2, sheet.height * 2), Image.NEAREST).save(out / f"10F-gag-{P}-frames.png")
    print("wrote", out / f"10F-gag-{P}.gif", len(seq), "frames")
