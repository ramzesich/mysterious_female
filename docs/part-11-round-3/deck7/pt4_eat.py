"""The fitter eating a tangerine, frame by frame, enlarged; and turned from a load. Into pt4-eat.png."""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image
import playtest as pt, walk
from playtest import D7, exact_x as X, wait, wait_js
S = "window.__ship"
Q = f"{S}.world.movers.find(m => m.def?.id === 'haz_fitter_7')"
b = pt.Browser(stepped=True)
shots = []
try:
    b.open("?reset&play&stay&at=carpet7&tangerines=infinite", start=None)
    wait(1)
    b.eval(f"(q => {{ const p = q.people[0]; p.x = {X(87.6)}; q.stage = 'walk'; q.b = {{ at: 'up', x: {X(94)}, t0: {S}.time.now }}; p.dir = 1 }})({Q})")
    b.key("f", True); wait(0.1); b.key("f", False)
    print("eating", wait_js(b, f"!!{Q}.people[0].eating", 6), b.eval(f"{Q}.people[0].x - {S}.player.x"))
    wait(0.3)
    for i in range(16):
        wait(1 / 6)
        im = walk.snap(b); v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)"); x = int(b.eval(f"{Q}.people[0].x") - v[0]); y = int(D7 - v[1])
        shots.append(im.crop((x - 26, y - 70, x + 34, y + 6)))
finally:
    b.close()
o = Image.new("RGB", (8 * 62, 2 * 78))
for i, im in enumerate(shots): o.paste(im, (i % 8 * 62, i // 8 * 78))
o.resize((o.width * 3, o.height * 3), 0).save(Path(__file__).parent / "pt4-eat.png")
