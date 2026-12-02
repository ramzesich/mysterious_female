"""Bliss's dance secret (`sec_dance`, tools/population.py QUIRKS: deck 6, 117.2 m, still 3 s within 36 px on the floor;
the disco ball's lights at 119.4 m, 113 px up) marked on the game's full view (renderer snapshot), for the user's
question of 2026-12-02 ("Show me the exact area of the dance floor on a screenshot").

    python docs/part-11-round-3/deck6/f80_dance_area.py
Into docs/part-11-round-3/deck6/f80-dance-area.png.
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
    x, ball = exact_x(117.2), exact_x(119.4)
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play&did=bb1,lunch,bb_lift", start=None)
        wait(1.0)
        b.eval(f"{S}.spawnAt({{x: {x - 150}, y: {D6}, route: 'inside'}}); {S}.scareContact = () => false")
        wait(1.5)
        b.eval(f"{S}.tweens.killTweensOf({S}.player); {S}.player.setAlpha(0)")
        b.eval(f"{S}.cameras.main.stopFollow(); {S}.cameras.main.centerOn({x}, {D6 - 60})")
        b.advance(1 / 60, draw=True)
        b.advance(1 / 60, draw=True)
        view = walk.snap(b).convert("RGBA")
        v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
        sx, fy, bx = x - v[0], D6 - v[1], ball - v[0]
        over = Image.new("RGBA", view.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(over)
        d.rectangle([sx - 36, fy - 62, sx + 36, fy], fill=(255, 230, 0, 70), outline=(255, 230, 0, 255))
        d.line([sx, fy - 70, sx, fy], fill=(255, 60, 60, 255))
        d.ellipse([bx - 9, fy - 113 - 9, bx + 9, fy - 113 + 9], outline=(80, 200, 255, 255))
        d.text((sx - 34, fy - 76), "dance: still 3 s", fill=(255, 230, 0, 255))
        d.text((bx + 12, fy - 118), "disco ball", fill=(80, 200, 255, 255))
        out = Image.alpha_composite(view, over).convert("RGB")
        out.resize((out.width * 2, out.height * 2), Image.NEAREST).save(OUT / "f80-dance-area.png")
        print("dance at", x, "view", v)
    finally:
        b.close()


if __name__ == "__main__":
    main()
