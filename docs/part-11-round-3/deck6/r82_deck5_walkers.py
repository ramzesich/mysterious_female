"""Deck 5's walkers after they came 1 px down (2026-12-03): each followed for a while in the running game from the
renderer snapshot, a frame every 0.4 s cut round them with the floor line marked, she hidden; the red line is the floor's
top, on which her own lowest row sits, as theirs now do. The waiter is followed until he serves.

    python docs/part-11-round-3/deck6/r82_deck5_walkers.py
Into docs/part-11-round-3/deck6/r82-deck5-walkers.png (3x).
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image, ImageDraw  # noqa: E402

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import D5, wait  # noqa: E402

OUT = Path(__file__).resolve().parent
S = "window.__ship"
W, H, N = 110, 80, 8
WHO = ["haz_papers_5", "haz_breakfast_5", "haz_papers_5b", "haz_stroll_5_1", "haz_stroll_5_2", "haz_line_5_2", "haz_line_5_4",
       "haz_waiter"]


def main():
    b = pt.Browser(stepped=True)
    rows = []
    try:
        b.open("?reset&play", start=None)
        wait(1.0)
        b.eval(f"{S}.scareContact = () => false")
        for pid in WHO:
            P = f"{S}.world.people.byId['{pid}']"
            x = b.eval(f"{P}.x")
            b.eval(f"{S}.spawnAt({{x: {x - 60}, y: {D5}, route: 'inside'}})")
            wait(0.6)
            b.eval(f"{S}.tweens.killTweensOf({S}.player); {S}.player.setVelocityX(0); {S}.player.setAlpha(0)")
            row = []
            for k in range(N):
                b.advance(0.4 if pid != "haz_waiter" else 0.7, draw=False)
                x = b.eval(f"{P}.x")
                b.eval(f"{S}.cameras.main.stopFollow(); {S}.cameras.main.centerOn({x}, {D5 - 40})")
                img = walk.snap(b)
                v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
                cx, fy = x - v[0], D5 - v[1]
                row.append(img.crop((int(cx - W / 2 - 20), int(fy - H + 8), int(cx + W / 2 - 20), int(fy + 8))))
            rows.append((pid, row))
        print("errors:", b.eval("window.__errors || []"))
    finally:
        b.close()
    Z = 3
    out = Image.new("RGB", (N * (W * Z + 4), len(rows) * (H * Z + 16)), (255, 255, 255))
    d = ImageDraw.Draw(out)
    for r, (pid, row) in enumerate(rows):
        for k, im in enumerate(row):
            x0, y0 = k * (W * Z + 4), r * (H * Z + 16)
            out.paste(im.resize((W * Z, H * Z), Image.NEAREST), (x0, y0))
            d.line([(x0, y0 + (H - 8) * Z), (x0 + W * Z, y0 + (H - 8) * Z)], fill=(255, 0, 0))
        d.text((2, r * (H * Z + 16) + H * Z + 2), pid, fill=(0, 0, 0))
    out.save(OUT / "r82-deck5-walkers.png")


if __name__ == "__main__":
    main()
