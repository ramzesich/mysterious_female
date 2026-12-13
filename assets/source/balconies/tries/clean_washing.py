"""The washing lines' laundry (the user, 2026-12-10: "each line having different laundry"): six inpaints of washing-1.png
(the approved line), only the clothes under the line and between the poles redrawn (inpaint_image_pro_flash, mask
x 12 y 16 w 86 h 28, 6 generations each; jobs in README-washing.md beside it). The generator thickened a pole in some: the
pole's ochre in the two columns inside each pole, under the pegs' rows, is cleared here (washing-v<n>.png -> washing-v<n>-clean.png)."""
from pathlib import Path
from PIL import Image

HERE = Path(__file__).parent
INSIDE = (12, 13, 96, 97)       # the columns next to the poles (10-11, 98-99), inside the mask
PEGS = 19                       # rows from here down are under the line (row 18)


def ochre(p):
    return p[3] > 0 and p[0] > 110 and p[2] < 90 and p[0] - p[2] > 60


LINE = 18                       # the line's row: kept as the approved picture has it next to the poles
base = Image.open(HERE / "washing-1.png").convert("RGBA").load()
# (v8, deck 10's at 99.4 m, 2026-12-13: the generator left the line itself out; its own grey goes back all along its row, behind
# whatever hangs there. v7's towel came see-through: not used.)
for i in (1, 2, 3, 4, 5, 6, 8):
    im = Image.open(HERE / f"washing-v{i}.png").convert("RGBA")
    px = im.load()
    n = 0
    for x in INSIDE:
        # (the column right against a pole from the pole's top: a peg is never there)
        for y in range(16 if x in (12, 97) else PEGS, 44):
            if ochre(px[x, y]):
                px[x, y] = (0, 0, 0, 0)
                n += 1
    for x in INSIDE:
        px[x, LINE] = base[x, LINE]
    if i == 8:
        for x in range(12, 98):
            if px[x, LINE][3] == 0:
                px[x, LINE] = base[12, LINE]
    im.save(HERE / f"washing-v{i}-clean.png")
    print(i, "cleared", n)
