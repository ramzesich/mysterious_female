"""The Garden Cafe as the game has it, 159 to 198 m, at the game's own pixels: with its people and without them (bare, her unseen).
caf-base.png, caf-base-empty.png.    python docs/part-11-round-3/deck11/caf_base.py"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image  # noqa: E402

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import floor_y, exact_x as X  # noqa: E402

OUT = Path(__file__).resolve().parent
S = "window.__ship"
F = floor_y(11)
A, Z = 158.0, 198.0
STEP = 8.0
UP, DOWN = 136, 24


def main():
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play&at=buffet&did=bb5", start=None)
        b.wait(1.0)
        for name, empty in (("caf-base.png", False), ("caf-base-empty.png", True)):
            out = Image.new("RGB", (int(X(Z) - X(A)), UP + DOWN))
            m = A
            while m < Z:
                L, R = int(X(m)), int(X(min(Z, m + STEP)))
                b.eval(f"{S}.spawnAt({{x: {X(m + STEP / 2)}, y: {F}, route: 'inside'}})")
                b.advance(1.2, draw=False)
                b.eval(f"{S}.player.setAlpha(0)")
                if empty:
                    b.eval(f"{S}.world.people.list.forEach(p => {{ p.sprite.setVisible(false); p.on = false }})")
                b.eval(f"(() => {{ const s = {S}; s.cameras.main.stopFollow(); s.cameras.main.centerOn({(L + R) // 2}, {F - 52}); }})()")
                b.advance(0.1 if empty else 0.3, draw=False)
                if empty:
                    b.eval(f"{S}.world.people.list.forEach(p => {{ p.sprite.setVisible(false); }})")
                img = walk.snap(b)
                v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
                out.paste(img.crop((int(L - v[0]), int(F - UP - v[1]), int(R - v[0]), int(F + DOWN - v[1]))), (L - int(X(A)), 0))
                m += STEP
            out.save(OUT / name)
        print("errors:", b.eval("window.__errors || []"))
        print(b.eval("JSON.stringify(Object.keys(window.__ship.world.people).slice(0,20))"))
    finally:
        b.close()


if __name__ == "__main__":
    main()
