"""Deck 7's atrium walk as it is (the carpet fitter's spot), full views. Into pt4-spot-*.png."""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import D7, exact_x as X, wait  # noqa: E402
OUT = Path(__file__).resolve().parent
b = pt.Browser(stepped=True)
try:
    b.open("?reset&play&stay&at=lobby7", start=None)
    for m in (84.5, 90.0, 97):
        b.teleport(X(m), D7); wait(1.2)
        im = walk.snap(b); im.resize((im.width * 2, im.height * 2), 0).save(OUT / f"pt4-spot-{int(m)}.png")
finally:
    b.close()
