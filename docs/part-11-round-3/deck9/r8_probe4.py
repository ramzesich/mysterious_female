"""Item 8 (P): a jump over the couple held in their dip, frame by frame (a probe). python docs/part-11-round-3/deck9/r8_probe4.py"""
import json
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
    b.eval(f"(q => {{ const p = q.people[0]; q.phase = 'held'; q.k = -1e9; p.x = {mid}; q.graceUntil = 0; q.bouncedAt = 0; }})({WZ})")
    b.teleport(mid + 140, D9)
    b.wait(0.3)
    b.key("left", True)
    while b.eval(f"{S}.player.x") > mid + 72:
        b.advance(1 / 60, draw=False)
    b.key("space", True)
    rows = []
    for _ in range(60):
        b.advance(1 / 60, draw=False)
        rows.append(b.eval(f"(s => [Math.round(s.player.x - {mid}), Math.round({D9} - s.player.y), Math.round(s.player.body.bottom), s.grounded, s.mode, s.lastMishap?.id ?? null, {WZ}.phase, {WZ}.people[0].blocking])({S})"))
    b.key("space", False)
    b.key("left", False)
    for r in rows[::3]:
        print(r)
finally:
    b.close()
