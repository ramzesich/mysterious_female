"""Rows 85 and 86, the sleepwalker's pictures (the user's choices, 2026-12-03 to 05; assets/source/people/sleepwalker-raw/
README.md, assets/source/ship/redeco/sleeper6/README.md):
  assets/ship/rooms/sleeper6.png   his cabin (the approved redraw, `mend.py`), its door drawn ajar toward us (29 degrees)
  assets/ship/sleeper/lie.png      his lying down on his bed, try 1 cleaned (`clips/rlie-1-fix/`, frame 9 the generator's
                                   smeared in-between left out), 160 x 96 a frame, in the room's px: x from the room's left,
                                   the frame's top 104 px over the floor
  assets/ship/sleeper/cdoor.png    the cabin's door turned toward us at `ANGLES` (29 x 88 a frame, its top G px over the door's)
  assets/ship/sleeper/corr.png     the corridor's door (the game's `door-cabin-ajar`) turned into the cabin at `ANGLES`, 34 x 74
  assets/ship/sleeper/leaf.png     the same, its leaf alone (drawn over him until he is out of the doorway)
  assets/ship/sleeper/clock.png    the alarm clock "f" (14 x 14), for his nightstand
  assets/ship/sleeper/pillows.png  the two pillows by his door, try 1 (/_), washed 35% toward the corridor's wall as the guest
                                   cabin corridors' props are
Run after tools/build_ship_art.py (the doors come from its atlas).
"""
import json
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SW = ROOT / "assets/source/people/sleepwalker-raw"
sys.path.insert(0, str(SW / "door"))
import door_rule as DR  # noqa: E402

OUT = ROOT / "assets/ship/sleeper"
ANGLES = [29, 41, 52, 62, 70]
LIE = [1, 2, 3, 4, 5, 6, 7, 8, 10, 11, 12]
CORRIDOR_WALL = (0xec, 0xe3, 0xcf)
WASH = 0.35


def strip(frames):
    w, h = frames[0].size
    out = Image.new("RGBA", (w * len(frames), h))
    for k, f in enumerate(frames):
        out.alpha_composite(f, (k * w, 0))
    return out


def trim(p):
    im = Image.open(p).convert("RGBA")
    return im.crop(im.getbbox())


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    room = Image.open(ROOT / "assets/source/ship/redeco/sleeper6/sleeper6-s5m.png").convert("RGBA")
    cab = room.copy()
    cab.alpha_composite(DR.cabin(29, room), (167, 48 - DR.G))
    cab.save(ROOT / "assets/ship/rooms/sleeper6.png")
    strip([Image.open(SW / "clips/rlie-1-fix" / f"{i}.png").convert("RGBA") for i in LIE]).save(OUT / "lie.png")
    strip([DR.cabin(a, room) for a in ANGLES]).save(OUT / "cdoor.png")
    corr = [DR.corridor(a) for a in ANGLES]
    strip(corr).save(OUT / "corr.png")
    leaves = []
    for c in corr:
        leaf = Image.new("RGBA", c.size)
        src, dst = c.load(), leaf.load()
        for y in range(5, 74):
            for x in range(5, 29):
                p = src[x, y]
                if p[3] and p[:3] != DR.LIGHT[:3]:
                    dst[x, y] = p
        leaves.append(leaf)
    strip(leaves).save(OUT / "leaf.png")
    trim(ROOT / "assets/source/things/tries/alarm-clock/f16.png").save(OUT / "clock.png")
    p = trim(ROOT / "assets/source/things/tries/pillows-ajar/p1.png")
    px = p.load()
    for y in range(p.height):
        for x in range(p.width):
            r, g, b, a = px[x, y]
            if a:
                px[x, y] = tuple(round(c * (1 - WASH) + w * WASH) for c, w in zip((r, g, b), CORRIDOR_WALL)) + (a,)
    p.save(OUT / "pillows.png")
    meta = {"angles": ANGLES, "lie": [160, 96, len(LIE)], "cdoor": [29, 76 + 2 * DR.G], "corr": [34, 74],
            "clock": list(Image.open(OUT / "clock.png").size), "pillows": list(p.size), "g": DR.G}
    (OUT / "sleeper.json").write_text(json.dumps(meta), encoding="utf8")
    print(meta)


if __name__ == "__main__":
    main()
