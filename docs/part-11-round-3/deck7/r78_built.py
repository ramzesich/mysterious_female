"""Row 78 built, recorded in the game (2026-12-06): from `tarp7` she runs aft into the tarp while its flap is out (the
right key held, real key presses), a snapshot from the renderer every twelfth of a second through the catch, the gag
and her checkpoint; cropped to the bay. Into docs/part-11-round-3/deck7/r78-built.gif (3x) and r78-built.png (the
frames round the catch: the last before it and the first of the gag, and some after).

    python docs/part-11-round-3/deck7/r78_built.py"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image, ImageDraw  # noqa: E402

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import D7, MS, exact_x as X, wait, wait_js  # noqa: E402

OUT = Path(__file__).resolve().parent
T = f"{MS}.world.movers.find(m => m.def?.id === 'haz_tarp_7')"
L, R = int(X(130.5)), int(X(142.0))


def main():
    b = pt.Browser(stepped=True)
    shots = []
    try:
        b.open("?reset&play&at=tarp7")
        wait(0.4)
        wait_js(b, f"(t => t.state === 'blow' && t.step({MS}.time.now) >= 3)({T})", 8)
        b.key("right", True)
        for k in range(70):
            img = walk.snap(b)
            v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({MS}.cameras.main)")
            st = b.eval(f"JSON.stringify([{T}.state, {MS}.mode, Math.round({MS}.player.x)])")
            shots.append((st, img.crop((int(L - v[0]), int(D7 - 100 - v[1]), int(R - v[0]), int(D7 + 8 - v[1])))))
            b.advance(4 / 60)
            if k == 25:
                b.key("right", False)
        b.key("right", False)
        print("errors:", b.eval("window.__errors || []"))
    finally:
        b.close()
    Z = 3
    big = [s.resize((s.width * Z, s.height * Z), Image.NEAREST) for _, s in shots]
    big[0].save(OUT / "r78-built.gif", save_all=True, append_images=big[1:], duration=80, loop=0)
    first = next(i for i, (st, _) in enumerate(shots) if '"gag"' in st)
    picks = [first - 2, first - 1, first, first + 1, first + 3, first + 8, first + 18, first + 30]
    w, h = big[0].size
    sheet = Image.new("RGB", (w * 2 + 8, (h + 14) * 4), (255, 255, 255))
    d = ImageDraw.Draw(sheet)
    for k, i in enumerate(picks):
        i = min(i, len(big) - 1)
        x, y = (k % 2) * (w + 8), (k // 2) * (h + 14)
        sheet.paste(big[i], (x, y))
        d.text((x + 3, y + h + 1), f"{i - first:+d}  {shots[i][0]}", fill=(0, 0, 0))
    sheet.save(OUT / "r78-built.png")
    print("first gag shot", first, [st for st, _ in shots[first - 2:first + 2]])


if __name__ == "__main__":
    main()
