"""The user's three after the play (2026-12-14): the glass door open into the lobby (washie-door.png, before from the last commit's maps is the user's own shot), and the
first meeting as it is now, recorded with real keys (washie-slower.gif).    python docs/part-11-round-3/deck11/caf_fix1.py"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
import playtest as pt  # noqa: E402
import walk  # noqa: E402

OUT = Path(__file__).resolve().parent
S = "window.__ship"
K = f"{S}.world.movers.find(m => m.def?.id === 'npc_washie')"
b = pt.Browser(stepped=True)
try:
    b.open("?play&at=washie11", start=None)
    b.wait(1.0)
    frames, t, free, said = [], 0.0, None, []
    b.key("right", True)
    while t < 11:
        q, mode = b.eval(f"{K}.now()"), b.eval(f"{S}.mode")
        if not said or said[-1][1] != q["says"]:
            said.append((round(t, 2), q["says"]))
        if q["met"] and free is None:
            free = t
            b.key("right", False)
            b.key("left", True)                     # (off to the left a little and stands: his lines again)
        if free and t > free + 0.7:
            b.key("left", False)
        frames.append(walk.snap(b))
        b.advance(0.08 - 1 / 60, draw=False)
        t += 0.08
    print(said)
    big = [im.resize((960, 540), 0) for im in frames]
    big[0].save(OUT / "washie-slower.gif", save_all=True, append_images=big[1:], duration=80, loop=0, disposal=1)
    b.teleport(9776, 560)
    b.wait(0.3)
    b.tap("e")
    b.wait(0.6)
    walk.snap(b).resize((960, 540), 0).save(OUT / "washie-door.png")
    print("errors:", b.eval("window.__errors || []"))
finally:
    b.close()
