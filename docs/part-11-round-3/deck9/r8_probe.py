"""Item 8 (P): a first look in the running game: the couple and the cadets' states over a few seconds from `waltz9`, the
errors, a shot of each. python docs/part-11-round-3/deck9/r8_probe.py"""
import json
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
import playtest as pt  # noqa: E402
import walk  # noqa: E402

OUT = Path(__file__).resolve().parent
W = "window.__ship.world"
b = pt.Browser(stepped=True)
try:
    b.open("?reset&play&at=waltz9&cards=all", start=None)
    b.wait(1.0)
    for k in range(8):
        st = b.eval(f"""(() => {{ const m = {W}.movers; const w = m.find(q => q.def?.id === 'haz_waltz_9'), c = m.find(q => q.def?.id === 'haz_planes_9');
            return {{ w: w && w.state(), c: c && c.state(), robot: !!m.find(q => q.def?.id === 'haz_robot_9') }}; }})()""")
        print(json.dumps(st))
        b.advance(1.0, draw=False)
    walk.snap(b).save(OUT / "r8-probe-1.png")
    print("errors:", b.eval("window.__errors || []"))
finally:
    b.close()
