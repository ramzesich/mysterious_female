"""The user's D9 as built (2026-12-02): the cat glimpse at the promenade's porthole (168.3 m, two black ears that rose
behind the glass as she passed, `bb_glimpse_window`) taken out completely. Shot in the running game: her walk aft past
the porthole through the 3.5 m either side of it where the ears came up, the porthole kept as the ship's own.

    python docs/part-11-round-3/deck6_d9_porthole.py
Into docs/part-11-round-3/deck6/d9-after.png.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image, ImageDraw  # noqa: E402

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import D6, exact_x, wait  # noqa: E402

OUT = Path(__file__).resolve().parent / "deck6"
S = "window.__ship"
PX = exact_x(168.3)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play&did=bb1,lunch,bb_lift", start=None)
        wait(1.0)
        b.eval(f"{S}.spawnAt({{x: {exact_x(164.3)}, y: {D6}, route: 'promenade'}})")
        wait(1.5)
        b.eval(f"{S}.tweens.killTweensOf({S}.player); {S}.player.setAlpha(1)")
        shots = []
        b.key("right", True)
        for _ in range(240):
            b.advance(2 / 60)
            x = b.eval(f"{S}.player.x")
            if len(shots) < 4 and x >= PX - 3.0 * 48 + len(shots) * 2.0 * 48:
                v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
                img = walk.snap(b).convert("RGB")
                # (the porthole and her both in it, kept inside the view)
                x0 = min(max(round((PX + x) / 2 - 150 - v[0]), 0), img.width - 300)
                y0 = round(D6 - 110 - v[1])
                shots.append((img.crop((x0, y0, x0 + 300, y0 + 120)), round((x - 480) / 48, 1)))
            if x > PX + 4 * 48:
                break
        b.key("right", False)
        flags = b.eval(f"JSON.stringify({S}.progress.save.flags ?? null)")
        k = 2
        sheet = Image.new("RGB", (300 * k, len(shots) * (120 * k + 22)), (24, 24, 24))
        d = ImageDraw.Draw(sheet)
        for i, (im, m) in enumerate(shots):
            sheet.paste(im.resize((300 * k, 120 * k), Image.NEAREST), (0, i * (120 * k + 22) + 22))
            d.text((6, i * (120 * k + 22) + 5), f"she at {m} m, the porthole at 168.3 m", fill=(255, 255, 255))
        sheet.save(OUT / "d9-after.png")
        print("shots", [m for _, m in shots], "glimpse flag" , "glimpse_window" in str(flags))
    finally:
        b.close()


if __name__ == "__main__":
    main()
