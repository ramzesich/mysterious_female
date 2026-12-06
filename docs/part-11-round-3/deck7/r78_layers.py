"""Row 78's layers (2026-12-06): the tarp's spot (136 to 142 m) seen with her inside deck 7 there, on deck 8's balconies
over it, and on deck 6's promenade under it, and the gag playing with her on the walkway, from the renderer: the tarp
must show only on the walkway. Into docs/part-11-round-3/deck7/r78-layers.png (2x).

    python docs/part-11-round-3/deck7/r78_layers.py"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image, ImageDraw  # noqa: E402

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import D6, D7, D8, MS, exact_x as X, wait  # noqa: E402

OUT = Path(__file__).resolve().parent


def main():
    b = pt.Browser(stepped=True)
    shots = []
    try:
        b.open("?reset&play&cards=all", start=None)
        wait(1.0)
        for tag, y, route, m in (("deck 7 inside", D7, "inside", 134.0), ("deck 8 corridor", D8, "inside", 134.0),
                                 ("deck 6 promenade", D6, "promenade", 134.0), ("walkway", D7, "promenade", 133.0)):
            b.teleport(X(m), y, route)
            wait(1.2)
            img = walk.snap(b)
            v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({MS}.cameras.main)")
            cx, cy = b.eval(f'{MS}.cameras.main.worldView.centerX'), b.eval(f'{MS}.cameras.main.worldView.centerY')
            shots.append((tag + f" ({b.eval(MS + '.route')})", img.crop((0, 0, 480, 270))))
        print("errors:", b.eval("window.__errors || []"))
    finally:
        b.close()
    Z = 2
    w, h = 480 * Z, 270 * Z
    sheet = Image.new("RGB", (w * 2 + 8, (h + 14) * 2), (255, 255, 255))
    d = ImageDraw.Draw(sheet)
    for k, (tag, s) in enumerate(shots):
        x, y = (k % 2) * (w + 8), (k // 2) * (h + 14)
        sheet.paste(s.resize((w, h), Image.NEAREST), (x, y))
        d.text((x + 3, y + h + 1), tag, fill=(0, 0, 0))
    sheet.save(OUT / "r78-layers.png")


if __name__ == "__main__":
    main()
