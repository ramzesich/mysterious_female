"""Run from the repo: python assets/source/things/gull-bell/owl.py

The gull with Bumbot's owl toy (bumbot_3, in the collar bell's place since 2026-12-02): the game's own gull frames at
their built size (`plain-*.png`, cut from the things atlas) with the owl's close-up shrunk by majority to 10 px tall
(the user's size of three) hanging by its left ear from the beak where the collar's ring hung (`old-bell-*.png`), drawn
over the bird, the beak's own pixels over the ear. Writes `../gull-bell-<frame>.png` and prints, for
`src/world/movers.js`, the owl's middle (BELL_AT) and its glint's place, at its bottom, 2 px right (COLLAR_AT)."""
import sys
from pathlib import Path
from PIL import Image
sys.path.insert(0, "tools")
from build_things import majority_shrink
HERE = Path(__file__).parent
owl = Image.open("assets/source/closeups/bell.png").convert("RGBA")
H = 10
small = majority_shrink(owl, round(owl.width * H / owl.height), H)
ear = next(x for x in range(small.width) if small.getpixel((x, 0))[3])
# the beak's tip in each frame: the pixel over the collar ring's top (measured on old-bell-*.png)
TIP = {"perched": (19, 2), "up": (28, 17), "down": (27, 6)}
BEAK = lambda p: p[3] and p[0] > 170 and p[2] < 120
for k, (tx, ty) in TIP.items():
    g = Image.open(HERE / f"plain-{k}.png").convert("RGBA")
    ox, oy = tx - ear, ty
    out = Image.new("RGBA", (max(g.width, ox + small.width), max(g.height, oy + H)), (0, 0, 0, 0))
    out.alpha_composite(g)
    out.alpha_composite(small, (ox, oy))
    for y in range(g.height):
        for x in range(g.width):
            if BEAK(g.getpixel((x, y))) and abs(x - tx) <= 3 and abs(y - ty) <= 1:
                out.putpixel((x, y), g.getpixel((x, y)))
    out.save(HERE.parent / f"gull-bell-{k}.png")
    print(k, out.size, "BELL_AT", [ox + small.width / 2, oy + H / 2], "COLLAR_AT", [ox + small.width + 2 - 1, oy + H - 1])
