"""Row 81's spot (deck 6, the atrium walk, 97.2 to 101.2 m: the Photo Studio's Viking), the game's full view from the
renderer snapshot, the lane marked, for the user's questions before he is designed (2026-12-02).

    python docs/part-11-round-3/deck6/r81_spot.py
Into docs/part-11-round-3/deck6/r81-spot.png.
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
    a, z = exact_x(97.2), exact_x(101.2)
    mid = (a + z) / 2
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play&did=bb1,lunch,bb_lift", start=None)
        wait(1.0)
        b.eval(f"{S}.spawnAt({{x: {mid - 200}, y: {D6}, route: 'inside'}}); {S}.scareContact = () => false")
        wait(1.5)
        b.eval(f"{S}.tweens.killTweensOf({S}.player); {S}.player.setAlpha(0)")
        b.eval(f"{S}.cameras.main.stopFollow(); {S}.cameras.main.centerOn({mid}, {D6 - 60})")
        b.advance(1 / 60, draw=True)
        b.advance(1 / 60, draw=True)
        view = walk.snap(b).convert("RGBA")
        v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
        sa, sz, fy = a - v[0], z - v[0], D6 - v[1]
        over = Image.new("RGBA", view.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(over)
        d.rectangle([sa, fy - 64, sz, fy], fill=(255, 230, 0, 50), outline=(255, 230, 0, 255))
        d.text((sa + 2, fy - 76), "81: 97.2-101.2 m", fill=(255, 230, 0, 255))
        out = Image.alpha_composite(view, over).convert("RGB")
        out.resize((out.width * 2, out.height * 2), Image.NEAREST).save(OUT / "r81-spot.png")
        print("lane", a, z, "view", v)
    finally:
        b.close()


if __name__ == "__main__":
    main()
