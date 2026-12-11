"""Row 63 on deck 9: the kid's patrol logged (where he is, at a door or not, in her way or not) and frames of it from the
renderer, she out of sight. Pictures into %TEMP%/bumbusik-fill/d9/r63/."""
import os, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import floor_y, exact_x as X  # noqa: E402

OUT = Path(os.environ["TEMP"]) / "bumbusik-fill" / "d9" / "r63"
OUT.mkdir(parents=True, exist_ok=True)
S = "window.__ship"
K = f"{S}.world.movers.find(m => m.def?.id === 'haz_capekid_9')"
b = pt.Browser(stepped=True)
try:
    b.open("?play&at=capekid9", start=None)
    b.wait(1.0)
    b.eval(f"{S}.player.setAlpha(0)")
    b.eval(f"(() => {{ const c = {S}.cameras.main; c.stopFollow(); c.centerOn({X(237.5)}, {floor_y(9) - 72}); }})()")
    last, t, shots = None, 0.0, 0
    while t < 45:
        st = b.eval(f"(k => {{ const s = k.state(); return [+((s.x - {X(0)}) / 48).toFixed(2), s.dir, s.listening, s.blocking, s.frame]; }})({K})")
        key = (st[1], st[2], st[3])
        if key != last:
            print(round(t, 1), st)
            last = key
            if shots < 8:
                b.advance(0.3, draw=False)
                walk.snap(b).save(OUT / f"patrol-{shots}.png")
                shots += 1
                t += 0.3
                continue
        b.advance(0.1, draw=False)
        t += 0.1
    print("errors:", b.eval("window.__errors || []"))
finally:
    b.close()
