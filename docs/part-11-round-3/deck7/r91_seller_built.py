"""Row 91 as built (2026-12-05): the Stardust balcony's popsicle seller (`haz_seller_7`) as the game plays him, she out
of sight forward of the balcony, from the renderer: his walk between the two guests and his stops, the popsicle held out.

    python docs/part-11-round-3/deck7/r91_seller_built.py
Into docs/part-11-round-3/deck7/r91-seller-built.gif and r91-seller-built.png (every 1.5 s)."""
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
BOX = (int(X(209.3)), D7 - 80, int(X(209.3)) + 478, D7 + 4)   # (the camera's view is 480 px wide)


def main():
    b = pt.Browser(stepped=True)
    frames = []
    try:
        b.open("?reset&play", start=None)
        b.wait(1.0)
        b.eval(f"{S}.spawnAt({{x: {X(207.0)}, y: {D7}, route: 'inside'}})")
        b.wait(1.0)
        b.eval(f"{S}.player.setAlpha(0)")
        b.eval(f"(() => {{ const s = {S}; s.cameras.main.stopFollow(); s.cameras.main.centerOn({(BOX[0] + BOX[2]) // 2}, {D7 - 40}); }})()")
        for _ in range(260):
            b.advance(0.1, draw=False)
            img = walk.snap(b)
            v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
            frames.append(img.crop((int(BOX[0] - v[0]), int(BOX[1] - v[1]), int(BOX[2] - v[0]), int(BOX[3] - v[1]))))
        print("errors:", b.eval("window.__errors || []"))
    finally:
        b.close()
    Z = 2
    big = [f.resize((f.width * Z, f.height * Z), Image.NEAREST) for f in frames]
    big[0].save(OUT / "r91-seller-built.gif", save_all=True, append_images=big[1:], duration=100, loop=0)
    picks = frames[::15][:16]
    w, h = picks[0].size
    sheet = Image.new("RGB", (w * 2, h * 8 + 7 * 4), (255, 255, 255))
    for i, f in enumerate(picks):
        sheet.paste(f, ((i % 2) * w, (i // 2) * (h + 4)))
    sheet = sheet.resize((sheet.width * 2, sheet.height * 2), Image.NEAREST)
    sheet.save(OUT / "r91-seller-built.png")


if __name__ == "__main__":
    main()
