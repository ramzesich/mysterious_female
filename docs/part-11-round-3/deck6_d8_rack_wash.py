"""The user's D8, after the layout's approval (2026-12-02): "Let's make the rack less washed-out, and add to it the same
slowing-down logic as those two racks on deck 4". Its strengths drawn in the running game (nothing in the game changed):
the dress rack as it is (20%, `dress-rack-w20`), at 12% (`-lt`) and in its own colours (`dress-rack`), each with her
wading through it, the rack drawn in front of her as deck 4's are (`DEPTH.player + 0.04`).

    python docs/part-11-round-3/deck6_d8_rack_wash.py
Into docs/part-11-round-3/deck6/d8-rack-wash.png.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image, ImageDraw  # noqa: E402

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import D6, wait  # noqa: E402

OUT = Path(__file__).resolve().parent / "deck6"
S = "window.__ship"
RACK = f"""(() => {{ const all = []; const w = l => l.forEach(o => {{ if (o.list) w(o.list); else all.push(o); }});
    w({S}.children.list); return all.find(o => String(o.frame?.name ?? '').startsWith('dress-rack')); }})()"""


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play&did=bb1,lunch,bb_lift", start=None)
        wait(1.0)
        rx = b.eval(f"{RACK}.x")
        shots = []
        for frame, label in (("dress-rack-w20", "20% (now)"), ("dress-rack-lt", "12%"), ("dress-rack", "its own colours")):
            b.eval(f"(o => {{ o.setFrame('{frame}'); o.setDepth({S}.DEPTH.player + 0.04); }})({RACK})")
            b.eval(f"{S}.spawnAt({{x: {rx - 3}, y: {D6}, route: 'inside'}}); {S}.scareContact = () => false")
            wait(1.5)
            b.eval(f"{S}.tweens.killTweensOf({S}.player); {S}.player.setAlpha(1).setFlipX(false)")
            b.key("right", True)
            b.advance(5 / 60)
            img = walk.snap(b)
            b.key("right", False)
            v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
            x0, y0 = round(rx - 120 - v[0]), round(D6 - 90 - v[1])
            shots.append((img.crop((x0, y0, x0 + 240, y0 + 100)).resize((720, 300), Image.NEAREST), label))
        sheet = Image.new("RGB", (720, 3 * 322), (24, 24, 24))
        d = ImageDraw.Draw(sheet)
        for i, (im, label) in enumerate(shots):
            sheet.paste(im, (0, i * 322 + 22))
            d.text((6, i * 322 + 5), f"{i + 1}  {label}", fill=(255, 255, 255))
        sheet.save(OUT / "d8-rack-wash.png")
        print("rack", rx)
    finally:
        b.close()


if __name__ == "__main__":
    main()
