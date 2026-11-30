"""Her shock (46's new gag; approved 2026-11-30, assets/source/her/shock/README.md) for the mishaps sheet: `clip/` the
approved clip from its first stiff frame (raw-a 1 to 16), the trembling frames (raw-a 2 to 13) every other one her
picture in two electric blues by its lightness with a 1 px yellow halo (the preview's flicker: lightened she read as a
ghost on the pale wall); `dazed/` her dizzy loop with the frizzed hair (dazed-raw 0 to 7). On her sheet's 84 px canvas.
    python assets/source/her-mishaps/shock/make.py"""
import shutil
from pathlib import Path
from PIL import Image

H = Path(__file__).parent
SRC = H.parent.parent / "her" / "shock"


def flash(im):
    out = Image.new("RGBA", im.size)
    p, q = im.load(), out.load()
    lo, hi = (22, 28, 92), (110, 214, 255)
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = p[x, y]
            if a:
                l = min(1, (0.3 * r + 0.59 * g + 0.11 * b) / 200)
                q[x, y] = tuple(round(lo[i] + (hi[i] - lo[i]) * l) for i in range(3)) + (255,)
            elif any(0 <= x + dx < im.width and 0 <= y + dy < im.height and p[x + dx, y + dy][3]
                     for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                q[x, y] = (255, 240, 120, 255)
    return out


for d in ("clip", "dazed"):
    if (H / d).exists():
        shutil.rmtree(H / d)
    (H / d).mkdir()
for k, i in enumerate(range(1, 17)):
    im = Image.open(SRC / f"raw-a/{i}.png").convert("RGBA")
    if 2 <= i <= 13 and i % 2 == 1:
        im = flash(im)
    im.save(H / "clip" / f"{k}.png")
for i in range(8):
    shutil.copy(SRC / f"dazed-raw/{i}.png", H / "dazed" / f"{i}.png")
print("clip 16, dazed 8")
