"""Row 86: his cabin's door open at any angle, by one rule from a shut door's own picture (the user: "The door in the
corridor should be slightly open, that yellow-line door that we already have"; "The door in the cabin view has to be
open in the same way (opposite direction)").
A leaf hinged on one side turned by `deg`: its free edge drawn at hinge + w cos(deg), and `g` sin(deg) px shorter at the
top and the bottom (turned away from us: into the cabin, seen from the corridor) or taller (toward us: the same door seen
from inside the cabin). Nearest pixel, column by column; the opening behind it lit (`LIGHT`, the game's ajar door's
yellow). Checked against the game's `door-cabin-ajar` (the corridor's: free edge 3 px in, 3 px shorter each end): 29
degrees, g 6.
"""
import json
import math
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
LIGHT = (251, 255, 134, 255)
G = 6


def piece(n):
    atlas = Image.open(ROOT / "assets/ship/ship.png").convert("RGBA")
    f = json.loads((ROOT / "assets/ship/ship.json").read_text(encoding="utf8"))["frames"][n]["frame"]
    return atlas.crop((f["x"], f["y"], f["x"] + f["w"], f["y"] + f["h"]))


def swing(leaf, deg, hinge, toward):
    """`leaf` (the shut leaf alone, w x h) turned `deg` about its `hinge` side ('left' or 'right'): a picture of the same
    size plus `G` px of room above and below for a leaf turned toward us; outside the leaf the opening's light."""
    w, h = leaf.size
    t = math.radians(deg)
    span = max(1, round((w - 1) * math.cos(t)))
    grow = round(G * math.sin(t)) * (1 if toward else -1)
    pad = G if toward else 0
    out = Image.new("RGBA", (w, h + 2 * pad), (0, 0, 0, 0))
    for y in range(pad, pad + h):
        for x in range(w):
            out.putpixel((x, y), LIGHT)
    src = leaf.load()
    for k in range(span + 1):
        f = k / span                                  # 0 at the hinge, 1 at the free edge
        xo = k if hinge == "left" else w - 1 - k
        xs = round(f * (w - 1)) if hinge == "left" else w - 1 - round(f * (w - 1))
        top = pad - f * grow
        bot = pad + h - 1 + f * grow
        for yo in range(round(top), round(bot) + 1):
            ys = min(h - 1, max(0, round((yo - top) / max(1, bot - top) * (h - 1))))
            if 0 <= yo < out.height:
                out.putpixel((xo, yo), src[xs, ys])
    return out


if __name__ == "__main__":
    shut, ajar = piece("door-cabin"), piece("door-cabin-ajar")
    leaf = shut.crop((5, 5, 29, 73))                  # (the leaf inside its frame: x 5 to 28, rows 5 to 72)
    mine = shut.copy()
    mine.alpha_composite(swing(leaf, 29, "right", False), (5, 5))
    out = Image.new("RGBA", (3 * 34 * 6 + 12, 74 * 6), (255, 255, 255, 255))
    for k, im in enumerate((shut, ajar, mine)):
        out.paste(im.resize((204, 444), Image.NEAREST), (k * 210, 0))
    out.save(HERE / "rule-check.png")


def corridor(deg):
    """The corridor's door turned `deg` (29 or more) into the cabin: the game's own `door-cabin-ajar` (29 degrees) with its
    leaf turned further about its hinge (x 28) by the same rule; its frame as it is."""
    ajar = piece("door-cabin-ajar")
    if deg <= 29:
        return ajar
    a = ajar.load()
    out = ajar.copy()
    o = out.load()
    for y in range(5, 74):
        for x in range(5, 29):
            o[x, y] = LIGHT
    c = math.cos(math.radians(deg)) / math.cos(math.radians(29))
    shrink = G * (math.sin(math.radians(deg)) - math.sin(math.radians(29)))
    free = 8
    for x in range(5, 29):
        for y in range(5, 74):
            p = a[x, y]
            if p[:3] == LIGHT[:3] or not p[3]:
                continue
            f = (28 - x) / (28 - free)                        # 0 at the hinge, 1 at the free edge
            xn = round(28 - (28 - x) * c)
            yn = round(39 + (y - 39) * (1 - f * shrink / 34))
            if 5 <= xn <= 28 and 5 <= yn <= 73:
                o[xn, yn] = p
    return out


def cabin(deg, room):
    """The cabin's own door (the room's picture, x 167 to 195, rows 48 to 123) turned `deg` toward us about its hinge on
    the left; a picture 29 x (76 + 2 G), its top G px above the door's."""
    leaf = room.crop((167, 48, 196, 124))
    return swing(leaf, deg, "left", True)
