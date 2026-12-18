"""Deck 11's forward handrail dressed for the wedding (the stairs' blockers, 8, the user's 8C, 2026-12-18): the Chapel's white
bow (`pew-bow`, the ship's atlas) tied at the rail's posts over the flight's steps 3, 6 and 9, and a white ribbon hung from bow to
bow, its line drawn by rule (3 px: two of white, a shade under them). None to the post at the foot: it would cross the PRIVATE
EVENT card. Writes assets/ship/wedding-rail.png and prints where it stands from the flight's foot (`prop_wedding_rail`,
tools/population.py). Run after tools/build_ship_art.py if the bow changes."""
import json
from pathlib import Path

from PIL import Image

SHIP = Path(__file__).resolve().parents[4] / "ship"
f = json.loads((SHIP / "ship.json").read_text(encoding="utf8"))["frames"]["pew-bow"]["frame"]
bow = Image.open(SHIP / "ship.png").convert("RGBA").crop((f["x"], f["y"], f["x"] + f["w"], f["y"] + f["h"]))
POSTS = [(-33, -50), (-66, -77), (-99, -104)]       # the rail's middle at each post, px from the flight's foot (measured)
SAG = 9
L, U = -130, -136                                   # the canvas's corner from the foot
im = Image.new("RGBA", (130, 136))
for (x1, y1), (x0, y0) in zip(POSTS, POSTS[1:]):
    for x in range(x0, x1 + 1):
        t = (x - x0) / (x1 - x0)
        y = round(y0 + (y1 - y0) * t + SAG * 4 * t * (1 - t)) + 3
        for d, c in enumerate(((250, 250, 252), (232, 234, 240), (170, 172, 190))):
            im.putpixel((x - L, y + d - U), (*c, 255))
for x, y in POSTS:
    im.alpha_composite(bow, (x - 5 - L, y - 4 - U))
x0, y0, x1, y1 = im.getbbox()
x1 += (x1 - x0) % 2                                 # (an even width lands on whole px)
im.crop((x0, y0, x1, y1)).save(SHIP / "wedding-rail.png")
print("size", x1 - x0, y1 - y0, "| middle from the foot", (x0 + x1) // 2 + L, "| px up", -(y1 + U))
