"""The bulge met with a load in her hands: a low hop clears it, run into it spills."""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
import playtest as pt
from playtest import D7, exact_x as X, wait, wait_js
S = "window.__ship"
Q = f"{S}.world.movers.find(m => m.def?.id === 'haz_fitter_7')"
b = pt.Browser(stepped=True)
try:
    b.open("?reset&play&stay&at=carpet7", start=None)
    wait(1)
    for hop in (1, 0):
        b.eval(f"{Q}.hitAt = 1e12")
        b.teleport(X(91.2), D7); wait(0.4)
        b.eval(f"(q => {{ if (!{S}.world.carry) {S}.world.carryBox.take('lunch'); q.people[0].x = {X(87)}; q.stage = 'walk'; q.b = {{ at: 'up', x: {X(92.8)}, t0: {S}.time.now - 5000 }}; q.hitAt = 0; {S}.safeUntil = 0; }})({Q})")
        wait(0.3)
        b.key("right", True)
        if hop:
            wait_js(b, f"{S}.player.x > {X(92.8) - 34}", 3); b.key("space", True)
        wait_js(b, f"{S}.player.x > {X(92.8) + 40} || !{S}.world.carry", 3)
        b.key("right", False); b.key("space", False)
        wait(0.5)
        print("hop" if hop else "run", "carry", b.eval(f"{S}.world.carry ?? null"), b.eval(f"{S}.lastMishap?.id ?? null"), b.eval(f"({S}.player.x - {X(92.8)})"), b.eval("window.__errors || []"))
        wait(3)
    # Past him with it: he turns his back.
    wait_js(b, f"{S}.mode === 'play' && !{S}.scareFrom && !{S}.isSafe()", 8)
    b.eval(f"(q => {{ if (!{S}.world.carry) {S}.world.carryBox.take('lunch'); q.people[0].x = {X(93.5)}; q.stage = 'walk'; q.hitAt = 1e12; q.b = {{ at: 'up', x: {X(95)}, t0: {S}.time.now - 5000 }}; }})({Q})")
    b.teleport(X(91.8), D7); wait(0.1); print('has', b.eval(f"{S}.world.carry ?? null"), b.eval(f"{Q}.stage")); b.key("right", True); by = wait_js(b, f"{S}.player.x > {X(95)}", 4); b.key("right", False)
    print("past him with a load", by, b.eval(f"{S}.world.carry ?? null"))
finally:
    b.close()
