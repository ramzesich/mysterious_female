"""Row 83, the computer technician on a wheeled office chair in deck 6's Internet Cafe (65.6 to 70.9 m), explained (2026-12-03): the game's
full view today from the renderer snapshot, she standing aft of the cafe, his round's two ends (65.6 and 70.9 m) marked by red ticks.

    python docs/part-11-round-3/deck6/r83_still.py
Into docs/part-11-round-3/deck6/r83-still.png (2x) and r83-still-close.png (3x).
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
    x = exact_x(68.25)
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play&did=bb1,lunch,bb_lift", start=None)
        wait(1.0)
        b.eval(f"{S}.spawnAt({{x: {exact_x(74.5)}, y: {D6}, route: 'inside'}}); {S}.scareContact = () => false")
        wait(1.5)
        b.eval(f"{S}.tweens.killTweensOf({S}.player); {S}.player.setVelocityX(0); {S}.player.setFlipX(true)")
        b.eval(f"{S}.cameras.main.stopFollow(); {S}.cameras.main.centerOn({x + 40}, {D6 - 60})")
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
    for m in (65.6, 70.9):
        mx = exact_x(m) - v[0]
        d.line([(mx, fy + 2), (mx, fy + 6)], fill=(255, 0, 0))
    img.resize((img.width * 2, img.height * 2), Image.NEAREST).save(OUT / "r83-still.png")
    box = (int(sx - 180), int(fy - 100), int(sx + 230), int(fy + 8))
    c = img.crop(box)
    c.resize((c.width * 3, c.height * 3), Image.NEAREST).save(OUT / "r83-still-close.png")


if __name__ == "__main__":
    main()
