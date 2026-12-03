"""Row L10, a checkpoint on deck 6 at the Internet Cafe's aft wall (about 73 m), explained (2026-12-03): the game's
full view today from the renderer snapshot, she standing aft of the cafe, the plan's 73 m marked by a red tick.

    python docs/part-11-round-3/deck6/l10_still.py
Into docs/part-11-round-3/deck6/l10-still.png (2x) and l10-still-close.png (4x).
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image, ImageDraw  # noqa: E402

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import D6, exact_x, wait  # noqa: E402

OUT = Path(__file__).resolve().parent
S = "window.__ship"


def main():
    x = exact_x(73)
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play&did=bb1,lunch,bb_lift", start=None)
        wait(1.0)
        b.eval(f"{S}.spawnAt({{x: {x + 110}, y: {D6}, route: 'inside'}}); {S}.scareContact = () => false")
        wait(1.5)
        b.eval(f"{S}.tweens.killTweensOf({S}.player); {S}.player.setVelocityX(0); {S}.player.setFlipX(true)")
        b.eval(f"{S}.cameras.main.stopFollow(); {S}.cameras.main.centerOn({x - 20}, {D6 - 60})")
        wait(0.3)
        b.advance(1 / 60, draw=True)
        b.advance(1 / 60, draw=True)
        v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
        img = walk.snap(b).convert("RGB")
        print("x", x, "view", v, "errors:", b.eval("window.__errors || []"))
    finally:
        b.close()
    sx, fy = x - v[0], D6 - v[1]
    d = ImageDraw.Draw(img)
    d.line([(sx, fy + 2), (sx, fy + 6)], fill=(255, 0, 0))
    img.resize((img.width * 2, img.height * 2), Image.NEAREST).save(OUT / "l10-still.png")
    box = (int(sx - 200), int(fy - 100), int(sx + 140), int(fy + 8))
    c = img.crop(box)
    c.resize((c.width * 4, c.height * 4), Image.NEAREST).save(OUT / "l10-still-close.png")


if __name__ == "__main__":
    main()
