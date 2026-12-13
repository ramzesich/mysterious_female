"""A tangerine afloat in the first pool as it is drained (the valve's own drain), and one kept through a reload."""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import floor_y, exact_x as X  # noqa: E402
S = "window.__ship"
b = pt.Browser(stepped=True)
Q = f"{S}.loose.all.map(t => [+(t.img.x / 48 - 10).toFixed(2), Math.round(t.img.y), t.img.depth, t.floating, t.resting, t.img.visible])"
try:
    b.open("?reset&play&cards=all&tangerines=infinite", start=None)
    b.wait(1.0)
    b.eval(f"{S}.scareContact = () => false")
    b.eval(f"{S}.spawnAt({{x: {X(117.9)}, y: {floor_y(11)}, route: 'inside'}})")
    b.wait(0.6)
    b.hold(["right"], 0.05)
    b.tap("f")
    for k in range(12):
        b.wait(0.15)
        print(walk.js(b, Q), end=" ")
    print("\nsaved", walk.js(b, f"{S}.save.loose"))
    b.eval(f"{S}.spawnAt({{x: {X(110)}, y: {floor_y(10)}, route: 'inside'}})")
    b.wait(0.8)
    print("from deck 10:", walk.js(b, Q))
    b.eval(f"{S}.spawnAt({{x: {X(117.5)}, y: {floor_y(11)}, route: 'inside'}})")
    b.wait(0.5)
    b.eval(f"{S}.world.drainPool()")
    for k in range(9):
        b.wait(0.6)
        print(walk.js(b, Q), end=" ")
    print("\nerrors", b.eval("window.__errors || []"), "floor", walk.js(b, f"{S}.world.data.lido.tankY"))
finally:
    b.close()
