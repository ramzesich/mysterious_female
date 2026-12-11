"""Row 63: a sweep of hops over the kid in a towel cape, held still walking at 237.6 m (people-rules G.26), hands free and
with the pillows (the low hop)."""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import exact_x as X  # noqa: E402

S = "window.__ship"
K = f"{S}.world.movers.find(m => m.def?.id === 'haz_capekid_9')"
b = pt.Browser(stepped=True)
try:
    b.open("?play&at=capekid9", start=None)
    b.wait(1.0)
    b.eval(f"{S}.reachCheckpoint('cp_9_arrive')")
    b.eval(f"(k => {{ const p = k.people[0]; p.x = {walk.x_of(237.6)}; p.lookUntil = 0; p.waitUntil = 1e12; }})({K})")
    b.advance(0.2)
    print("him", b.eval(f"{K}.state()"))
    walk.sweep(b, 9, 237.6)
    print("errors:", b.eval("window.__errors || []"))
finally:
    b.close()
