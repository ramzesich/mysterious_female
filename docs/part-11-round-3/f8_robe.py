"""F8b (the user, 2026-11-29: "Yes, make her turn"): deck 4's lady in her bathrobe as she stands, and with the lunch
near her, her back turned; in the running game's own picture. Run from the repo's root:

    python docs/part-11-round-3/f8_robe.py

Into docs/part-11-round-3/f8/robe-turned.png (as she stands; with the lunch 40 px from her; the game's pixels three times)."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image  # noqa: E402

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import D4, exact_x  # noqa: E402

OUT = Path(__file__).resolve().parent / "f8"
S = "window.__ship"
WD, HT, K = 220, 124, 3


def main():
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play&at=deck4-aft", start=None)
        b.wait(1.0)
        b.eval(f"(v => {{ v.minX = {exact_x(119)}; v.maxX = {exact_x(124)}; v.sprite.x = {exact_x(120)}; }})({S}.vacuums[0])")
        x = b.eval(f"{S}.world.people.byId.haz_robe_4_1.x")
        rows = []
        for load in (False, True):
            if load:
                b.eval(f"{S}.world.carryBox.take('lunch')")
            b.teleport(x + (44 if load else 90), D4)
            b.eval(f"{S}.player.setFlipX(true)")
            b.wait(1.2)
            img = walk.snap(b)
            cam = walk.js(b, f"[{S}.cameras.main.worldView.x, {S}.cameras.main.worldView.y]")
            cx = int(round(x + 30 - cam[0])) - WD // 2
            cy = int(round(D4 - cam[1])) - HT + 16
            rows.append(img.crop((cx, cy, cx + WD, cy + HT)))
        s = Image.new("RGB", (WD * 2 + 4, HT), (20, 20, 28))
        s.paste(rows[0], (0, 0))
        s.paste(rows[1], (WD + 4, 0))
        s.resize((s.width * K, s.height * K), Image.NEAREST).save(OUT / "robe-turned.png")
        print("ok", b.errors[-2:])
    finally:
        b.close()


if __name__ == "__main__":
    main()
