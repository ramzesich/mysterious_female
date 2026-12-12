"""Item 6 built (2026-12-12): the golfer's checks in the running game.
1. The hop over him, a sweep of take-offs both ways (he held at address, his ball at his feet).
2. Through the glass doors at 102 m going aft, 1.4 m forward of him: what she meets, with real keys.

    python docs/part-11-round-3/deck9/r6_checks.py"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import floor_y, exact_x as X  # noqa: E402

S = "window.__ship"
D9 = floor_y(9)
K = f"{S}.world.movers.find(m => m.def?.id === 'haz_golfer_9')"
HOLD = (f"(q => {{ q.phase = 'address'; q.k = -1e9; q.ballState = 'rest'; delete q.jug; const p = q.people[0]; p.x = q.home; p.dir = 1; }})({K})")

b = pt.Browser(stepped=True)
try:
    b.open("?reset&play&at=golfer9", start=None)
    b.wait(0.6)
    b.eval(HOLD)
    print("1. the hop over him (103.4 m), his ball at rest at his feet:")
    walk.sweep(b, 9, 103.4, lo=12, hi=76, step=8)
    b.eval(HOLD)
    print("2. through the glass doors going aft, running from 99 m:")
    b.eval(f"{S}.spawnAt({{x: {X(99.0)}, y: {D9}, route: 'inside'}})")
    b.wait(0.4)
    b.eval(f"{S}.lastMishap = null; {S}.safeUntil = 0")
    b.key("right", True)
    log, last = [], None
    for i in range(150):
        b.advance(1 / 30)
        s = pt.her(b)
        k = (s["mode"], s["hit"])
        if k != last:
            log.append((round(i / 30, 2), round((s["x"] - 480) / 48, 2), s["mode"], s["hit"]))
            last = k
    b.key("right", False)
    for row in log:
        print("   ", row)
    print("errors:", b.eval("window.__errors || []"))
finally:
    b.close()
