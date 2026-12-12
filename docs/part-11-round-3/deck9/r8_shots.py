"""Item 8 (P) in the running game: the couple gliding and in their dip, the cadets with a plane in flight and lying, from
the renderer at the game's px; she out of sight at `waltz9`. r8-game-*.png.

    python docs/part-11-round-3/deck9/r8_shots.py"""
import sys
from pathlib import Path
from PIL import Image
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import floor_y, exact_x as X  # noqa: E402

OUT = Path(__file__).resolve().parent
S, W = "window.__ship", "window.__ship.world"
D9 = floor_y(9)
WZ = f"{W}.movers.find(q => q.def?.id === 'haz_waltz_9')"
PL = f"{W}.movers.find(q => q.def?.id === 'haz_planes_9')"


def shot(b, at, name):
    b.eval(f"(c => {{ c.stopFollow(); c.centerOn({X(at)}, {D9 - 60}); }})({S}.cameras.main)")
    b.advance(0.05, draw=False)
    im = walk.snap(b)
    im.crop((40, 60, 440, 215)).resize((800, 310), Image.NEAREST).save(OUT / f"r8-game-{name}.png")


b = pt.Browser(stepped=True)
try:
    b.open("?reset&play&at=waltz9&cards=all", start=None)
    b.wait(0.5)
    b.eval(f"{S}.player.setAlpha(0)")
    shot(b, 36.5, "glide")
    for _ in range(400):
        if b.eval(f"{WZ}.state().phase") == "held":
            break
        b.advance(0.1, draw=False)
    shot(b, 39.5, "dip")
    for _ in range(200):
        st = b.eval(f"{PL}.state()")
        if st["planes"] and not st["planes"][0]["lie"] and abs(st["planes"][0]["x"] - X(48)) < 40:
            break
        b.advance(0.05, draw=False)
    shot(b, 48.0, "flight")
    for _ in range(200):
        st = b.eval(f"{PL}.state()")
        if st["planes"] and st["planes"][0]["lie"]:
            break
        b.advance(0.05, draw=False)
    shot(b, 48.0, "landed")
    print("errors:", b.eval("window.__errors || []"))
finally:
    b.close()
