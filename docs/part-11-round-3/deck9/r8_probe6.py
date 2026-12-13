"""Item 8 (P): her dash through the gliding couple (a probe). python docs/part-11-round-3/deck9/r8_probe6.py"""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
import playtest as pt  # noqa: E402
from playtest import floor_y, exact_x as X  # noqa: E402

S, W = "window.__ship", "window.__ship.world"
WZ = f"{W}.movers.find(m => m.def?.id === 'haz_waltz_9')"
D9 = floor_y(9)
mid = round(X(37))
b = pt.Browser(stepped=True)
try:
    b.open("?reset&play&at=waltz9&cards=all", start=None)
    b.wait(2.5)
    b.eval(f"{S}.save.verbs.push('dash'); {S}.save.tangerines = 9")
    b.eval(f"(q => {{ const p = q.people[0]; q.phase = 'glide'; q.walked = 0; q.dir = 1; p.x = {mid}; }})({WZ})")
    b.teleport(mid + 90, D9)
    b.wait(0.3)
    b.key("left", True)
    while b.eval(f"{S}.player.x") > mid + 50:
        b.advance(1 / 60, draw=False)
    b.key("d", True)
    b.advance(1 / 60, draw=False)
    b.key("d", False)
    for _ in range(30):
        b.advance(1 / 60, draw=False)
        print(b.eval(f"(s => [Math.round(s.player.x - {WZ}.people[0].x), s.lungeSafe(), s.mode, {WZ}.phase, {WZ}.people[0].blocking, s.lastMishap?.id ?? null, s.save.tangerines])({S})"))
    b.key("left", False)
finally:
    b.close()
