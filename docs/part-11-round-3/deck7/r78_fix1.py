"""Row 78's first fixes (2026-12-06; the user: the wrap a nuisance, no respawn, no bubble; the stack solid and walked on;
CL): from the renderer, her on the stack's top, and the wrap's last frame and the first of play after it. Into
docs/part-11-round-3/deck7/r78-fix1.png (3x).

    python docs/part-11-round-3/deck7/r78_fix1.py"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image, ImageDraw  # noqa: E402

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import D7, MS, exact_x as X, wait, wait_js, hold_until  # noqa: E402

OUT = Path(__file__).resolve().parent
T = f"{MS}.world.movers.find(m => m.def?.id === 'haz_tarp_7')"
L, R = int(X(131.5)), int(X(142.0))


def crop(b):
    img = walk.snap(b)
    v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({MS}.cameras.main)")
    return img.crop((int(L - v[0]), int(D7 - 100 - v[1]), int(R - v[0]), int(D7 + 8 - v[1])))


def main():
    b = pt.Browser(stepped=True)
    shots = []
    try:
        b.open("?reset&play&at=tarp7")
        wait(0.4)
        left = b.eval(f"{T}.def.left")
        b.teleport(left + 160, D7 - 44, "promenade")
        wait(0.8)
        shots.append(("on the stack", crop(b)))
        b.open("?reset&play&at=tarp7")
        wait(0.4)
        wait_js(b, f"(t => t.state === 'blow' && t.step({MS}.time.now) >= 3)({T})", 8)
        hold_until(b, ["right"], lambda st: b.eval(f"{T}.state") == "gag", 4)
        wait_js(b, f"(t => {{ const m = t.meta; return t.gag.frame.name === m.gag.off[m.gag.off.length - 1]; }})({T})", 5)
        shots.append(("the wrap's last frame", crop(b)))
        wait_js(b, f"{MS}.mode === 'play'", 3)
        shots.append(("the first of play after it", crop(b)))
        b.advance(0.5)
        shots.append(("half a second later", crop(b)))
        print("errors:", b.eval("window.__errors || []"))
    finally:
        b.close()
    Z = 3
    w, h = shots[0][1].width * Z, shots[0][1].height * Z
    sheet = Image.new("RGB", (w * 2 + 8, (h + 14) * 2), (255, 255, 255))
    d = ImageDraw.Draw(sheet)
    for k, (tag, s) in enumerate(shots):
        x, y = (k % 2) * (w + 8), (k // 2) * (h + 14)
        sheet.paste(s.resize((w, h), Image.NEAREST), (x, y))
        d.text((x + 3, y + h + 1), tag, fill=(0, 0, 0))
    sheet.save(OUT / "r78-fix1.png")


if __name__ == "__main__":
    main()
