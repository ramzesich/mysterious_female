"""Row 32: the waiter's wash while he serves (2026-12-07), in the running game: as it was (8%), and 14, 20 and 26%.
Into r32-wash.png (4x).

    python docs/part-11-round-3/deck7/r32_wash.py"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image, ImageDraw  # noqa: E402

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import D7, exact_x as X  # noqa: E402

S = "window.__ship"
P = f"{S}.world.movers.find(m => m.def?.id === 'haz_cocktails_7').people[0]"
b = pt.Browser(stepped=True)
try:
    b.open("?reset&play&at=cork7", start=None)
    pt.wait(1.0)
    b.teleport(X(123.2), D7)
    pt.wait(1.0)
    ims = []
    for k in (1, 1.75, 2.5, 3.25):
        b.eval(f"{P}.washBy = {k}")
        pt.wait_js(b, f"{P}.x < {X(122)} && {P}.lookUntil > {S}.time.now", 30)
        t0 = b.eval(f"{S}.time.now")
        full = pt.wait_js(b, f"{P}.washK >= {0.08 * k - 0.0005}", 2.4)
        print("full", full, "after ms", round(b.eval(f"{S}.time.now") - t0), "left ms", round(b.eval(f"{P}.lookUntil - {S}.time.now")))
        f = walk.snap(b)
        v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
        x = int(X(121.2) - v[0])
        print(k, "wash", b.eval(f"{P}.washK"))
        ims.append((k, f.crop((x - 58, 88, x + 58, 170))))
        pt.wait_js(b, f"{P}.x > {X(124)}", 30)
    w, h = ims[0][1].size
    sh = Image.new("RGB", (4 * (w * 4 + 6), h * 4 + 20), (255, 255, 255))
    d = ImageDraw.Draw(sh)
    for i, (k, im) in enumerate(ims):
        d.text((i * (w * 4 + 6) + 4, 4), f"{round(8 * k)}%" + ("  (before)" if k == 1 else ""), fill=(0, 0, 0))
        sh.paste(im.resize((w * 4, h * 4), Image.NEAREST), (i * (w * 4 + 6), 20))
    sh.save(Path(__file__).resolve().parent / "r32-wash.png")
    print("errors", b.eval("window.__errors || []"))
finally:
    b.close()
