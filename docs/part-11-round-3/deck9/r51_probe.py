"""Row 51 on deck 9: the round's doors, a full round's states, frames of each serve. Pictures into %TEMP%/bumbusik-fill/d9/."""
import os, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import floor_y, exact_x as X  # noqa: E402

OUT = Path(os.environ["TEMP"]) / "bumbusik-fill" / "d9"
OUT.mkdir(parents=True, exist_ok=True)
S = "window.__ship"
B = f"{S}.world.movers.find(m => m.def?.id === 'haz_breakfast_9')"
b = pt.Browser(stepped=True)
try:
    b.open("?play&at=service9", start=None)
    b.wait(1.0)
    print("doors", b.eval(f"{B}.doors().map(x => +((x - {X(0)}) / 48).toFixed(2))"), "def", b.eval(f"{B}.def.doors.length"))
    b.eval(f"{S}.player.setAlpha(0)")
    b.eval(f"(() => {{ const c = {S}.cameras.main; c.stopFollow(); c.centerOn({X(125.2)}, {floor_y(9) - 72}); }})()")
    seen, t, n = [], 0, 0
    while t < 40:
        st = b.eval(f"[{B}.state, {B}.i, +(({B}.cartX - {X(0)}) / 48).toFixed(2), +(({B}.x - {X(0)}) / 48).toFixed(2)]")
        if not seen or list(seen[-1][1:3]) != st[:2]:
            seen.append((round(t, 1), *st))
            if st[0] == "serving":
                for k in range(4):
                    b.advance(0.25, draw=False)
                    walk.snap(b).save(OUT / f"serve-{n}-{k}.png")
                t += 1.0
                n += 1
                continue
        b.advance(0.1, draw=False)
        t += 0.1
    for s in seen:
        print(s)
    print("errors:", b.eval("window.__errors || []"))
finally:
    b.close()
