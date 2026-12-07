"""Entourage without its two neon tubes. Into pt7-neon.png."""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "tools"))
import playtest as pt
import walk
from playtest import D7, exact_x as X
b = pt.Browser(stepped=True)
try:
    b.open("?play&stay&at=entourage7", start=None)
    b.teleport(X(62.6), D7)
    pt.wait(0.8)
    walk.snap(b).resize((960, 540), 0).save(HERE / "pt7-neon.png")
finally:
    b.close()
