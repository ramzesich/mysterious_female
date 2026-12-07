"""Deck 7's play-test, 7: the Arcade made over, in the game. Into pt7-live.png.

    python docs/part-11-round-3/deck7/pt7_live.py"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "tools"))
import playtest as pt
import walk
from playtest import D7, exact_x as X
b = pt.Browser(stepped=True)
try:
    b.open("?play&at=arcade7", start=None)
    pt.wait(0.8)
    walk.snap(b).resize((960, 540), 0).save(HERE / "pt7-live.png")
finally:
    b.close()
