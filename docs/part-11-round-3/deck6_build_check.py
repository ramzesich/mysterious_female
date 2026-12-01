"""Deck 6's Windjammer as built, checked against the user's take (docs/part-11-round-3/deck6/editor-take.png, the same
camera): the built shot, and the pixels that differ from the take (the guitarist and the barmaid move between the two:
their clips are on their own clocks). Then her two meetings: run into the blast (31, her `blast`, its seat against the
floor) and onto the cable (30); hops over him and the cable, both ways; a tangerine thrown at him.

    python docs/part-11-round-3/deck6_build_check.py [shot] [hits] [hops]
Into docs/part-11-round-3/deck6/built-*.png.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image, ImageChops  # noqa: E402

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import D6, wait  # noqa: E402

OUT = Path(__file__).resolve().parent / "deck6"
S, W = "window.__ship", "window.__ship.world"


def shot(b):
    b.eval(f"(() => {{ const s = {S}, c = s.cameras.main; s.viewOverride = 6; c.stopFollow(); c.centerOn({142.6 * 48 + 480}, {D6 - 70}); s.player.setAlpha(0); }})()")
    wait(1.5)
    img = walk.snap(b)
    img.save(OUT / "built-windjammer.png")
    take = Image.open(OUT / "editor-take.png").convert("RGB")
    diff = ImageChops.difference(take, img).convert("L").point(lambda v: 255 if v > 8 else 0)
    red = img.copy()
    red.paste((255, 0, 0), mask=diff)
    sheet = Image.new("RGB", (img.width, img.height * 3 + 8), (20, 20, 28))
    for i, im in enumerate((take, img, red)):
        sheet.paste(im, (0, i * (img.height + 4)))
    sheet.resize((sheet.width * 2, sheet.height * 2), Image.NEAREST).save(OUT / "built-vs-take.png")
    print("differing px:", sum(1 for v in diff.get_flattened_data() if v))


def hits(b):
    bl = f"{W}.movers.find(m => m.def && m.def.id === 'haz_blast_6')"
    d = b.eval(f"(m => [m.def.z0, m.def.z1, m.def.trip, m.def.x])({bl})")
    print("blast zone px", d[0], d[1], "trip", d[2], "him", d[3])
    # 1. the blast: she stands in its zone as it bursts
    b.eval(f"{S}.player.setAlpha(1); {S}.cameras.main.startFollow({S}.player); {S}.viewOverride = null")
    b.eval(f"{S}.lastMishap = null; {S}.spawnAt({{x: {d[0] + 40}, y: {D6}, route: 'inside'}})")
    wait(0.5)
    b.eval(f"(m => {{ m.def.offset = -(({S}.time.now / 1000) % m.def.period) + (m.def.period - m.def.burst - 0.05); }})({bl})")
    frames = []
    for i in range(36):
        b.advance(0.1, draw=True)
        cam = b.eval(f"[{S}.cameras.main.worldView.x, {S}.cameras.main.worldView.y]")
        frames.append((walk.snap(b), cam))
    print("blast hit:", pt.her(b)["hit"])
    # (Close: 120 x 90 game px round where she stood, every other tenth of a second, 3x.)
    cx, cy = d[0] + 40, D6 - 40
    tiles = []
    for img, cam in frames[::2]:
        x, y = int(cx - cam[0]), int(cy - cam[1])
        tiles.append(img.crop((x - 70, y - 50, x + 50, y + 40)).resize((360, 270), Image.NEAREST))
    strip = Image.new("RGB", (360 * 6, 270 * 3), (20, 20, 28))
    for k, t in enumerate(tiles[:18]):
        strip.paste(t, ((k % 6) * 360, (k // 6) * 270))
    strip.save(OUT / "built-blast.png")
    wait(3)
    # 2. the cable: she runs aft onto its floor run
    b.eval(f"(m => {{ m.def.offset = 0; m.hitAt = 0; }})({bl})")
    b.wait_for(f"{S}.mode === 'play'", timeout=20)
    b.eval(f"{S}.lastMishap = null; {S}.spawnAt({{x: {d[2][1] + 70}, y: {D6}, route: 'inside'}})")
    wait(0.4)
    b.key("left", True)
    for _ in range(90):
        b.advance(1 / 60)
        if pt.her(b)["hit"]:
            break
    b.key("left", False)
    print("cable run onto from aft:", pt.her(b)["hit"], "at", pt.her(b)["m"])


def hops(b):
    x = b.eval(f"{W}.people.byId['haz_guitar_6_1'].sprite.x")
    bl = f"{W}.movers.find(m => m.def && m.def.id === 'haz_blast_6')"
    b.eval(f"(m => {{ m.phase = () => ['play', 0]; }})({bl})")         # (the blast held off: the hops alone)
    walk.sweep(b, 6, (x - 480) / 48, lo=28, hi=92, step=8)


def main():
    what = sys.argv[1:] or ["shot", "hits", "hops"]
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play&did=bb1,lunch,bb_lift", start=None)
        wait(1.0)
        b.eval(f"{S}.spawnAt({{x: {143.0 * 48 + 480}, y: {D6}, route: 'inside'}})")
        wait(1.0)
        if "shot" in what:
            shot(b)
        if "hits" in what:
            hits(b)
        if "hops" in what:
            hops(b)
        print(b.errors[-3:])
    finally:
        b.close()


if __name__ == "__main__":
    main()
