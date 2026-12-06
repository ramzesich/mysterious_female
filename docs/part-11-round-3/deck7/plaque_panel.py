"""The plaque wall's picture in the game (2026-12-06): the user's watercolour (BO) opened by E at the certificate, from
the renderer at the game's px. Into docs/part-11-round-3/deck7/plaque-panel.png (1x and 2x).

    python docs/part-11-round-3/deck7/plaque_panel.py"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image  # noqa: E402

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import D7, exact_x as X  # noqa: E402

OUT = Path(__file__).resolve().parent
S = "window.__ship"


def main():
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play", start=None)
        pt.wait(1.0)
        b.eval(f"{S}.spawnAt({{x: {X(84.03)}, y: {D7}, route: 'inside'}})")
        pt.wait(1.0)
        b.tap("e")
        pt.wait(0.9)
        print("mode:", b.state()["mode"])
        panel = walk.snap(b)
        print("errors:", b.eval("window.__errors || []"))
    finally:
        b.close()
    panel.save(OUT / "plaque-panel.png")
    panel.resize((panel.width * 2, panel.height * 2), Image.NEAREST).save(OUT / "plaque-panel-2x.png")
    print(panel.size)


if __name__ == "__main__":
    main()
