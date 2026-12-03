"""Row 82: the hop over deck 6's rail couple while they talk, 20 px apart (`over` 30, `reach` 4): swept from take-offs
every 4 px, 20 to 84 px short of their middle, each way, as the plan's tryout did at 24 px (2026-12-02: 12 of 17).
Their cycle held at talking for the sweep.

    python docs/part-11-round-3/deck6/r82_hop.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import D6, wait  # noqa: E402

S = "window.__ship"
Q = f"{S}.world.movers.find(m => m.def && m.def.id === 'haz_couple_6')"
b = pt.Browser(stepped=True)
try:
    b.open("?reset&play&did=bb1,lunch,bb_lift", start=None)
    wait(1.0)
    b.eval(f"(q => {{ q.def.chat = [1e9, 1]; q.out = false; }})({Q})")
    # (Deck 6's doors across the deck held open, as deck6_standing.py's tryout: one stands at 81.7 m, forward of them.)
    b.eval(f"{S}.bulkheads.filter(d => Math.abs(d.floor - {D6}) < 8 && !d.lock).forEach(d => {{ d.held = new Set(['check']); {S}.setBulkheadOpen(d, true); }})")
    xs = b.eval(f"{Q}.people.map(p => p.x)")
    mid = (sum(xs) / 2 - 480) / 48
    print("their middle", mid, xs)
    walk.sweep(b, 6, mid, lo=20, hi=84, step=4)
finally:
    b.close()
