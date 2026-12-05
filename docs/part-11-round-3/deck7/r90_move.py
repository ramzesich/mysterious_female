"""Row 90's first step (the user, 2026-12-05, "P"): the plaque woman moved from the forward wall onto the aft one, with
the plaque man, each walking a half of it. Recorded in the game as built, 20 s at 10 a second from the renderer's
snapshot, she (Bumbusik) standing aft of the wall; and the forward wall, now free.

    python docs/part-11-round-3/deck7/r90_move.py
Into docs/part-11-round-3/deck7/r90-move.gif (2x), r90-move.png (every 2 s, 2x), r90-forward-wall.png (2x).
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image, ImageDraw  # noqa: E402

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import D7, exact_x as X  # noqa: E402

OUT = Path(__file__).resolve().parent
S = "window.__ship"


def shot(b, x0, x1):
    img = walk.snap(b)
    v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
    return img.crop((int(x0 - v[0]), int(D7 - 120 - v[1]), int(x1 - v[0]), int(D7 + 4 - v[1])))


def main():
    b = pt.Browser(stepped=True)
    frames = []
    try:
        b.open("?reset&play", start=None)
        pt.wait(1.0)
        b.eval(f"{S}.spawnAt({{x: {X(102.2)}, y: {D7}, route: 'inside'}})")
        pt.wait(1.0)
        b.eval(f"{S}.player.setFlipX(true)")
        x0, x1 = int(X(96.6)), int(X(103.0))
        b.eval(f"(() => {{ const s = {S}; s.cameras.main.stopFollow(); s.cameras.main.centerOn({(x0 + x1) // 2}, {D7 - 60}); }})()")
        for _ in range(200):
            b.advance(0.1, draw=False)
            frames.append(shot(b, x0, x1))
        fx0, fx1 = int(X(82.4)), int(X(87.6))
        b.eval(f"{S}.cameras.main.centerOn({(fx0 + fx1) // 2}, {D7 - 60})")
        b.advance(0.2, draw=False)
        fw = shot(b, fx0, fx1)
        print("errors:", b.eval("window.__errors || []"))
    finally:
        b.close()
    big = [f.resize((f.width * 2, f.height * 2), Image.NEAREST) for f in frames]
    big[0].save(OUT / "r90-move.gif", save_all=True, append_images=big[1:], duration=100, loop=0)
    pick = list(range(0, len(big), 20))
    w, h = big[0].size
    cols = 2
    sheet = Image.new("RGB", (cols * (w + 4), ((len(pick) + cols - 1) // cols) * (h + 14)), (255, 255, 255))
    d = ImageDraw.Draw(sheet)
    for n, i in enumerate(pick):
        x, y = (n % cols) * (w + 4), (n // cols) * (h + 14)
        sheet.paste(big[i], (x, y))
        d.text((x + 2, y + h + 1), f"{(i + 1) / 10:.1f} s", fill=(0, 0, 0))
    sheet.save(OUT / "r90-move.png")
    fw.resize((fw.width * 2, fw.height * 2), Image.NEAREST).save(OUT / "r90-forward-wall.png")


if __name__ == "__main__":
    main()
