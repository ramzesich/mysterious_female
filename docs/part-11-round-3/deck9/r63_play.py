"""Row 63: the start link walked as given (?play&at=capekid9&cards=all&tangerines=infinite), and shots of what she meets in
the game's full view: held at his side, her dash and his hero pose, his tangerine. Into %TEMP%/bumbusik-fill/d9/r63/."""
import os, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import floor_y, exact_x as X  # noqa: E402

OUT = Path(os.environ["TEMP"]) / "bumbusik-fill" / "d9" / "r63"
S = "window.__ship"
K = f"{S}.world.movers.find(m => m.def?.id === 'haz_capekid_9')"
D9 = floor_y(9)
st = lambda b: b.eval(f"{K}.state()")
b = pt.Browser(stepped=True)
try:
    b.open("?play&at=capekid9&cards=all&tangerines=infinite", start=None)
    b.wait(1.0)
    h = pt.her(b)
    print("start", h["m"], "him at", round((st(b)["x"] - X(0)) / 48, 2), "errors", b.eval("window.__errors || []"))
    walk.snap(b).save(OUT / "play-0-start.png")
    # Held at his side.
    b.wait_for(f"!{K}.state().listening && {K}.state().blocking && {K}.state().dir > 0", timeout=40)
    b.teleport(st(b)["x"] - 60, D9)
    b.wait(0.2)
    b.key("right", True)
    b.wait(0.9)
    walk.snap(b).save(OUT / "play-1-held.png")
    b.key("right", False)
    # Her dash.
    b.wait_for(f"!{K}.state().listening && {K}.state().blocking", timeout=40)
    b.eval(f"{K}.people[0].waitUntil = {S}.time.now + 60000")
    x = st(b)["x"]
    b.teleport(x - 110, D9)
    b.wait(0.3)
    b.key("right", True)
    for _ in range(120):
        b.advance(1 / 60)
        if x - b.eval(f"{S}.player.x") < 70:
            break
    b.tap("d")
    shots = 0
    for i in range(150):
        b.advance(1 / 60)
        if i == 40:
            b.key("right", False)
        if i in (20, 75, 120):
            walk.snap(b).save(OUT / f"play-2-dash-{shots}.png")
            shots += 1
    b.eval(f"{K}.people[0].waitUntil = 0")
    # His tangerine.
    b.wait_for(f"!{K}.state().listening && {K}.state().blocking && !{K}.state().spinning", timeout=40)
    b.eval(f"{K}.people[0].waitUntil = {S}.time.now + 60000")
    b.teleport(st(b)["x"] - 45, D9)
    b.wait(0.4)
    b.eval(f"{S}.player.setFlipX(false)")
    b.tap("f")
    b.wait_for(f"{K}.state().eating", timeout=5)
    b.wait(0.6)
    walk.snap(b).save(OUT / "play-3-eat.png")
    print("errors:", b.eval("window.__errors || []"))
finally:
    b.close()
