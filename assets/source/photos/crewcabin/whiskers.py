"""The crew cabin's picture as E shows it (`assets/ship/photos/pic_crewcabin.png`): try 6, `c1-proflash.png`, with the
whiskers it lost on our left of his muzzle drawn back by pixels (the user's C of two, 2026-12-09: "He lost half of his
whiskers"): three lines from his muzzle fanning left across his cheek and on over the wall, as the photo has them; on his
fur in the right side's own whisker brown, over the wall a grey a little darker than it. Run from the repo's root."""
from pathlib import Path
from PIL import Image

HERE = Path(__file__).parent
FUR, WALL = (0x48, 0x3b, 0x37), (0xa4, 0xa6, 0xab)
LINES = [((42, 50), (34, 48)), ((42, 51), (33, 50)), ((41, 52), (34, 53))]


def pts(a, b):
    (x0, y0), (x1, y1) = a, b
    n = max(abs(x1 - x0), abs(y1 - y0))
    return [(round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n)) for i in range(n + 1)]


src = Image.open(HERE / "c1-proflash.png").convert("RGB")
out = src.copy()
for a, b in LINES:
    for p in pts(a, b):
        r, g, bl = src.getpixel(p)
        out.putpixel(p, FUR if (0.3 * r + 0.59 * g + 0.11 * bl) / 255 < 0.35 else WALL)
# A stray cherry-red pixel over the bowl, on the wall's grey (the user, 2026-12-11): the grey beside it.
out.putpixel((29, 48), src.getpixel((30, 48)))
out.save(HERE.parents[2] / "ship" / "photos" / "pic_crewcabin.png")
print("wrote assets/ship/photos/pic_crewcabin.png", out.size)
