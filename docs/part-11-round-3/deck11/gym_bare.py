"""The gym's aft end (94 to 103.9 m) without the trainer, the bench, the rack, the blue ball and her, as a ground for roughs: gym-bare.png (480 x 150, the floor at 140), and the three pieces cut out."""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parents[2] / "tools"))
import playtest as pt  # noqa: E402
import walk  # noqa: E402
S = "window.__ship"; Y = pt.floor_y(11)
b = pt.Browser(stepped=True)
try:
    b.open("?reset&play&at=gym11", start=None); b.wait(0.8); b.teleport(pt.exact_x(101.6), Y); b.wait(1.6)
    b.eval(f"""{S}.player.setVisible(false); {S}.player.setAlpha(0); const p = {S}.world.people.byId['amb_weights']; for (const k of Object.keys(p)) if (p[k]?.setAlpha) p[k].setAlpha(0);
    {S}.worldLayer.list.forEach(o => {{ const n = String(o.frame?.name); if (/^(weight-bench|dumbbell-rack)/.test(n) || n.startsWith('gym-ball-blue')) o.setAlpha(0); }})""")
    b.wait(0.02); im = walk.snap(b).convert("RGB"); v = b.eval(f"(() => {{ const c = {S}.cameras.main; return [c.worldView.x, c.worldView.y]; }})()"); print(v)
    im.crop((0, round(Y - 140 - v[1]), 480, round(Y + 10 - v[1]))).save(HERE / "gym-bare.png")
finally:
    b.close()
