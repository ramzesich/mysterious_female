"""The Sports Bar as the game has it, before and after region 8 (its three fans): the whole view with her at its
forward end, and the room from 200 to 212 m.    python docs/part-11-round-3/deck11/wt_base.py"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image  # noqa: E402
import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import floor_y, exact_x as X  # noqa: E402

OUT = Path(__file__).resolve().parent
S = "window.__ship"
F = floor_y(11)
b = pt.Browser(stepped=True)
try:
    for name, extra in (("now", ""), ("after8", "&regions=1,2,3,4,5,6,7,8")):
        b.open("?reset&play&at=buffet" + extra, start=None)
        b.wait(1.0)
        b.eval(f"{S}.spawnAt({{x: {X(203.2)}, y: {F}, route: 'inside'}})")
        b.wait(1.2)
        walk.snap(b).save(OUT / f"wt-view-{name}.png")
        out = Image.new("RGB", (int(X(212) - X(200)), 160))
        for m in (200.0, 206.0):
            b.eval(f"{S}.spawnAt({{x: {X(m + 3)}, y: {F}, route: 'inside'}})")
            b.advance(1.2, draw=False)
            b.eval(f"(() => {{ const s = {S}; s.player.setAlpha(0); s.cameras.main.stopFollow(); s.cameras.main.centerOn({X(m + 3)}, {F - 52}); }})()")
            b.advance(0.2, draw=False)
            img = walk.snap(b)
            v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
            out.paste(img.crop((int(X(m) - v[0]), int(F - 136 - v[1]), int(X(m + 6) - v[0]), int(F + 24 - v[1]))), (int(X(m) - X(200)), 0))
        out.save(OUT / f"wt-room-{name}.png")
    print("errors:", b.eval("window.__errors || []"))
finally:
    b.close()
a, z = Image.open(OUT / "wt-room-now.png"), Image.open(OUT / "wt-room-after8.png")
s = Image.new("RGB", (a.width, 330), "white")
s.paste(a, (0, 0)); s.paste(z, (0, 170))
s.resize((s.width * 3, s.height * 3), 0).save(OUT / "wt-room.png")
