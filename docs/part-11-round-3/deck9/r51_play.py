"""Row 51 on deck 9 played with real keys: a hop sweep at the trolley parked and wheeled; a run aft into the round with
no hop (the hit, and where she comes back); a run aft hopping the trolley (live). Into %TEMP%/bumbusik-fill/d9/ (walk.OUT)."""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import floor_y, exact_x as X  # noqa: E402

walk.OUT = Path(__import__("os").environ["TEMP"]) / "bumbusik-fill" / "d9"
S = "window.__ship"
B = f"{S}.world.movers.find(m => m.def?.id === 'haz_breakfast_9')"
CART = f"{B}.cartX"
b = pt.Browser(stepped=True)
try:
    b.open("?play&at=service9", start=None)
    b.wait(1.0)
    # (In play she passes the trunk's lamp as she arrives: lit, as she would have it.)
    b.eval(f"{S}.reachCheckpoint('cp_9_arrive')")
    # A run aft from the start place with no hop.
    b.eval(f"{S}.spawnAt({{x: {X(119.5)}, y: {floor_y(9)}, route: 'inside'}})")
    b.wait(0.5)
    why, frames, log = walk.record(b, 9, 133.0, "r51-run")
    print("run, no hop:", why); print("\n".join(log))
    b.wait_for(f"{S}.mode === 'play'", timeout=12)
    b.wait(2.5)
    print("back at", pt.her(b)["m"], "m")
    # A run aft hopping the trolley live, 40 px short of it.
    b.eval(f"{S}.spawnAt({{x: {X(119.5)}, y: {floor_y(9)}, route: 'inside'}})")
    b.wait(0.5)
    why, frames, log = walk.record(b, 9, 133.0, "r51-hop", live_hops=[(CART, 40)])
    print("run, hopping the trolley:", why); print("\n".join(log))
    print("errors:", b.eval("window.__errors || []"))
finally:
    b.close()
