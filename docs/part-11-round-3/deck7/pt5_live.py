"""Deck 7's play-test, 5: the easels in the game, each link as given, walked to the easel. Into pt5-live-*.png.

    python docs/part-11-round-3/deck7/pt5_live.py"""
import sys
from pathlib import Path
from PIL import Image
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "tools"))
import playtest as pt
import walk
from playtest import D7, exact_x as X
S = "window.__ship"
b = pt.Browser(stepped=True)
try:
    for link, go in (("?play&stay&at=auction7", (104.6,)), ("?play&stay&at=gallery7", (132.4, 147.4))):
        b.open(link, start=None)
        pt.wait(1)
        print(link, b.eval(f"[{S}.player.x, {S}.player.y]"))
        for m in go:
            b.teleport(X(m) - 40, D7)
            pt.wait(0.8)
            img = walk.snap(b)
            img.resize((960, 540), 0).save(HERE / f"pt5-live-{m:.0f}.png")
finally:
    b.close()
