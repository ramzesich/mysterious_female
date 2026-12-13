"""Out of the pool by the towel war, and the cold pool without the swimmers' badge beside it: where she stands, whether they bounce
her unfairly."""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import floor_y, exact_x as X  # noqa: E402
S = "window.__ship"
F = floor_y(11)
def line(b): return walk.js(b, f"(() => {{ const s = {S}; return [+(s.player.x/48-10).toFixed(2), {F}-Math.round(s.player.y), s.mode, s.lastMishap?.id ?? null, +(s.sprung||0).toFixed(0)]; }})()")
for flags, tag in (("&cards=all", "with the badge"), ("&did=drainless", "without it")):
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play&at=towelwar11" + flags, start=None)
        b.wait(1.0)
        print("---", tag)
        if "cards" in flags:
            b.eval(f"{S}.spawnAt({{x: {X(121.5)}, y: {F}, route: 'inside'}})")
            b.wait(1.5)
            print("in", line(b))
            b.hold(["left"], 2.5)
            print("at the rim", line(b))
            b.hold(["left", "space"], 0.5)
            for _ in range(10):
                b.hold(["left"], 0.1)
                print(line(b), end=" ")
            print()
            b.hold(["left"], 1.5)
            print("still held", line(b))
            b.hold(["left", "space"], 1.0)
            b.hold(["left"], 0.8)
            print("a jump from there, the way held", line(b))
            b.eval(f"{S}.lastMishap = null; {S}.spawnAt({{x: {X(118.75)}, y: {F}, route: 'inside'}})")
            b.wait(2.0)
            b.hold(["left"], 0.8)
            print("a run at her from the rim", line(b))
        else:
            b.eval(f"{S}.lastMishap = null; {S}.spawnAt({{x: {X(118.5)}, y: {F}, route: 'inside'}})")
            b.wait(1.2)
            print("by the cold pool", line(b))
            b.hold(["right"], 2.0)
            print("probing", line(b))
            b.hold(["right", "space"], 0.8)
            for _ in range(14):
                b.wait(0.25)
                print(line(b), end=" ")
            print()
            b.eval(f"{S}.lastMishap = null; {S}.spawnAt({{x: {X(112.0)}, y: {F}, route: 'inside'}})")
            b.wait(1.2)
            b.key("right", True)
            while b.state()["x"] < 6019 - 48: b.advance(1/60)
            b.key("space", True)
            for _ in range(24):
                b.wait(0.15)
                print(line(b), end=" ")
            b.key("space", False); b.key("right", False)
            print("\nerrors", b.eval("window.__errors || []"))
    finally:
        b.close()
