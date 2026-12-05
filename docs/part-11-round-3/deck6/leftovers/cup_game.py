"""The smaller cup rolling in the theatre's aisle (deck 6, 221 to 224.5 m) as the game draws it, with the user's Paint
touches: 4 s at 10 a second from the renderer's snapshot, her standing 1 m aft of its lane for its size. Into cup-game.gif
(3x) and cup-game.png (a few frames, 4x) beside this file.
    python docs/part-11-round-3/deck6/leftovers/cup_game.py"""
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "tools"))
import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import D6, wait  # noqa: E402
from walk import x_of  # noqa: E402

OUT = Path(__file__).resolve().parent
S = "window.__ship"
X0, X1 = x_of(220.3), x_of(226.6)
BOX = (X0, D6 - 70, X1, D6 + 6)


def main():
    b = pt.Browser(stepped=True)
    frames = []
    try:
        b.open("?reset&play", start=None)
        wait(1.0)
        b.eval(f"{S}.spawnAt({{x: {x_of(225.6)}, y: {D6}, route: 'inside'}})")
        wait(1.0)
        b.eval(f"(() => {{ const s = {S}; s.scareContact = () => {{}}; s.player.setFlipX(true); s.cameras.main.stopFollow(); s.cameras.main.centerOn({(X0 + X1) // 2}, {D6 - 60}); }})()")
        b.advance(0.3, draw=False)
        for _ in range(40):
            b.advance(0.1, draw=False)
            img = walk.snap(b)
            v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
            frames.append(img.crop((int(BOX[0] - v[0]), int(BOX[1] - v[1]), int(BOX[2] - v[0]), int(BOX[3] - v[1]))))
        print("errors:", b.eval("window.__errors || []"))
    finally:
        b.close()
    w, h = frames[0].size
    big = [f.resize((w * 3, h * 3), Image.NEAREST) for f in frames]
    big[0].save(OUT / "cup-game.gif", save_all=True, append_images=big[1:], duration=100, loop=0)
    pick = frames[::8]
    sheet = Image.new("RGB", (w * 4, len(pick) * (h * 4 + 4)), (255, 255, 255))
    for i, f in enumerate(pick):
        sheet.paste(f.resize((w * 4, h * 4), Image.NEAREST), (0, i * (h * 4 + 4)))
    sheet.save(OUT / "cup-game.png")


if __name__ == "__main__":
    main()
