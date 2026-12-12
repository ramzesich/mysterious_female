"""Item 8 (P): a tangerine thrown at the couple, its flight (a probe). python docs/part-11-round-3/deck9/r8_probe5.py"""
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
    b.eval(f"(q => {{ const p = q.people[0]; q.phase = 'glide'; q.def.v = 0; p.x = {mid}; }})({WZ})")
    b.teleport(mid + 70, D9)
    b.tap("left", 0.03)
    b.wait(0.3)
    b.eval(f"{S}.save.tangerines = 5")
    b.tap("f")
    for _ in range(40):
        b.advance(1 / 30, draw=False)
        print(b.eval(f"(s => [s.loose.all.map(t => [Math.round(t.img.x - {mid}), Math.round({D9} - t.img.y), t.resting]), {WZ}.phase, Math.round(s.player.x - {mid})])({S})"))
finally:
    b.close()
