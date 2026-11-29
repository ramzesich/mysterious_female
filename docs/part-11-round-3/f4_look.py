"""F4 (the user's play, 2026-11-29: "Redraw the door as a regular door around. Now, it looks like it is enterable,
which it is not"): the knitting lady's door on deck 5's forward end, in the running game's own picture. Run from the
repo's root, with a name for the shot:

    python docs/part-11-round-3/f4_look.py before|after

Into docs/part-11-round-3/f4/<name>.png (the game's pixels three times)."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image  # noqa: E402

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import D5, exact_x  # noqa: E402

OUT = Path(__file__).resolve().parent / "f4"
OUT.mkdir(exist_ok=True)
S = "window.__ship"
W, H, K = 330, 130, 3


def main():
    name = sys.argv[1]
    b = pt.Browser(stepped=True)
    try:
        b.open("?play&at=deck5", start=None)
        b.wait(1.0)
        # (She where the user stood in their screenshot, a few steps aft of the door, facing it.)
        b.teleport(exact_x(26.4), D5)
        b.eval(f"{S}.player.setFlipX(true)")
        b.wait(1.2)
        img = walk.snap(b)
        cam = walk.js(b, f"[{S}.cameras.main.worldView.x, {S}.cameras.main.worldView.y]")
        x = max(0, min(480 - W, int(round(exact_x(26.6) - cam[0])) - W // 2))
        y = int(round(D5 - cam[1])) - H + 18
        img.crop((x, y, x + W, y + H)).resize((W * K, H * K), Image.NEAREST).save(OUT / f"{name}.png")
        print(name, cam, b.errors[-2:])
    finally:
        b.close()


if __name__ == "__main__":
    main()
