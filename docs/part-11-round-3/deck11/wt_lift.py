"""The aft lift on deck 11 before and after region 8: E at its door by real keys, what it says and where it goes. wt-lift-<n>.png.
    python docs/part-11-round-3/deck11/wt_lift.py"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import floor_y, exact_x as X  # noqa: E402

OUT = Path(__file__).resolve().parent
S = "window.__ship"
b = pt.Browser(stepped=True)
try:
    for n, regs in (("before", "1,2,3,4,5,6"), ("after", "1,2,3,4,5,6,8")):
        b.open(f"?reset&play&at=buffet&regions={regs}", start=None)
        b.wait(1.0)
        b.eval(f"{S}.spawnAt({{x: {X(199.75)}, y: {floor_y(11)}, route: 'inside'}})")
        b.wait(1.0)
        b.tap("e")
        b.wait(1.2)
        im = walk.snap(b)
        im.resize((im.width * 3, im.height * 3), 0).save(OUT / f"wt-lift-{n}.png")
        print(n, "mode after E:", b.eval(f"{S}.mode"))
        lit = b.eval(f"(() => {{ const r = {S}.liftRun, P = {S}.progress; return r.lift.floors.map(f => [{S}.deckOfY(f.y - 4), P.landingOpen(f)]); }})()")
        print("  decks lit:", [d for d, o in lit if o], "dark:", [d for d, o in lit if not o])
        for k in ("down", "up"):
            if b.eval(f"{S}.mode") != "lift":
                b.tap("e")
                b.wait(1.5)
            y0 = b.eval(f"{S}.deckOfY({S}.player.y)")
            b.tap(k)
            b.wait(0.3)
            b.tap("e")
            b.wait(6)
            print("  ", k, "and E: deck", y0, "->", b.eval(f"{S}.deckOfY({S}.player.y)"), b.eval(f"{S}.mode"))
    print("errors:", b.eval("window.__errors || []"))
finally:
    b.close()
