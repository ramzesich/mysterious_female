"""With the cocktail from Topsiders' bar, walked with real keys forward to the midship stairs: does she get past the pools?"""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
import playtest as pt  # noqa: E402
from playtest import floor_y, exact_x as X  # noqa: E402
S = "window.__ship"
b = pt.Browser(stepped=True)
try:
    b.open("?reset&play&cards=all&did=bb5", start=None)
    b.wait(1.0)
    print(b.eval(f"{S}.world.progression?.region ?? {S}.progression?.region"))
    b.eval(f"{S}.spawnAt({{x: {X(155.38)}, y: {floor_y(11)}, route: 'inside'}})")
    b.wait(0.5)
    b.tap("e"); b.wait(0.5)
    b.eval(f"{S}.scareContact = () => false")
    for i in range(16):
        b.hold("left", 1.0)
        s = b.state()
        print(i, round(s["x"] / 48 - 10, 1), s["y"], s["mode"], b.eval(f"{S}.world.carryBox?.what ?? {S}.world.carryBox?.id ?? ''"))
finally:
    b.close()
