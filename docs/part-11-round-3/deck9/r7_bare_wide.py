"""Item 7: the bare corridor round the door at 56.25 m, centred 2.5 m further forward than r7-bare.png (the whole 3 m of
the measuring fits), her and the officer hidden: r7-bare-wide.png and r7-bare-wide.json (its view).

    python docs/part-11-round-3/deck9/r7_bare_wide.py"""
import json
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import floor_y, exact_x as X  # noqa: E402

OUT = Path(__file__).resolve().parent
S = "window.__ship"
D9 = floor_y(9)
b = pt.Browser(stepped=True)
try:
    b.open("?reset&play&cards=all", start=None)
    b.wait(1.0)
    b.eval(f"{S}.spawnAt({{x: {X(50.5)}, y: {D9}, route: 'inside'}})")
    b.wait(1.0)
    b.eval(f"(() => {{ const s = {S}; s.player.setAlpha(0); s.world.people.list.find(q => q.id === 'amb_officer_9').sprite.setVisible(false); s.cameras.main.stopFollow(); s.cameras.main.centerOn({X(55.5)}, {D9 - 72}); }})()")
    b.advance(0.4, draw=False)
    walk.snap(b).save(OUT / "r7-bare-wide.png")
    (OUT / "r7-bare-wide.json").write_text(json.dumps(b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")))
finally:
    b.close()
