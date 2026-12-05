"""The lighting booth at the balcony's aft end as built (2026-12-05): the game's full view at the balcony's aft end and at
its forward end, the booth from its door; walked in it with real keys to its aft end and back, a hop on the catwalk, a
tangerine thrown there (none falls through the floor over the stage), the engraving's E.

    python docs/part-11-round-3/deck7/r91_booth.py
Into docs/part-11-round-3/deck7/r91-booth.png (the full views, 1x).
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image, ImageDraw  # noqa: E402

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import D7, exact_x as X  # noqa: E402

OUT = Path(__file__).resolve().parent
S = "window.__ship"


def pos(b):
    return b.eval(f"[Math.round({S}.player.x), Math.round({S}.player.body.bottom), {S}.route, {S}.mode]")


def main():
    b = pt.Browser(stepped=True)
    views = []
    try:
        b.open("?reset&play&cards=all&tangerines=infinite", start=None)
        pt.wait(1.0)
        b.eval(f"{S}.spawnAt({{x: {X(239.2)}, y: {D7}, route: 'inside'}})")
        pt.wait(1.5)
        views.append(("The balcony's aft end, she at 239.2 m", walk.snap(b)))
        booth = b.eval(f"(r => ({{ x0: r.x0, door: r.doors[0].outX }}))({S}.world.data.rooms.find(r => r.id === 'lighting'))")
        b.teleport(booth["door"], D7)
        pt.wait(0.3)
        b.tap("e")
        pt.wait(1.2)
        print("in:", pos(b))
        views.append(("In the booth, by its door", walk.snap(b)))
        b.key("right", True)
        far = None
        for _ in range(60):
            pt.wait(0.1)
            p = pos(b)
            if far and abs(p[0] - far[0]) < 1:
                break
            far = p
        b.key("right", False)
        pt.wait(0.3)
        print("aft end:", pos(b), "room end px", booth["x0"] + 480)
        views.append(("In the booth, walked to its aft end", walk.snap(b)))
        b.tap("space")
        pt.wait(1.2)
        print("after a hop:", pos(b))
        b.key("left", True)
        pt.wait(0.4)
        b.key("left", False)
        b.tap("f")
        pt.wait(2.5)
        loose = b.eval(f"{S}.loose.all.map(t => [Math.round(t.x ?? t.sprite?.x ?? t.img?.x), Math.round(t.y ?? t.sprite?.y ?? t.img?.y), t.state ?? t.mode ?? 0])")
        print("thrown tangerine:", loose, "floor", D7)
        b.teleport(booth["x0"] + 459, D7, "lighting")
        b.tap("e")
        pt.wait(0.9)
        print("engraving:", b.state()["mode"])
        b.tap("e")
        pt.wait(0.6)
        b.close()
        b = pt.Browser(stepped=True)
        b.open("?reset&play", start=None)
        pt.wait(1.0)
        b.eval(f"{S}.spawnAt({{x: {X(209.0)}, y: {D7}, route: 'inside'}})")
        pt.wait(1.5)
        views.append(("The balcony's forward end, she at 209 m", walk.snap(b)))
        print("errors:", b.eval("window.__errors || []"))
    finally:
        b.close()
    w, h = views[0][1].size
    sheet = Image.new("RGB", (w * 2 + 6, (h + 14) * 2), (255, 255, 255))
    d = ImageDraw.Draw(sheet)
    for n, (label, im) in enumerate(views):
        x, y = (n % 2) * (w + 6), (n // 2) * (h + 14)
        sheet.paste(im, (x, y + 14))
        d.text((x + 2, y + 1), label, fill=(0, 0, 0))
    sheet.save(OUT / "r91-booth.png")


if __name__ == "__main__":
    main()
