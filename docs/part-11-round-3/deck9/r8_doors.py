"""Item 8 (P), SA: the corridor round 48 m with the doors at about 44 and 52 m ajar (both as the game draws them: the user, "The door cannot be mirrored"),
she and the robot hidden: r8-doors.png, r8-doors.json ({view, doors: [[left, width,
flipped]]}).

    python docs/part-11-round-3/deck9/r8_doors.py"""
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
    doors = b.eval(f"""(() => {{ const s = {S}; s.player.setAlpha(0);
        const r = s.world.movers.find(m => m.def?.id === 'haz_robot_9');
        for (const k of Object.keys(r)) {{ const o = r[k]; if (o && o.setVisible) o.setVisible(false); }}
        const out = [];
        for (const [m, flip] of [[{X(44)}, false], [{X(52)}, false]]) {{
            const t = s.cabinDoorsDrawn.filter(o => Math.abs(o.y - {D9}) < 4).sort((a, c) => Math.abs(a.x - m) - Math.abs(c.x - m))[0];
            t.img.setFrame(t.frame.replace('-bg', '-ajar-bg')).setFlipX(flip);
            out.push([t.img.x, t.img.width, flip, t.img.originX, t.x]);
        }}
        s.cameras.main.stopFollow(); s.cameras.main.centerOn({X(48)}, {D9 - 72});
        return out; }})()""")
    b.advance(0.4, draw=False)
    walk.snap(b).save(OUT / "r8-doors.png")
    view = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
    (OUT / "r8-doors.json").write_text(json.dumps({"view": view, "doors": doors}))
    print(doors, view, "errors:", b.eval("window.__errors || []"))
finally:
    b.close()
