"""Her distance from the trolley, measured in the picture: as in the first preview (its own trolley, from the clip as made) and
now, the same eight frames of her push (r21-distance.png, 5x): px from the trolley's far post to her shirt, her hand over it."""
import math
from PIL import Image, ImageDraw
import r18_scene as r
PAIR = [r.at(f"assets/source/people/steward-raw/pair/tugwalk/{k}.png") for k in range(8)]
POST = 36                         # (the far post's outer column from the rail's first)
def first(k, j):                  # the first preview: the pair's frame at cart - 57, her middle at cart + 29
    im = Image.new("RGBA", (110, 90), (236, 226, 204, 255)); c = 50
    im.alpha_composite(PAIR[k], (0, 4), (57 - c, 0)); im.alpha_composite(r.her("push", j), (c + 29 - 42, 1)); return im
def now(k, j):
    im = Image.new("RGBA", (110, 90), (236, 226, 204, 255)); c = 50
    im.alpha_composite(r.troll, (c - 21, 84 - r.troll.height)); im.alpha_composite(r.tugwalk[k], (0, 4), (56 - c, 0)); im.alpha_composite(r.her("push", j), (c + r.HER - 42, 1)); return im
def rail(im):
    for x in range(20, 60):
        if all(im.getpixel((x + d, 31))[:3] in ((155, 171, 178), (128, 139, 147)) for d in range(0, 8)): return x
s = Image.new("RGB", (8 * 58, 2 * 92), (20, 20, 28)); out = {}
for row, f in enumerate((first, now)):
    for i in range(8):
        im = f(i, i); s.paste(im.crop((50, 0, 106, 90)).convert("RGB"), (i * 58, row * 92))
        h = r.her("push", i).getbbox(); at = 29 if f is first else r.HER
        out.setdefault(f.__name__, []).append((50 + at - 42) - (rail(im) or 0))
print({k: v for k, v in out.items()}, "(her cell's left edge from the trolley's rail, px)")
s.resize((s.width * 4, s.height * 4), Image.NEAREST).save(r.HERE / "r21-distance.png")
