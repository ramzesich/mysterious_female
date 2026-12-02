"""Run from the repo: python assets/source/closeups/tries/flamingo/case.py

Bumbot's flamingo as it sits on the sushi chef's glass case (7; the user's option 3, 2026-12-02: on the tin's spot its
straight legs stuck out into the air): `hang-try-1.png`, edit_image_pro_flash of the user's close-up on a taller canvas
with its legs hanging down (job 193e2947-4187-4950-8cb4-a499bd8e48c0, 5 generations), shrunk by majority at the 16 px
flamingo's scale, its legs' creams a tone darker (the user). Writes `assets/source/things/sardine-case.png` and prints
how far the legs reach under the body (`hang` on `keep_sardines` in tools/population.py)."""
import sys
from PIL import Image
sys.path.insert(0, "tools")
from build_things import majority_shrink
HERE = "assets/source/closeups/tries/flamingo/"
DARKER = 0.82
h = Image.open(HERE + "hang-try-1.png").convert("RGBA"); h = h.crop(h.getbbox())
k = 16 / 77                                     # the 16 px flamingo's scale (its close-up is 77 px tall)
small = majority_shrink(h, round(h.width * k), round(h.height * k))
px = small.load()
pink = [y for y in range(small.height) for x in range(small.width) if px[x, y][3] and px[x, y][0] > 150 and px[x, y][1] < 140]
body = max(pink)
for y in range(body, small.height):
    for x in range(small.width):
        r, g, b, a = px[x, y]
        if a and r > 170 and g > 140:           # the legs' creams (not the body's pinks, not the outline)
            px[x, y] = (round(r * DARKER), round(g * DARKER), round(b * DARKER), a)
small.save("assets/source/things/sardine-case.png")
print("size", small.size, "hang", small.height - 1 - body)
