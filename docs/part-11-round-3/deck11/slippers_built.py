"""The slippers as placed, by both robes, against the approved picture: slippers-built.png.  The place's link walked with real keys."""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parents[2] / "tools"))
from PIL import Image, ImageChops  # noqa: E402
import playtest as pt  # noqa: E402
import walk  # noqa: E402
S = "window.__ship"; Y = pt.floor_y(11)
b = pt.Browser(stepped=True)
try:
    b.open("?reset&play&at=spa&did=bb1,bb2,bb3,bb4,bb5,horn,wedding,cake_done,party_chapel&cards=all", start=None); b.wait(0.8); shots = []
    print(b.eval(f"{S}.worldLayer.list.filter(o => /slippers/.test(o.frame?.name || '')).map(o => [o.frame.name, o.x, o.y, o.width, o.height, o.depth])"))
    for m in (46.2, 54.8): b.teleport(pt.exact_x(m), Y); b.tap("right" if m < 50 else "left", 0.05); b.wait(1.6); shots.append(walk.snap(b).convert("RGB"))
    shots[0].save(HERE / "slippers-built-near.png"); shots[1].save(HERE / "slippers-built-far.png")
    print("errors", b.eval("window.__errors || []"))
finally:
    b.close()
