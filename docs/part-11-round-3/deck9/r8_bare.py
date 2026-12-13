"""Item 8 (P): the bare corridor round 37 m, she and the robot hidden (it is to be removed): r8-bare.png and r8-bare.json
(its view), for the waltz's and the planes' previews.

    python docs/part-11-round-3/deck9/r8_bare.py"""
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
    b.eval(f"{S}.spawnAt({{x: {X(60)}, y: {D9}, route: 'inside'}})")
    b.wait(1.0)
    for name, at in (("r8-bare", 37.0), ("r8-bare-aft", 47.0)):
        b.eval(f"""(() => {{ const s = {S}; s.player.setAlpha(0);
            const r = s.world.movers.find(m => m.def?.id === 'haz_robot_9');
            for (const k of Object.keys(r)) {{ const o = r[k]; if (o && o.setVisible) o.setVisible(false); }}
            s.cameras.main.stopFollow(); s.cameras.main.centerOn({X(at)}, {D9 - 72}); }})()""")
        b.advance(0.4, draw=False)
        walk.snap(b).save(OUT / f"{name}.png")
        (OUT / f"{name}.json").write_text(json.dumps(b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")))
    print("errors:", b.eval("window.__errors || []"))
finally:
    b.close()
