"""Item 8 (P): what hits her at `waltz9` (a probe). python docs/part-11-round-3/deck9/r8_probe2.py"""
import json
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
import playtest as pt  # noqa: E402

S = "window.__ship"
b = pt.Browser(stepped=True)
try:
    b.open("?reset&play&at=waltz9&cards=all", start=None)
    for k in range(12):
        print(json.dumps(b.eval(f"(s => ({{ x: Math.round(s.player.x), y: Math.round(s.player.y), mode: s.mode, last: s.lastMishap, t: Math.round(s.time.now) }}))({S})")))
        b.advance(0.25, draw=False)
    print("errors:", b.eval("window.__errors || []"))
finally:
    b.close()
