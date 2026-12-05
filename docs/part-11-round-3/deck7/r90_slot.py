"""Row 90 built (2026-12-05): deck 7's certificate on the forward plaque wall as a picture frame (`slot_plaque`). She is
set under it; what the pulse takes, the wall at rest and at the pulse's height, E (the placeholder in its gold frame
until the user's picture is in), a key, the save's `seen`, the win screen's total of pictures.

    python docs/part-11-round-3/deck7/r90_slot.py
Into docs/part-11-round-3/deck7/r90-slot.png (the wall at rest, at the pulse's height, 3x; the panel, 1x).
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


def crop(b, x0, x1):
    img = walk.snap(b)
    v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
    return img.crop((int(x0 - v[0]), int(D7 - 110 - v[1]), int(x1 - v[0]), int(D7 + 4 - v[1])))


def main():
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play", start=None)
        pt.wait(1.0)
        x0, x1 = int(X(82.6)), int(X(86.8))
        b.eval(f"{S}.spawnAt({{x: {X(86.6)}, y: {D7}, route: 'inside'}})")
        pt.wait(1.0)
        b.eval(f"(() => {{ const s = {S}; s.cameras.main.stopFollow(); s.cameras.main.centerOn({(x0 + x1) // 2}, {D7 - 55}); }})()")
        b.advance(0.2, draw=False)
        rest = crop(b, x0, x1)
        b.eval(f"{S}.spawnAt({{x: {X(84.03)}, y: {D7}, route: 'inside'}})")
        b.eval(f"(() => {{ const s = {S}; s.cameras.main.stopFollow(); s.cameras.main.centerOn({(x0 + x1) // 2}, {D7 - 55}); }})()")
        b.advance(0.3, draw=False)
        hl = b.eval(f"JSON.stringify({S}.highlight.state())")
        print("pulse:", hl)
        b.advance(0.5, draw=False)      # (the pulse's height: 0.8 s into its 1.6 s round)
        peak = crop(b, x0, x1)
        print("total pictures:", b.eval(f"{S}.world.data.finale.totals.slots"))
        b.tap("e")
        pt.wait(0.9)
        mode = b.state()["mode"]
        panel = walk.snap(b)
        b.tap("e")
        pt.wait(0.6)
        print("E:", mode, "then", b.state()["mode"], "seen:", "slot_plaque" in b.eval(f"{S}.save.seen"))
        print("errors:", b.eval("window.__errors || []"))
    finally:
        b.close()
    Z = 3
    big = [i.resize((i.width * Z, i.height * Z), Image.NEAREST) for i in (rest, peak)]
    w, h = big[0].size
    pw = panel.width * h * 2 // panel.height
    pan = panel.resize((pw, h * 2 + 14))
    sheet = Image.new("RGB", (w + 4 + pw, h * 2 + 28), (255, 255, 255))
    d = ImageDraw.Draw(sheet)
    for n, (im, tag) in enumerate(zip(big, ("at rest, she away", "she under it, the pulse's height"))):
        sheet.paste(im, (0, n * (h + 14)))
        d.text((2, n * (h + 14) + h + 1), tag, fill=(0, 0, 0))
    sheet.paste(pan, (w + 4, 0))
    d.text((w + 6, h * 2 + 15), "E: the panel (placeholder)", fill=(0, 0, 0))
    sheet.save(OUT / "r90-slot.png")


if __name__ == "__main__":
    main()
