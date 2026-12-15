"""The links given for the play, walked exactly as given with real keys: sb-link-*.png (the first screen of each).    python docs/part-11-round-3/deck11/sb_links.py"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import exact_x as X  # noqa: E402

OUT = Path(__file__).resolve().parent
S = "window.__ship"
b = pt.Browser(stepped=True)
try:
    for n, q in (("closed", "?play&at=bar11&did=bb5"), ("open", "?play&at=bar11&did=bb5&regions=1,2,3,4,5,6,7,8"), ("deck10", "?play&at=fan10&did=bb1")):
        b.open(q, start=None)
        b.wait(1.5)
        walk.snap(b).resize((1440, 810), 0).save(OUT / f"sb-link-{n}.png")
        if n != "deck10":
            b.key("right", True); t = 0
            while t < 15 and b.eval(f"{S}.player.x") < X(211.0):
                b.wait(0.1); t += 0.1
                if min(abs(b.eval(f"{S}.player.x") - X(m)) for m in (201.7, 209.6)) < 8:
                    b.tap("e")
            b.key("right", False)
            print(n, "to", round(b.eval(f"{S}.player.x") / 48 - 10, 1), "m in", round(t, 1), "s; hit", b.eval(f"{S}.lastMishap?.name ?? null"), b.eval(f"{S}.world.movers.find(m => m.def?.id === 'sportsbar').state()"))
        print(n, "errors", b.eval("window.__errors || []"))
finally:
    b.close()
