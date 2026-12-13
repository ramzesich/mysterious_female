"""Item 8 (P): what draws the cart near 45 m on deck 9 (a probe). python docs/part-11-round-3/deck9/r8_probe3.py"""
import json
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
import playtest as pt  # noqa: E402

S = "window.__ship"
b = pt.Browser(stepped=True)
try:
    b.open("?reset&play&at=cadets9&cards=all", start=None)
    b.wait(0.5)
    print(json.dumps(b.eval(f"""(s => s.children.list.concat(s.worldLayer?.list ?? []).filter(o => o.x > 2600 && o.x < 2700 && o.y > 780 && o.y < 860 && o.visible)
        .map(o => [o.type, o.texture?.key, o.frame?.name, Math.round(o.x), Math.round(o.y), o.depth]))({S})""")))
finally:
    b.close()
